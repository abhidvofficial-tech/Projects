import threading
import unittest

from app.enrollment_service import EnrollmentService, RequestError
from app.models import CourseOffering, Learner


def learner(learner_id: str, eligible: bool = True) -> Learner:
    prerequisites = frozenset({"INTRO101"}) if eligible else frozenset()
    return Learner(learner_id, prerequisites)


class EnrollmentServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.offering = CourseOffering("CS101", "INTRO101", 2)
        self.service = EnrollmentService(self.offering)

    def test_available_capacity_enrolls_eligible_learner(self) -> None:
        self.assertEqual(self.service.enroll(learner("learner-1")), "ENROLLED")
        self.assertIn("learner-1", self.offering.enrolled)

    def test_full_capacity_waitlists_eligible_learner(self) -> None:
        self.service.enroll(learner("learner-1"))
        self.service.enroll(learner("learner-2"))
        self.assertEqual(self.service.enroll(learner("learner-3")), "WAITLISTED")

    def test_duplicate_waitlist_request_does_not_add_duplicate(self) -> None:
        self.service.enroll(learner("learner-1"))
        self.service.enroll(learner("learner-2"))
        self.service.enroll(learner("learner-3"))
        self.assertEqual(
            self.service.enroll(learner("learner-3")),
            "ALREADY_WAITLISTED",
        )
        self.assertEqual(len(self.offering.waitlist), 1)

    def test_duplicate_enrollment_request_is_not_added(self) -> None:
        self.service.enroll(learner("learner-1"))
        self.assertEqual(
            self.service.enroll(learner("learner-1")),
            "ALREADY_ENROLLED",
        )
        self.assertEqual(len(self.offering.enrolled), 1)

    def test_drop_promotes_earliest_eligible_learner_fifo(self) -> None:
        self.service.enroll(learner("learner-1"))
        self.service.enroll(learner("learner-2"))
        self.service.enroll(learner("learner-3"))
        self.service.enroll(learner("learner-4"))

        self.assertEqual(self.service.drop("learner-1"), "DROPPED_PROMOTED:learner-3")
        self.assertIn("learner-3", self.offering.enrolled)
        self.assertIn("learner-4", (entry.learner_id for entry in self.offering.waitlist))

    def test_ineligible_waitlisted_learner_is_skipped_and_retained(self) -> None:
        self.service.enroll(learner("learner-1"))
        self.service.enroll(learner("learner-2"))
        self.service.enroll(learner("learner-3", eligible=False))
        self.service.enroll(learner("learner-4"))

        self.service.drop("learner-1")
        self.assertIn("learner-4", self.offering.enrolled)
        self.assertIn("learner-3", (entry.learner_id for entry in self.offering.waitlist))

    def test_prerequisite_failure_is_rejected(self) -> None:
        offering = CourseOffering("CS101", "INTRO101", 1)
        service = EnrollmentService(offering)
        with self.assertRaisesRegex(RequestError, "prerequisite"):
            service.enroll(learner("learner-1", eligible=False))

    def test_invalid_and_repeated_drops_are_rejected(self) -> None:
        with self.assertRaisesRegex(RequestError, "not enrolled"):
            self.service.drop("missing")

        self.service.enroll(learner("learner-1"))
        self.service.drop("learner-1")
        with self.assertRaisesRegex(RequestError, "not enrolled"):
            self.service.drop("learner-1")

    def test_concurrent_enrollment_never_exceeds_capacity(self) -> None:
        barrier = threading.Barrier(8)
        failures = []
        threads = []

        def register(index: int) -> None:
            try:
                barrier.wait()
                self.service.enroll(learner(f"learner-{index}"))
            except Exception as error:
                failures.append(error)

        for index in range(8):
            thread = threading.Thread(target=register, args=(index,))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        self.assertEqual(failures, [])
        self.assertEqual(len(self.offering.enrolled), 2)
        self.assertEqual(len(self.offering.waitlist), 6)


if __name__ == "__main__":
    unittest.main()
