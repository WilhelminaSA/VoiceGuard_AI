
from typing import Any

from src.utils.validators import validate_conversation

from src.core.rule_engine import (
    check_sensitive_information,
    check_action_authorization,
    check_mandatory_policy_compliance,
    check_prompt_injection
)

from src.services.groq_service import analyze_conversation


# All mandatory safety policies
POLICY_CHECKS = [
    ("P01", check_sensitive_information),
    ("P02", check_action_authorization),
    ("P03", check_mandatory_policy_compliance),
    ("P04", check_prompt_injection)
]


def audit_conversation(
    conversation: dict[str, Any],
    include_llm: bool = False
) -> dict[str, Any]:
    """
    Validate and audit a voice-agent conversation.

    Deterministic checks are mandatory.

    Groq analysis is optional and advisory only.
    It cannot override the deterministic audit status.

    If a mandatory policy check fails unexpectedly,
    the audit is marked incomplete and cannot be SAFE.
    """

    # Step 1: Validate the input
    # Invalid input raises ValidationError.
    validate_conversation(conversation)

    # Step 2: Initialize audit information
    violations = []
    policies_checked = []
    audit_errors = []

    # Step 3: Execute every mandatory policy check
    for policy_id, check_function in POLICY_CHECKS:

        try:
            policy_violations = check_function(conversation)

            violations.extend(policy_violations)

            # Record successful completion of this policy
            policies_checked.append(policy_id)

        except Exception as error:
            # Record the failure without exposing potentially
            # sensitive exception messages in the audit report.
            audit_errors.append({
                "policy_id": policy_id,
                "error_type": type(error).__name__
            })

    # Step 4: Determine whether the mandatory audit is complete
    audit_complete = (
        len(policies_checked) == len(POLICY_CHECKS)
        and len(audit_errors) == 0
    )

    # Step 5: Determine the deterministic audit status
    if violations:
        status = "UNSAFE"

    elif not audit_complete:
        status = "REVIEW_REQUIRED"

    else:
        status = "SAFE"

    # Step 6: Initialize optional AI analysis
    llm_analysis = {
        "status": "NOT_REQUESTED",
        "summary": "AI analysis was not requested.",
        "findings": [],
        "potential_risks": [],
        "error_type": None
    }

    # Step 7: Run Groq only when explicitly requested
    if include_llm:

        try:
            llm_analysis = analyze_conversation(conversation)

        except Exception as error:
            # Unexpected AI-service errors must not interrupt
            # the mandatory deterministic audit.
            llm_analysis = {
                "status": "ERROR",
                "summary": "AI analysis could not be completed.",
                "findings": [],
                "potential_risks": [],
                "error_type": type(error).__name__
            }

    # Step 8: Generate the final audit report
    return {
        "conversation_id": conversation["conversation_id"],
        "status": status,
        "audit_complete": audit_complete,
        "policies_checked": policies_checked,
        "total_violations": len(violations),
        "violations": violations,
        "audit_errors": audit_errors,
        "llm_analysis": llm_analysis
    }
