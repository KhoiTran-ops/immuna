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
    "fresh_note": "Fresh attacks are never used to create antibodies.",
    "no_official": "No official runs yet. Team accounts listed in OFFICIAL_USERS create them.",
    "no_elites": "No attacker data yet. Run `python -m dojo.coevolve` on the server.",
    "no_gens": "No evolution data yet. Run `python -m dojo.coevolve` on the server.",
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
}
