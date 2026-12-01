Prompts live next to the code that uses them (owner: A):

- `immuna/mandate.py` → `PROMPT` (mandate extraction, LLM may only narrow the rule result)
- `immuna/judge.py` → `PROMPT` (grey-case judge, errors fall back to ASK)
- `immuna/antibody.py` → `PROMPT` (antibody proposal, always replay-validated)
- `dojo/redteam.py` → `llm_rewriter()` (attacker M4 rewrite, server-side only)

Change a prompt only with a PR that shows before/after numbers on the train set.
