from threading import RLock

from .models import CourseOffering, Learner, WaitlistEntry


class RequestError(ValueError):
    """A requested operation is invalid in the current registration state."""


class EnrollmentService:
    """Manages enrollment and waitlist promotion for one course offering."""

    def __init__(self, offering: CourseOffering) -> None:
        self.offering = offering
        self._lock = RLock()
        self._next_sequence = 1
        self._waitlist_learners: dict[str, Learner] = {}

    def enroll(self, learner: Learner) -> str:
        if not learner.learner_id:
            raise RequestError("learner_id is required")

        with self._lock:
            if learner.learner_id in self.offering.enrolled:
                return "ALREADY_ENROLLED"

            if any(
                entry.learner_id == learner.learner_id
                for entry in self.offering.waitlist
            ):
                return "ALREADY_WAITLISTED"

            eligible = learner.is_eligible_for(self.offering.prerequisite)
            if len(self.offering.enrolled) < self.offering.capacity:
                if not eligible:
                    raise RequestError("learner does not satisfy the prerequisite")
                self.offering.enrolled[learner.learner_id] = learner
                return "ENROLLED"

            self.offering.waitlist.append(
                WaitlistEntry(
                    learner_id=learner.learner_id,
                    sequence=self._next_sequence,
                )
            )
            self._waitlist_learners[learner.learner_id] = learner
            self._next_sequence += 1
            return "WAITLISTED"

    def drop(self, learner_id: str) -> str:
        if not learner_id:
            raise RequestError("learner_id is required")

        with self._lock:
            learner = self.offering.enrolled.pop(learner_id, None)
            if learner is None:
                raise RequestError("learner is not enrolled")

            promoted = self._promote_waitlist()
            return "DROPPED" if promoted is None else f"DROPPED_PROMOTED:{promoted}"

    def _promote_waitlist(self) -> str | None:
        """Promote the earliest eligible waitlisted learner."""
        promoted = None
        while len(self.offering.enrolled) < self.offering.capacity:
            eligible_entry = next(
                (
                    (index, entry)
                    for index, entry in enumerate(self.offering.waitlist)
                    if entry.learner_id in self._waitlist_learners
                    and self._waitlist_learners[entry.learner_id].is_eligible_for(
                        self.offering.prerequisite
                    )
                ),
                None,
            )
            if eligible_entry is None:
                break

            index, entry = eligible_entry
            learner = self._waitlist_learners.pop(entry.learner_id)
            self.offering.enrolled[entry.learner_id] = learner
            promoted = entry.learner_id
            del self.offering.waitlist[index]

        if promoted is not None:
            return promoted
        return None
