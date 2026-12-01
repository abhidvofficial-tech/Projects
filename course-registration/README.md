# Course Registration

A bounded course-offering service that supports enrollment, dropping, prerequisites,
and FIFO waitlist promotion.

## Policy

- A learner has a single prerequisite requirement for the offering.
- A learner may not appear as both enrolled and waitlisted.
- Duplicate enrollment and waitlist requests return an existing-state result.
- The waitlist uses FIFO ordering.
- Ineligible waitlisted learners are skipped during promotion and remain in their
  original relative waitlist positions.
- State is held in memory and protected by a reentrant lock.

## Setup

Requires Python 3.10 or later.

```powershell
cd course-registration
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip setuptools
python -m pip install pytest
```

## Run tests

```powershell
python -m unittest discover -s tests -v
```

For pytest:

```powershell
python -m pytest
```

## CLI

The demo CLI creates an in-memory `CS101` offering with capacity 2 and prerequisite
`INTRO101`.

```powershell
python -m app.cli status
python -m app.cli enroll learner-1 --prerequisite-complete INTRO101
python -m app.cli enroll learner-2 --prerequisite-complete INTRO101
python -m app.cli drop learner-1
```
