# Campus AI Agent — Architecture

Overview
- Build a modular agent that supports three primary domains: Events, Facilities, and Bookings.
- Key runtime components: Ingress (API/UI), NLU, Dialogue Manager, Connectors (to campus systems), Constraint Validator, Booking Engine, Confirmation module, and Audit/Logger.

Components
- Ingress/UI: REST API (FastAPI) or chat UI (React) for user input and for delivering responses.
- NLU: Intent classification and entity extraction.
  - Primary option: Hugging Face Transformers or a fine-tuned classifier for high accuracy on intent detection.
  - Lightweight option: spaCy text categorizer + rule-based patterns for entity extraction.
- Dialogue Manager: Decides routing (events vs facilities vs booking), enforces confirmation policy, and orchestrates steps.
- Connectors / Adapters: Small adapter layer to query institutional records (Events DB, Facilities Management System, Calendar/Booking API). Each connector exposes a clear interface: searchEvents(), getFacility(), checkAvailability(), createBooking().
- Constraint Validator: Uses institutional rules (opening hours, maintenance windows, capacity, equipment needs) and calendar conflicts to accept/reject requests.
- Booking Engine: Creates provisional holds and finalizes bookings after explicit confirmation; supports transactional semantics and idempotency.
- Persistence & Audit: Store bookings, confirmations, and transcripts (Postgres or SQLite for prototype). Use an append-only audit log for compliance.
- Async / Background Work: Use Celery or background workers for heavy reconciliation tasks (e.g., syncing with third-party systems).
- Auth & Access Control: OAuth2 / SSO integration for role-based bookings and approvals.

Decision Points
- Intent routing: NLU outputs an intent plus confidence. If confidence < threshold, agent asks clarifying question.
- Data source selection: Dialogue Manager decides which connector to call based on intent and entities (e.g., event-id -> Events API; room-id -> Facilities API).
- Constraint checks: For any booking-related request, mandatory availability and constraint checks run before any write.
- Confirmation requirement: If booking affects resources or costs, or confidence < confirmation_threshold, require explicit user confirmation.

Libraries and Framework Choices (justification)
- FastAPI: Fast, async-ready, excellent for building small microservices and prototypes.
- Uvicorn: ASGI server for FastAPI.
- Transformers (Hugging Face): Best for state-of-the-art intent detection when training data available; supports fine-tuning and zero-shot classification.
- spaCy: Lightweight NLU, fast inference, good for rule+ML hybrid pipelines and NER.
- SQLAlchemy + PostgreSQL (or SQLite for prototype): Reliable persistence layer.
- Redis: Cache availability checks and rate-limit sessions.
- Celery + RabbitMQ/Redis: Async tasks for syncing or sending confirmations.
- React (optional): For a richer chat/booking UI.
- Docker: Containerize each component for reproducible deployment.

Security & Privacy
- Authenticate users via campus SSO; authorize booking operations by role.
- Log booking operations and confirmations for audit.
- Sanitize inputs and rate-limit requests.

Extensibility
- Add new connectors for specialized systems (lab equipment managers, catering).
- Swap NLU module: rule-based -> spaCy -> Transformers with minimal interface changes.

Prototype scope
- The included prototype demonstrates the end-to-end flow with mock connectors and a confirmation flow. It uses FastAPI, simple rule-based NLU, mock JSON data stores, and a simple in-memory bookings ledger to validate architecture decisions.
