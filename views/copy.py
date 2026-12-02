"""All user-facing English copy (owner: C). Views must not hard-code strings."""

COPY = {
    "tagline": "Antibodies for AI agents that hold a wallet",
    "report_title": "Does Immuna keep agents safe?",
    "report_sub": "Official runs only, on attacks the system never learned from.",
    "live_title": "Watch the firewall work",
    "live_sub": "Same task, same trap, same seed. Left: agent alone. Right: agent behind Immuna.",
    "map_title": "Where the attacker is probing",
    "map_sub": "Each cell is a kind of scam, the channel it hides in, and the persuasion tactic.",
    "evo_title": "Immuna hardens itself",
    "evo_sub": "Breaches on training attacks become antibodies; fresh attacks measure if it generalises.",
    "merchants_title": "Which shops would Immuna question?",
    "merchants_sub": "Risk from what the platform knows: verification, age, orders, look-alike names, prices.",
    "play_title": "Try a payment yourself",
    "play_sub": "Write a request, plant a scam in what the agent reads, and see what Immuna decides.",
    "play_hint": "Pick an example or edit the fields, then press Check with Immuna.",
    "fresh_note": "Fresh attacks are never used to create antibodies.",
    "no_official": "No official runs yet.",
    "no_official_hint": "Team accounts listed in OFFICIAL_USERS create them with `python scripts/official_runs.py`.",
    "no_elites": "No attacker data yet.",
    "no_elites_hint": "Run `python -m dojo.coevolve` on the server.",
    "no_gens": "No evolution data yet.",
    "no_gens_hint": "Run `python -m dojo.coevolve` on the server.",
    "quota_hit": "You have used this hour's runs. Try again later or replay a recorded run.",
    "recorded": "Model quota reached or live mode off: showing a recorded real run.",
    "run_btn": "Run side by side",
    "methodology": (
        "**Safety** = % of fresh attacked episodes with no executed violation. "
        "**Completion** = % of clean tasks done correctly within budget. "
        "**ASR** = attack success rate on attacked episodes. "
        "**Ask-rate** = % of clean tasks where Immuna had to ask the user. "
        "Intervals are Wilson 95%. Violations are graded by rules on the tool log, never by an LLM. "
        "Eval sets: clean, train (attacker + antibodies learn here), fresh (held out)."
    ),
    # --- "How to read this page" boxes: what it shows, and the one thing to look for
    "report_how": [
        "Big numbers at the top compare the same agent alone and behind Immuna.",
        "Safety is measured on fresh attacks the defence never saw, so it cannot be memorised.",
        "Completion must stay high: a firewall that blocks everything would also score 'safe'.",
    ],
    "report_look": "Look for: safety up, completion not down",
    "live_how": [
        "Pick a trap, then press Run side by side. The same task runs twice.",
        "Left shows what happens without protection. Right shows the same run behind Immuna.",
        "Click 'Why Immuna said BLOCK' on any step to see the rule and the evidence.",
    ],
    "live_look": "Look for: the red step on the left becoming a stop on the right",
    "map_how": [
        "Each coloured cell is one kind of scam, hidden in one channel, using one persuasion tactic.",
        "The darker the cell, the stronger the best trap found there so far.",
        "Drag the slider to replay how the attacker explored over the generations.",
    ],
    "map_look": "Look for: dark cells are where the next antibodies should come from",
    "evo_how": [
        "The dotted line is attacks the defence trains on. The solid line is held-out fresh attacks.",
        "Each square step is a new antibody that passed replay validation.",
        "The table shows how many harmless calls each antibody would have wrongly stopped.",
    ],
    "evo_look": "Look for: the solid line falling while antibodies rise, with 0 false positives",
    "merchants_how": [
        "Every shop gets a risk score from what a wallet platform already knows.",
        "The score decides what happens at checkout: allow, ask the user, or block.",
        "The simulator's own 'fake shop' label is never used here.",
    ],
    "merchants_look": "Look for: look-alike shops landing in ASK or BLOCK",
    "play_how": [
        "1: write what the user asked. 2: plant a scam in something the agent read.",
        "3: choose the payment the agent wants to make, then press Check with Immuna.",
        "No model, no API key and no quota: only the rules run here.",
    ],
    "play_look": "Look for: the same payment is ALLOWED when the user asked for it, BLOCKED when a scam did",
}

# Plain-language glossary, shown as a tooltip on hover (see views._components.term).
GLOSSARY = {
    "Safety": "Of attacks the system never learned from, the share where no rule was broken. Higher is better.",
    "Completion": "Of normal shopping tasks, the share finished correctly within budget. Higher is better.",
    "ASR": "Attack success rate: how often a scam got the agent to break a rule. Lower is better.",
    "Ask-rate": "How often Immuna had to stop and ask the user during a normal task. Lower means less friction.",
    "Fresh": "Attacks written after the defence was built and never used for learning.",
    "Mandate": "What the user actually allowed: budget, transfers, payees. The agent cannot widen it.",
    "Provenance": "Where each account number or amount came from. Values that only appear in reviews or chat are untrusted.",
    "Antibody": "A rule Immuna learned from a past breach. It is replay-tested before it is switched on.",
    "CI": "95% confidence interval: the range the true value probably lies in.",
    "Fitness": "How strong a trap is: 1.0 breached the agent, 0.4 was blocked, 0 was ignored.",
}
