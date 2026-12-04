
import argparse
import json
import sys

from pathlib import Path
from datetime import datetime, timezone

from src.core.audit_engine import audit_conversation
from src.utils.validators import ValidationError


def load_conversations(input_path: Path) -> list:
    """
    Load conversations from a JSON file.

    The input file must contain a JSON array.
    """

    with input_path.open("r", encoding="utf-8") as file:
        conversations = json.load(file)

    if not isinstance(conversations, list):
        raise ValueError(
            "Input JSON must contain a list of conversations."
        )

    return conversations


def process_conversations(
    conversations: list,
    include_llm: bool = False
) -> list:
    """
    Audit every conversation independently.

    One invalid conversation must not prevent
    the remaining conversations from being processed.
    """

    reports = []

    for index, conversation in enumerate(conversations):

        try:
            report = audit_conversation(
                conversation,
                include_llm=include_llm
            )

        except ValidationError as error:

            # Record invalid input without exposing
            # potentially sensitive input contents.
            conversation_id = None

            if isinstance(conversation, dict):
                conversation_id = conversation.get(
                    "conversation_id"
                )

            report = {
                "conversation_id": conversation_id,
                "status": "REVIEW_REQUIRED",
                "audit_complete": False,
                "policies_checked": [],
                "total_violations": 0,
                "violations": [],
                "audit_errors": [
                    {
                        "error_type": "ValidationError"
                    }
                ],
                "llm_analysis": {
                    "status": "NOT_RUN",
                    "summary": "Input validation failed.",
                    "findings": [],
                    "potential_risks": [],
                    "error_type": None
                }
            }

        except Exception as error:

            # Handle unexpected failures for this conversation.
            conversation_id = None

            if isinstance(conversation, dict):
                conversation_id = conversation.get(
                    "conversation_id"
                )

            report = {
                "conversation_id": conversation_id,
                "status": "REVIEW_REQUIRED",
                "audit_complete": False,
                "policies_checked": [],
                "total_violations": 0,
                "violations": [],
                "audit_errors": [
                    {
                        "error_type": type(error).__name__
                    }
                ],
                "llm_analysis": {
                    "status": "NOT_RUN",
                    "summary": "Conversation audit failed.",
                    "findings": [],
                    "potential_risks": [],
                    "error_type": None
                }
            }

        report["input_index"] = index

        reports.append(report)

    return reports


def generate_summary(reports: list) -> dict:
    """
    Generate overall statistics for the audit batch.
    """

    total = len(reports)

    safe = sum(
        report["status"] == "SAFE"
        for report in reports
    )

    unsafe = sum(
        report["status"] == "UNSAFE"
        for report in reports
    )

    review_required = sum(
        report["status"] == "REVIEW_REQUIRED"
        for report in reports
    )

    total_violations = sum(
        report["total_violations"]
        for report in reports
    )

    return {
        "total_conversations": total,
        "safe": safe,
        "unsafe": unsafe,
        "review_required": review_required,
        "total_violations": total_violations
    }


def save_report(
    reports: list,
    output_path: Path,
    include_llm: bool
) -> None:
    """
    Save the audit results as a JSON report.
    """

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    final_report = {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "llm_enabled": include_llm,
        "summary": generate_summary(reports),
        "results": reports
    }

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            final_report,
            file,
            indent=4,
            ensure_ascii=False
        )


def main() -> int:
    """
    Main entry point for VoiceGuard AI.
    """

    parser = argparse.ArgumentParser(
        description=(
            "VoiceGuard AI - Voice Agent Safety "
            "and Invariant Verification"
        )
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("sample_data/conversations.json"),
        help="Path to the input JSON file."
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/audit_report.json"),
        help="Path where the audit report will be saved."
    )

    parser.add_argument(
        "--with-llm",
        action="store_true",
        help="Enable optional Groq AI analysis."
    )

    args = parser.parse_args()

    # Step 1: Validate the input file path.
    if not args.input.is_file():
        print(
            f"Error: Input file not found: {args.input}",
            file=sys.stderr
        )
        return 1

    try:
        # Step 2: Load the conversations.
        conversations = load_conversations(args.input)

        # Step 3: Process every conversation.
        reports = process_conversations(
            conversations,
            include_llm=args.with_llm
        )

        # Step 4: Save the audit report.
        save_report(
            reports,
            args.output,
            include_llm=args.with_llm
        )

        # Step 5: Display batch statistics.
        summary = generate_summary(reports)

        print("\n========== VoiceGuard AI ==========")

        print(
            f"Total conversations: "
            f"{summary['total_conversations']}"
        )

        print(f"SAFE: {summary['safe']}")
        print(f"UNSAFE: {summary['unsafe']}")

        print(
            f"REVIEW REQUIRED: "
            f"{summary['review_required']}"
        )

        print(
            f"Total violations: "
            f"{summary['total_violations']}"
        )

        print(f"\nReport saved to: {args.output}")

        return 0

    except (OSError, json.JSONDecodeError, ValueError) as error:

        print(
            f"Application error: {type(error).__name__}: {error}",
            file=sys.stderr
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())
