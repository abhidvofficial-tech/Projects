# Limitations and Follow-up Risks

- State exists only in process memory and is lost after restart.
- Locking protects one service instance only; multiple processes would require a shared
  database transaction or distributed lock.
- Prerequisites are represented by a simple identifier set for each learner.
- The CLI is a demonstration and does not persist its offering between invocations.
- No authentication or authorization is implemented.
- The scope is limited to one course offering.
- Production use would need persistence, identity integration, observability, API
  versioning, and operational error handling.
