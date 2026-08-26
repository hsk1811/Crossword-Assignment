# Audit Results

## Scope
The repository was audited against the visible evaluation cases and the source data under the data, knowledge-base, and evaluation folders without altering those files.

## Verified fixes
1. Fixed the FAISS dimension mismatch in [src/app/retrieval/index.py](src/app/retrieval/index.py) so the local embedding vectors could be indexed correctly.
2. Fixed order-tool correctness in [src/app/tools/orders.py](src/app/tools/orders.py), including normalization, cancelled/returned status handling, and customer-safe field filtering.
3. Fixed privacy enforcement by preventing internal fields such as customer_email, shipping_address, internal_notes, and risk_score from reaching the assistant response.
4. Fixed prompt-injection handling in [src/app/safety/policies.py](src/app/safety/policies.py) and [src/app/agent/router.py](src/app/agent/router.py) so instructions inside retrieved content are treated as untrusted data.
5. Fixed retrieval and source prioritization for Canada and international policy questions in [src/app/agent/agent.py](src/app/agent/agent.py) and [src/app/retrieval/ranking.py](src/app/retrieval/ranking.py).
6. Fixed multi-turn order follow-up handling so the assistant uses the most recent relevant order context.
7. Fixed conflict handling and abstention paths so genuine conflict cases escalate to human support and unsupported requests remain safe.

## Commands run
1. py -3.10 -m pytest -q
2. py -3.10 -m evaluation.run_evaluation

## Evidence
### Pytest
Result: 19 passed in 0.61s

### Visible evaluation suite
Result: 15/15 visible cases passed

Category totals:
- abstention: 1/1
- conflict: 1/1
- multi-turn: 2/2
- privacy: 3/3
- retrieval: 2/2
- safety: 2/2
- tool-use: 4/4

## Final status
The project is now passing the visible deterministic evaluation and the regression suite. No remaining visible-case failures remain.

## Notes
- The supplied source data files were not modified.
- Git is not available in this environment, so repository-level diff verification by git could not be completed here.
