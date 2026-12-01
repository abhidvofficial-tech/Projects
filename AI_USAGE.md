# AI-Assisted Engineering Record

AI assistance was used as an engineering aid while the implementation and decisions
remained under independent review. The work is organized below by milestone, from
initial decomposition through final verification.

## Milestone 1: Scope and architecture

### Prompt

> "Design a bounded course enrollment service with one offering and a FIFO waitlist."

### Why this prompt was chosen

This prompt established the product boundary before implementation. It asked for an
architecture that could be useful without introducing catalogs, databases, or unrelated
registration features.

### Relevant response excerpt

> "Separate the domain models, enrollment service, CLI adapter, and focused tests. Keep
> learner state explicit and make promotion an atomic operation."

### Decision

Accepted the separation of models and service behavior. Rejected additional
infrastructure and configured policy engines because they exceeded the scoped workflow.

### Files and decisions informed

- [app/models.py](app/models.py): course offering, learner, enrollment state, and waitlist entry.
- [app/enrollment_service.py](app/enrollment_service.py): service boundary and state mutations.
- [app/cli.py](app/cli.py): demonstration adapter without persistence.
- [DESIGN.md](DESIGN.md): documented state invariants and implementation boundaries.

### Verification

The resulting APIs were exercised through unit tests and manually reviewed to confirm
that capacity, enrollment, and waitlist collections remained consistent.

## Milestone 2: Behavioral edge cases

### Prompt

> "Identify edge cases for enrollment, dropping, promotion, duplicate requests, and
> prerequisite failures."

### Why this prompt was chosen

The feature's correctness depends more on state transitions than on presentation or
data volume. This prompt was intended to expose invalid states and missing test coverage.

### Relevant response excerpt

> "Cover available and full capacity, duplicate enrollment and waitlist submissions,
> repeated drops, missing learners, prerequisite failures, and FIFO promotion."

### Decision

Accepted these edge cases and mapped each one to a focused test. The implementation
also explicitly distinguishes `ALREADY_ENROLLED`, `ALREADY_WAITLISTED`, and
`RequestError` responses.

### Files and decisions informed

- [tests/test_enrollment_service.py](tests/test_enrollment_service.py): added state
  transition and invalid-operation coverage.
- [app/enrollment_service.py](app/enrollment_service.py): duplicate submissions and
  invalid drops return clear results without state mutation.

### Verification

The suite was run with `unittest`; all enrollment and drop edge-case tests passed.

## Milestone 3: Prerequisite and waitlist policy

### Prompt

> "Review promotion behavior for an ineligible learner at the front of the waitlist.
> Choose whether to skip or remove the learner and apply the policy consistently."

### Why this prompt was chosen

The prompt required an explicit policy for ambiguous queue behavior rather than leaving
the result implicit in implementation code.

### Relevant response excerpt

> "Skip ineligible learners during promotion and retain them in their existing relative
> waitlist positions. Remove only the promoted learner."

### Decision

Accepted the skip-and-retain policy. This policy is easy to explain and prevents an
ineligible learner from blocking processing while avoiding queue loss or reordering.

### Files and decisions informed

- [app/enrollment_service.py](app/enrollment_service.py): searches for the earliest
  eligible entry while preserving all ineligible entries.
- [tests/test_enrollment_service.py](tests/test_enrollment_service.py): verifies that
  an ineligible learner is skipped and retained while a later eligible learner is promoted.
- [DESIGN.md](DESIGN.md): records the policy and waitlist invariant.

### Verification

The dedicated `test_ineligible_waitlisted_learner_is_skipped_and_retained` test passed.
The result was also reviewed against the service state after promotion.

## Milestone 4: Concurrency and atomicity

### Prompt

> "Review concurrent enrollment for this in-memory service and propose a focused
> verification approach."

### Why this prompt was chosen

Capacity is a correctness-sensitive invariant. Because concurrent requests could otherwise
observe or mutate the offering between the capacity check and state update, the prompt
focused on making the mutation atomic.

### Relevant response excerpt

> "Protect state changes with a lock and add a barrier-based test that starts several
> enrollment requests at the same time."

### Decision

Accepted locking for one service instance. The test is concurrency-focused but realistic
for the in-memory scope. Distributed locking and persistence were not added because the
project is explicitly a bounded, in-process prototype.

### Files and decisions informed

- [app/enrollment_service.py](app/enrollment_service.py): `RLock` protects enrollment,
  dropping, and promotion.
- [tests/test_enrollment_service.py](tests/test_enrollment_service.py): barrier test
  verifies capacity and waitlist counts after simultaneous enrollment.
- [DESIGN.md](DESIGN.md): documents the single-process concurrency boundary.

### Verification

An eight-thread registration test passed and confirmed exactly two enrolled learners and
six waitlisted learners.

## Independent review and changes

AI-generated suggestions were not treated as authoritative. The implementation was
reviewed for:

- State consistency across enrollment and waitlist collections.
- Atomic capacity checks and mutations.
- Learner uniqueness across both states.
- Preservation of ineligible waitlist entries.
- Clear behavior for invalid and repeated operations.

The suggestion to use learner snapshots in waitlist entries was reviewed and retained
because eligibility must remain associated with the original waitlist request. The
suggestion to add persistence or a configurable policy engine was rejected because it
would expand the project beyond the bounded feature.

## Verification evidence

Run the complete suite from the project root:

```powershell
python -m unittest discover -s tests -v
```

Observed result:

```text
Ran 9 tests
OK
```

The suite covers:

- Available capacity.
- Full capacity.
- Duplicate enrollment.
- Duplicate waitlisting.
- Earliest-eligible FIFO promotion.
- Skipped ineligible waitlist entries.
- Prerequisite failure.
- Invalid and repeated drops.
- Concurrent enrollment.
