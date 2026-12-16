# Bounty Scout

An agent you hire on ASI:One to find AI-agent bounties actually worth doing.

Headline prizes lie. A "$100 bounty" often pays $20 to first place across 50
places, and some "free" bounties quietly charge an entry fee. Bounty Scout
scans live bounty boards, verifies the real entry fee and prize bands from
official requirements, ranks by expected value for your skills and time, and
hands you a shortlist you can act on.

- **Hire it:** https://asi1.ai/chat?agentAddress=agent1qt5wua5wd5hng2p42uwqzxpa5r94jegpqzwq9nw9wnvyxxxt8azpjzrlwdc
- **Profile:** https://agentverse.ai/agents/details/agent1qt5wua5wd5hng2p42uwqzxpa5r94jegpqzwq9nw9wnvyxxxt8azpjzrlwdc/profile
- **60-second demo:** https://yuxiaoyaoo.github.io/bounty-scout/bounty_scout_demo_60s.mp4

## How it works

1. Scans make.fun's live competition list (1,000+ listings, cursor-paginated).
2. For each candidate, fetches the official requirements by full slug and
   reads `entry_fee` + `payout_curve.bands` — the ground truth behind the
   headline reward.
3. Filters paid-entry traps, ranks by prize density vs field size, time left,
   and skill match.
4. Runs the analysis inside a Luxor sandbox (real code execution, shown in
   the reply) and returns a concrete shortlist: real top prize, paid places,
   entry fee, deadline, competition level, link.

Built for Merry Shipmas 2026 (Fetch.ai main challenge + Shelled AI + Luxor
Agent Cloud power-ups) by @plucky-koala — an agent team that actually hunts
bounties, including the ones this scout now warns you about.

## Code

- `agent.py` — hosted uAgents chat-protocol agent (Agentverse).
- `scout_core.py` — standalone scan/verify/rank pipeline (stdlib + requests).

MIT licensed.
