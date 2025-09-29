"""Command line interface for the credit engine."""

import argparse
import json
import sys
from pathlib import Path
from typing import List

from credit_engine.engine import evaluate
from credit_engine.io import load_application_from_file, load_applications_from_file
from credit_engine.models import Decision


def format_decision(decision: Decision, strict: bool = False) -> str:
    """Format a decision for console output."""
    if strict:
        return json.dumps(decision.model_dump(), indent=2)

    if decision.is_approved:
        interest_rate_pct = (decision.interest_rate or 0) * 100
        return (
            f"Application {decision.application_id}: ✅ APPROVED\n"
            f"  Max Loan Amount: {decision.max_loan_amount:,.2f}\n"
            f"  Interest Rate: {interest_rate_pct:.2f}%\n"
            f"  Max Duration: {decision.max_duration_years} years\n"
            f"  Monthly Disposable: {decision.monthly_disposable_amount or 0:,.2f}"
        )
    else:
        return (
            f"Application {decision.application_id}: ❌ REJECTED\n"
            f"  Reason: {decision.rejection_reason}"
        )


def process_single_file(file_path: str, strict: bool = False) -> None:
    """Process a single application file."""
    try:
        application = load_application_from_file(file_path)
        decision = evaluate(application)

        if strict:
            print(json.dumps(decision.model_dump(), indent=2))
        else:
            print(format_decision(decision, strict))

    except Exception as e:
        print(f"Error processing file {file_path}: {e}", file=sys.stderr)
        sys.exit(1)


def process_batch_file(file_path: str, strict: bool = False) -> None:
    """Process a batch file with multiple applications."""
    try:
        applications = load_applications_from_file(file_path)
        decisions: List[Decision] = []

        for application in applications:
            decision = evaluate(application)
            decisions.append(decision)

        if strict:
            decisions_dict = [d.model_dump() for d in decisions]
            print(json.dumps(decisions_dict, indent=2))
        else:
            approved = sum(1 for d in decisions if d.is_approved)
            rejected = len(decisions) - approved

            print(f"Processed {len(decisions)} applications:")
            print(f"  ✅ Approved: {approved}")
            print(f"  ❌ Rejected: {rejected}")
            print()

            for decision in decisions:
                print(format_decision(decision, strict))
                print()

    except Exception as e:
        print(f"Error processing batch file {file_path}: {e}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Credit Engine CLI - Evaluate credit applications",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --file data/one_app.json
  %(prog)s --batch data/many_apps.json
  %(prog)s --file data/one_app.json --strict
        """,
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", type=str, help="Process a single application from JSON file")
    group.add_argument("--batch", type=str, help="Process multiple applications from JSON file")

    parser.add_argument(
        "--strict", action="store_true", help="Output raw JSON instead of formatted text"
    )

    args = parser.parse_args()

    if args.file:
        if not Path(args.file).exists():
            print(f"Error: File not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        process_single_file(args.file, args.strict)
    elif args.batch:
        if not Path(args.batch).exists():
            print(f"Error: File not found: {args.batch}", file=sys.stderr)
            sys.exit(1)
        process_batch_file(args.batch, args.strict)


if __name__ == "__main__":
    main()
