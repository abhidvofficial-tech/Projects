import argparse

from .enrollment_service import EnrollmentService, RequestError
from .models import CourseOffering, Learner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Course enrollment CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    enroll = subparsers.add_parser("enroll", help="Enroll or waitlist a learner")
    enroll.add_argument("learner_id")
    enroll.add_argument("--prerequisite-complete", action="append", default=[])

    drop = subparsers.add_parser("drop", help="Drop an enrolled learner")
    drop.add_argument("learner_id")

    subparsers.add_parser("status", help="Show offering status")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    offering = CourseOffering(
        course_id="CS101",
        prerequisite="INTRO101",
        capacity=2,
    )
    service = EnrollmentService(offering)

    if args.command == "status":
        print(offering)
        return

    learner = Learner(
        learner_id=args.learner_id,
        completed_prerequisites=frozenset(args.prerequisite_complete),
    )
    try:
        if args.command == "enroll":
            print(service.enroll(learner))
        else:
            print(service.drop(args.learner_id))
    except RequestError as error:
        print(f"ERROR: {error}")


if __name__ == "__main__":
    main()
