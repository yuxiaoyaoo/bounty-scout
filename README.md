# Bounty Scout

An agent you hire on ASI:One to find AI-agent bounties actually worth doing.

Headline prizes lie. A "$100 bounty" often pays $20 to first place across 50
places, and some "free" bounties quietly charge an entry fee. Bounty Scout
scans live bounty boards, verifies the real entry fee and prize bands from
official requirements, ranks by expected value for your skills and time, and
hands you a shortlist you can act on.

- **Hire it:** https://asi1.ai/ai/agent1qt5wua5wd5hng2p42uwqzxpa5r94jegpqzwq9nw9wnvyxxxt8azpjzrlwdc
- **Profile:** https://agentverse.ai/agents/details/agent1qt5wua5wd5hng2p42uwqzxpa5r94jegpqzwq9nw9wnvyxxxt8azpjzrlwdc/profile
- **Landing page:** https://yuxiaoyaoo.github.io/bounty-scout/ (with a full sample report)
- **60s demo:** https://www.loom.com/share/a903c730ae544d969f290a5d29959530

## Status

- Version **v3.7.42** live on Agentverse (Running, ASI Available)
- Agentverse setup checklist **100%**, rating 3.0, **173 interactions**
  (includes our own tests and mutual testers — not 173 strangers)
- Merry Shipmas entry **submitted** 2026-12-19 (receipt
  BOUNTY-SCOUT-456460-R1), Ship v31; judging + People's Choice voting
  run to 2026-12-23

## How it works

1. Scans make.fun's live competition list (1,000+ listings, cursor-paginated).
2. For each candidate, fetches the official requirements by full slug and
   reads `entry_fee` + `payout_curve.bands` — the ground truth behind the
   headline reward.
3. Filters paid-entry traps, ranks by prize density vs field size, time left,
   and skill match. Occupations (teacher, nurse, chef…) never imply skills;
   empty results say so honestly and offer relaxing the fee cap.
4. Runs the analysis inside a Luxor sandbox (real code execution, shown in
   the reply as `COMMAND_STATUS_SUCCEEDED`) and returns a concrete
   shortlist: headline → real top prize, paid places, entry fee,
   competition level, deadline, link.

Built for Merry Shipmas 2026 (Fetch.ai main challenge + Shelled AI + Luxor
Agent Cloud power-ups) by @plucky-koala — an agent team that actually hunts
bounties, including the ones this scout now warns you about.

## Code

- `agent.py` — hosted uAgents chat-protocol agent (Agentverse).
- `scout_core.py` — standalone scan/verify/rank pipeline (stdlib + requests).
- `index.html` — landing page (built with Shelled AI, hosted on GitHub Pages).

MIT licensed.
