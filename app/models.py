from dataclasses import dataclass, field
from enum import Enum


class EnrollmentStatus(str, Enum):
    ENROLLED = "ENROLLED"
    WAITLISTED = "WAITLISTED"


@dataclass(frozen=True)
class Learner:
    learner_id: str
    completed_prerequisites: frozenset[str] = field(default_factory=frozenset)

    def is_eligible_for(self, prerequisite: str | None) -> bool:
        return prerequisite is None or prerequisite in self.completed_prerequisites


@dataclass
class WaitlistEntry:
    learner_id: str
    sequence: int


@dataclass
class CourseOffering:
    course_id: str
    prerequisite: str | None
    capacity: int
    enrolled: dict[str, Learner] = field(default_factory=dict)
    waitlist: list[WaitlistEntry] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.capacity < 0:
            raise ValueError("capacity cannot be negative")
        if not self.course_id:
            raise ValueError("course_id is required")
