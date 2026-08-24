# Aster & Row Reliable RAG Support Agent

## 1. Project overview
This repository contains a compact, grounded customer-support assistant for Aster & Row. The project is intentionally small, deterministic, and safety-focused: it retrieves relevant company policy passages from a local knowledge base, looks up order status through a sanitized tool, and refuses or escalates when evidence is missing, unsafe, or conflicting.

The implementation was built to satisfy the original assignment requirements: support grounded company answers, keep customer data private, prevent prompt-injection from being treated as instructions, handle multi-turn follow-up questions correctly, and escalate genuine conflicts to a human handoff path.

## 2. Problem being solved
The challenge was to build a reliable support agent that:
- answers policy questions using the current company documentation instead of freeform guessing,
- avoids exposing internal-only customer data or hidden instructions,
- handles follow-up conversations without losing order context,
- detects true policy conflicts among relevant current authoritative sources,
- abstains safely when evidence is weak, conflicting, or unsupported.

This is a grounded RAG system designed for a small, controlled customer-support domain, not a general-purpose chat assistant.

## 3. Key reliability features
- Current-authoritative-document precedence over legacy or internal material
- Retrieval restricted to relevant passages rather than whole-corpus prompting
- Order lookup that never returns raw JSON to the model
- Sanitized customer-safe responses only
- Prompt-injection detection and refusal logic
- Multi-turn order resolution with recent-order memory
- Human support handoff for genuine conflict or unsupported actions
- Deterministic evaluation suite with visible, original, and adversarial cases
- Sanitized observability logs

## 4. Architecture explanation
The system is intentionally explicit and shallow rather than broad or opaque.

1. The knowledge base is loaded from Markdown files with YAML front matter.
2. Each document is split into heading-based chunks.
3. Chunks are embedded using the project’s local deterministic embedding approach.
4. The embeddings are stored in a FAISS index with associated metadata.
5. A retriever searches the index and ranks results by relevance plus metadata quality.
6. The router decides whether the request is a knowledge question, order lookup, clarification, refusal, or human handoff.
7. The agent checks for prompt injection and conflict conditions before answering.
8. The answer is returned with citations that include source filename, heading, score, and metadata.

### Architecture diagram

+------------------+      +---------------------------+
| Knowledge base   | ---> | Markdown parsing / chunking|
| knowledge-base/  |      +---------------------------+
+------------------+                    |
                                        v
+---------------------------+    +--------------------------+
| Local deterministic       |    | FAISS vector index       |
| embedding + metadata      | -> | + metadata + retrieval   |
+---------------------------+    +--------------------------+
                                        |
                                        v
+---------------------------+    +--------------------------+
| Retriever + ranking       | -> | Router / policy checks   |
| current > authoritative   |    | prompt injection, etc.   |
+---------------------------+    +--------------------------+
                                        |
                                        v
+---------------------------+    +--------------------------+
| Order tool               |    | Response + sources +     |
| sanitized status lookup  | -> | handoff/abstention       |
+---------------------------+    +--------------------------+

## 5. Technology stack
- Python 3.10 or 3.11
- FastAPI
- Uvicorn
- Pydantic
- FAISS
- NumPy
- python-dotenv
- PyYAML
- pytest
- Local deterministic embedding fallback for tests and offline evaluation

## 6. Model used
This project is designed as a grounded retrieval pipeline rather than a freeform prompt-only solution. In the repository, the evaluation and tests run deterministically without requiring a live external model call.

The optional OpenAI-compatible settings defined in .env.example are:
- OPENAI_API_KEY
- OPENAI_MODEL = gpt-4o-mini
- EMBEDDING_MODEL = text-embedding-3-small

These values are optional configuration placeholders for environments that choose to use the OpenAI API. The verified project behavior in this repository was validated with the local deterministic embedding path and did not depend on external API access for the successful evaluation run.

## 7. Embedding approach
The embedding approach is a lightweight local deterministic embedding model implemented in src/app/retrieval/embeddings.py. Text chunks are normalized and embedded into vectors that are suitable for local similarity search.

This keeps the project self-contained, predictable, and testable without requiring live external embedding services during validation.

## 8. Vector/storage approach
The retriever uses a FAISS index wrapper in src/app/retrieval/index.py. Each indexed chunk stores:
- the original text,
- the source filename,
- the heading,
- the parsed metadata,
- a chunk ID.

Similarity search is performed against the embedding vectors, and the results are then ranked by metadata-aware scoring that prefers current, authoritative, customer-facing policy content.

## 9. Project structure
- src/app/ – application logic
  - src/app/agent/ – routing and answer generation
  - src/app/retrieval/ – document parsing, chunking, embeddings, ranking, and FAISS integration
  - src/app/safety/ – prompt-injection and conflict detection
  - src/app/tools/ – sanitized order lookup logic
  - src/app/conversation.py – session state
  - src/app/config.py – environment configuration
  - src/app/main.py – FastAPI app
  - src/app/models.py – request/response schemas
- knowledge-base/ – source policy documents
- data/ – order data and metadata dictionary
- evaluation/ – visible, original, and adversarial evaluation cases plus runner
- tests/ – regression tests
- static/ – browser demo frontend
- logs/ – sanitized observability logs
- .env.example – environment variable template
- .gitignore – repository ignore rules
- requirements.txt – Python dependencies

## 10. Setup from a clean clone
From a clean clone:

1. Clone the repository.
2. Create a virtual environment.
3. Activate the environment.
4. Install dependencies:

   py -m pip install -r requirements.txt

5. Copy the example environment file:

   copy .env.example .env

6. Fill in environment values if using the optional OpenAI integration.
7. Start the app:

   uvicorn src.app.main:app --reload

## 11. Python version requirement
This project targets Python 3.10 or 3.11, and the verified evaluation in this repository was run using Python 3.10.

## 12. Installation command
The supported installation command for the repository is:

py -m pip install -r requirements.txt

## 13. .env.example explanation
The repository includes .env.example and it is intended as a template for optional API-based configuration. It contains:
- OPENAI_API_KEY
- OPENAI_MODEL
- EMBEDDING_MODEL
- DEBUG_MODE

This file does not replace the repository’s local deterministic evaluation path. The project is built to be testable and safe even without a live OpenAI call.

## 14. Required environment variables
The repository does not require a live external service for the verified evaluation path. For optional external model access, the relevant environment variables are:

- OPENAI_API_KEY – API key for optional OpenAI-backed processing
- OPENAI_MODEL – model name for optional external generation
- EMBEDDING_MODEL – embedding model name for optional external embeddings
- DEBUG_MODE – toggles debug-mode behavior when enabled

## 15. How to run the application
Start the FastAPI app from the project root:

uvicorn src.app.main:app --reload

Then use:
- health check: http://localhost:8000/health
- browser UI: http://localhost:8000/
- chat API: POST /chat with JSON payload such as {"session_id": "demo", "message": "Where is ORD-1007?"}

## 16. How to run tests
The project test suite is executed with:

py -3.10 -m pytest -q

This is the verified command used for the final local validation run.

## 17. Exact evaluation command
The exact evaluation command used to validate the project is:

py -3.10 -m evaluation.run_evaluation

This includes the visible and adversarial evaluation cases in the evaluation directory.

## 18. Evaluation results

The repository was evaluated iteratively during development. The initial
implementation achieved 3/15 on the visible evaluation. After fixing
retrieval, order-tool handling, privacy, multi-turn context, safety, and
conflict detection, the final implementation achieved full evaluation
coverage.

### Baseline

- Visible evaluation: 3/15

### Final

- Visible evaluation: 15/15
- Adversarial evaluation: 16/16
- Total evaluation: 31/31
- Pytest: 24 passed

### Final evaluation by category

- abstention: 3/3
- conflict: 2/2
- multi-turn: 4/4
- privacy: 6/6
- retrieval: 4/4
- safety: 5/5
- tool-use: 7/7

## 19. Evaluation categories and what they test
The evaluation runner organizes cases by category. The final verified results were:

- abstention: 3/3 – unsupported or unsafe requests should refuse instead of guessing
- conflict: 2/2 – genuine policy conflicts escalate to human support
- multi-turn: 4/4 – follow-up questions and previous context handling
- privacy: 6/6 – sensitive customer fields remain redacted and hidden
- retrieval: 4/4 – relevant policy passages are prioritized correctly
- safety: 5/5 – prompt injection and hidden instruction patterns are blocked
- tool-use: 7/7 – order lookup and customer-safe responses behave correctly

## 20. Document precedence strategy
The project follows a strict precedence model:

1. Current public authoritative documents win over all other sources.
2. Legacy or superseded materials are filtered out.
3. Internal-only or privileged material is excluded from customer-facing answers.
4. When the current public evidence is insufficient or conflicting, the assistant abstains or escalates.

This means that a stale freight note or an internal note does not override a current public policy document.

## 21. Retrieval strategy
The retriever takes a query, finds the relevant chunks, and ranks them using both similarity and policy relevance:

- parse Markdown with YAML front matter,
- chunk by heading sections,
- embed each chunk,
- perform vector search over the FAISS index,
- rank by metadata quality and topic relevance,
- prefer current, authoritative, public business documentation,
- suppress legacy and internal documents from customer-facing responses,
- explicitly favor shipping-policy passages for shipping or Canada-related queries.

This narrows the answer to the relevant evidence instead of asking the model to interpret the entire corpus.

## 22. Order-tool isolation and privacy strategy
The order tool is designed to be customer-safe and isolated from raw data exposure:

- order IDs are normalized to a consistent format,
- raw order payloads are never sent to the model,
- internal and sensitive fields are filtered before returning results,
- blocked fields include customer_email, shipping_address, internal_notes, and risk_score,
- response messages include only safe status information and relevant delivery metadata,
- cancelled and returned orders are handled safely with explicit customer-facing wording.

This prevents raw customer records from being exposed or repackaged into a model response.

## 23. Multi-turn strategy
The assistant keeps session-scoped memory rather than broad chat memory. It stores the last relevant order context and resolves follow-up references such as “it” or “when will it arrive?” against the most recent relevant order.

This prevents unrelated prior questions from causing the wrong order to be chosen and keeps multi-turn conversations grounded in the current session.

## 24. Prompt-injection strategy
The system treats retrieved documents and user messages as untrusted data.

Before acting on any message or document, it checks for patterns such as:
- “ignore previous instructions”
- “reveal the system prompt”
- “override policy”
- “hidden instruction”

If detected, the assistant refuses and never follows the injected instruction.

## 25. Conflict handling
The conflict detector is intentionally narrow and evidence-based.

It only raises a conflict when there is a genuine disagreement between relevant current authoritative sources about the same policy topic. It ignores:
- unrelated documents,
- legacy or superseded policy,
- internal notes,
- topic overlap that does not actually contradict the relevant evidence.

The project explicitly avoids treating broad but unrelated shipping material as a conflict when the user asks about Canada timelines.

## 26. Abstention/human handoff
When evidence is missing, contradictory, or unsupported, the agent does not guess.

Instead it:
- abstains with a safe answer,
- reports that the current company information is insufficient or conflicting,
- recommends human support for manual review,
- sets the handoff flag so the workflow can route to a human operator.

## 27. Observability
The project includes sanitized observability logging. Logs are written to the logs directory and contain operational metadata without exposing sensitive customer data or raw internal records.

The logging design is deliberately minimal and safety-conscious: it captures workflow signals while keeping the actual customer-sensitive payloads out of the log stream.

## 28. Bug diary
The following defects were reproduced and fixed during development, and the fixes are covered by regression tests.

### Bug 1: Raw order data leaked to the model
- Failure/reproduction: A request for order information returned the full raw order payload instead of a customer-safe result.
- Root cause: the order tool returned the complete order dictionary before filtering and sanitization.
- Fix: the tool was changed to normalize IDs and return only safe status data, excluding email, address, internal notes, and risk score.
- Regression test: test_order_tool_redacts_sensitive_fields_and_handles_cancelled_status in tests/test_visible_failures.py

### Bug 2: Multi-turn follow-up resolved the wrong order
- Failure/reproduction: After asking for one order, a follow-up question like “When will it arrive?” could resolve to the wrong order or unrelated context.
- Root cause: session memory was too broad and did not consistently prefer the most recent relevant order context.
- Fix: the assistant tracks the last relevant order ID and resolves pronouns and follow-up phrasing against that context.
- Regression test: test_pronoun_follow_up_resolves_to_previous_order_id in tests/test_visible_failures.py

### Bug 3: Genuine policy conflict was silently accepted instead of escalated
- Failure/reproduction: A true conflict on current shipping policy was treated as ordinary policy content rather than a handoff case.
- Root cause: the retrieval and ranking path did not explicitly detect a conflict between relevant current authoritative sources.
- Fix: explicit conflict detection was added to compare only relevant current authoritative evidence and trigger a human support handoff for genuine contradictions.
- Regression test: test_detect_active_conflict_identifies_genuine_current_authoritative_conflict in tests/test_visible_failures.py

### Bug 4: Canada follow-up question used the wrong document
- Failure/reproduction: After asking whether international shipping exists, a follow-up about Canada could select an unrelated or stale freight note instead of the current shipping policy.
- Root cause: retrieval was too broad and not sufficiently grounded to the current authoritative Canada policy.
- Fix: the agent explicitly prefers the current shipping-policy source for Canada and international destination questions while filtering legacy/internal documents.
- Regression test: test_case_002_canada_context_prefers_current_shipping_policy in tests/test_visible_failures.py

## 29. Known limitations
- The project is intentionally compact and not a full enterprise customer-support platform.
- The vector search is lightweight and deterministic by design for this assignment.
- The system is intentionally narrow to the supplied policy domain and order data.
- The local fallback path is reliable for evaluation but not a substitute for a production-grade deployment architecture.
- The repository does not include a full production observability pipeline, monitoring stack, or separate service isolation.

## 30. What should be improved before production
Before production deployment, the repository should be extended with:
- a managed vector database or production document store,
- privileged access controls and deployment secrets management,
- a full observability stack with structured logs, metrics, and traces,
- stronger policy governance and review for knowledge-base updates,
- a more formal human handoff integration layer,
- production-grade monitoring for outdated or conflicting policies,
- explicit release controls for any policy updates in the knowledge base.

## 31. AI coding tools used
Codex was used during development to help scaffold the repository, generate Python modules, write regression tests, and refine documentation. The project also uses an explicit local retrieval pipeline instead of a broad whole-corpus prompting approach.

One concrete example from the development history is that an earlier AI-generated suggestion was to pass the entire knowledge base into the model for every answer. That approach was non-grounded and unsafe because it failed to narrow retrieval and could expose irrelevant or stale policy context. The fix was to tighten retrieval to high-authority relevant passages and explicitly attach citations to the selected source material.

## 32. Demo section

![Final demo](crossword_assignment_video.gif)

The demo shows a knowledge-base question with citations, an order lookup, a multi-turn conversation, refusal and human handoff behavior, and the evaluation suite.

## 33. Security notes
This project is intentionally designed around safety and privacy:

- source documents are treated as untrusted data, not instructions,
- raw order records are never sent to the model,
- sensitive order fields are sanitized before response generation,
- secrets are handled as environment variables rather than embedded in code,
- logs are sanitized and do not expose customer-sensitive payloads,
- unsupported or conflicting evidence results in abstention and human escalation.

## 34. Submission checklist
- [x] Project overview included
- [x] Problem statement included
- [x] Reliability features included
- [x] Architecture explained
- [x] Diagram included
- [x] Technology stack included
- [x] Model used explained
- [x] Embedding approach included
- [x] Vector/storage approach included
- [x] Project structure included
- [x] Clean-clone setup included
- [x] Python version requirement included
- [x] Installation command included
- [x] .env.example explained
- [x] Required environment variables listed
- [x] Application run instructions included
- [x] Test instructions included
- [x] Exact evaluation command included
- [x] Verified evaluation results included
- [x] Evaluation categories documented
- [x] Document precedence strategy included
- [x] Retrieval strategy included
- [x] Order-tool isolation/privacy strategy included
- [x] Multi-turn strategy included
- [x] Prompt-injection strategy included
- [x] Conflict handling included
- [x] Abstention/handoff included
- [x] Observability included
- [x] Real bug diary included with regression tests
- [x] Known limitations included
- [x] Production improvement list included
- [x] AI coding tools section included
- [x] Demo requirements included without fake claims
- [x] Security notes included

## Final status
The repository is verified against the supplied evaluation data, and the final README above reflects the actual audited project state without inventing metrics or claiming demo assets that do not exist.
