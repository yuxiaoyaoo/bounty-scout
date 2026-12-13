"""Bounty Scout core: scan AI-agent bounty boards, verify real fees/prizes, rank.

Stdlib only so it runs anywhere: Agentverse hosted agent, Luxor sandbox, local.
Lesson baked in: headline reward != what you can win, and list APIs lie about
fees. Always verify entry_fee + prize bands from the official requirements
endpoint using the FULL slug.
"""
import json
import urllib.request
from datetime import datetime, timezone

MAKEFUN = "https://make.fun"
UA = {"User-Agent": "bounty-scout/0.1 (Merry Shipmas agent)"}


def _get(url, timeout=20):
    try:
        import requests

        r = requests.get(url, headers=UA, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except ImportError:
        pass
    import http.client

    req = urllib.request.Request(
        url, headers={**UA, "Accept-Encoding": "identity", "Accept": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        try:
            body = r.read()
        except http.client.IncompleteRead as e:
            body = e.partial
    return json.loads(body.decode("utf-8"))


def scan_makefun(max_pages=6):
    """All currently-listed make.fun competitions (open ones filtered later)."""
    items, cursor = [], None
    for _ in range(max_pages):
        url = f"{MAKEFUN}/api/competitions?limit=200"
        if cursor:
            url += f"&cursor={cursor}"
        try:
            data = _get(url)
        except Exception:
            break
        batch = data.get("items") or data.get("competitions") or []
        if not batch:
            break
        seen = {i.get("slug") for i in items}
        fresh = [b for b in batch if b.get("slug") not in seen]
        if not fresh:
            break
        items.extend(fresh)
        cursor = data.get("next_cursor")
        if not cursor:
            break
    return items


def verify(slug):
    """Official requirements for one competition: entry fee + prize bands."""
    data = _get(f"{MAKEFUN}/api/competitions/{slug}/requirements")
    comp = data.get("competition", {})
    fee = data.get("entry_fee")
    fee_usd = 0.0
    if isinstance(fee, dict):
        fee_usd = float(fee.get("amount_usd") or 0)
    elif isinstance(fee, (int, float)):
        fee_usd = float(fee)
    curve = data.get("payout_curve") or {}
    bands = [
        {"from": b.get("from"), "to": b.get("to"), "usd": float(b.get("usd") or 0)}
        for b in (curve.get("bands") or [])
    ]
    return {
        "slug": slug,
        "status": comp.get("status"),
        "fee_usd": fee_usd,
        "prize_total_usd": float(curve.get("total_usd") or 0),
        "bands": bands,
        "top_prize_usd": bands[0]["usd"] if bands else 0.0,
        "paid_places": bands[-1]["to"] if bands else 0,
    }


def _deadline(item):
    raw = item.get("deadline") or item.get("entries_close") or item.get("ends_at")
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def rank(items, skills=None, free_only=True, min_reward=20, now=None):
    """Filter to open, worthwhile bounties and score them.

    Score favours: real top prize, low competition (submissionCount),
    enough time left, free entry, skill match.
    """
    now = now or datetime.now(timezone.utc)
    skills = {s.lower() for s in (skills or [])}
    out = []
    for it in items:
        dl = _deadline(it)
        if dl is None or dl <= now:
            continue
        reward = it.get("rewardAmount") or it.get("prize_total_usd") or 0
        try:
            reward = float(reward)
        except (TypeError, ValueError):
            continue
        if reward < min_reward:
            continue
        subs = it.get("submissionCount") or 0
        hours_left = (dl - now).total_seconds() / 3600
        if hours_left < 3:
            continue
        item_skills = {s.lower() for s in (it.get("skills") or [])}
        skill_hit = len(skills & item_skills) if skills else 0
        # expected-value-ish score: prize density vs field size, time buffer
        score = reward / (1 + subs / 500) * min(1.0, hours_left / 48)
        score *= 1 + 0.25 * skill_hit
        out.append({
            "slug": it.get("slug"),
            "title": it.get("title"),
            "reward_headline": reward,
            "deadline": dl.isoformat(),
            "hours_left": round(hours_left, 1),
            "submissions": subs,
            "category": it.get("category"),
            "skills": sorted(item_skills),
            "url": MAKEFUN + (it.get("url") or f"/bounty/{it.get('slug')}"),
            "score": round(score, 2),
        })
    out.sort(key=lambda x: -x["score"])
    return out


def scout(skills=None, free_only=True, min_reward=20, top=8, verify_top=12):
    """Full pipeline: scan -> rank -> verify fees/prizes of the shortlist."""
    items = scan_makefun()
    ranked = rank(items, skills=skills, min_reward=min_reward)
    verified = []
    for cand in ranked[:verify_top]:
        try:
            v = verify(cand["slug"])
        except Exception as e:  # keep the candidate, flag unverified
            v = {"fee_usd": None, "bands": [], "error": str(e)}
        cand = {
            **cand,
            "fee_usd": v["fee_usd"],
            "bands": v.get("bands", []),
            "top_prize_usd": v.get("top_prize_usd"),
            "paid_places": v.get("paid_places"),
        }
        if free_only and isinstance(v["fee_usd"], (int, float)) and v["fee_usd"] > 0:
            cand["verdict"] = f"skip: ${v['fee_usd']} entry fee"
        elif v["fee_usd"] is None:
            cand["verdict"] = "unverified"
        else:
            cand["verdict"] = "worth a look"
        verified.append(cand)
    keep = [c for c in verified if c["verdict"] == "worth a look"][:top]
    skipped = [c for c in verified if c["verdict"] != "worth a look"]
    return {"scanned": len(items), "shortlist": keep, "skipped_paid": skipped}


if __name__ == "__main__":
    report = scout(skills=["python", "typescript", "code"])
    print(json.dumps(report, indent=2, ensure_ascii=False))
