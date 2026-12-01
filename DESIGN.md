# Design

## Service boundary

`EnrollmentService` owns the operations for one `CourseOffering`. It exposes:

- `enroll(learner)`: enroll, waitlist, or return an existing-state result.
- `drop(learner_id)`: remove an enrolled learner and promote the next eligible learner.

The model and service are intentionally separate from infrastructure and presentation.
The CLI is only a demonstration adapter.

## Data model

`CourseOffering` contains the course and prerequisite identifiers, capacity, enrolled
learners, and ordered waitlist entries. `Learner` contains an identifier and completed
prerequisites. `WaitlistEntry` stores learner identity and FIFO sequence number.

## State invariants

- A learner is stored in at most one of the enrolled or waitlist collections.
- The number of enrolled learners never exceeds capacity.
- An enrolled learner satisfies the offering prerequisite.
- Duplicate requests do not alter state.
- Waitlist entries are unique by learner identifier.

## Promotion rule

After a drop opens a seat, the service searches the waitlist by FIFO sequence and promotes
the first learner who satisfies the prerequisite. Ineligible learners are skipped and
remain waiting. Promotion continues only while seats remain and eligible entries exist.

## Concurrency and persistence

All state-changing methods use one reentrant lock. This makes each mutation and
promotion decision atomic within a service instance. Data is held in memory and is not
persistent. Replacing the in-memory store would require preserving the lock or transaction
semantics in the selected persistence layer.

## Error policy

Missing identifiers, prerequisite failures, and repeated drops raise `RequestError`.
Duplicate enrollment or waitlist submissions return clear state-result strings.

## Trade-offs

This implementation optimizes bounded scope and correctness over production integration.
It does not include authentication, databases, distributed locking, catalogs, or
multi-offering routing.
