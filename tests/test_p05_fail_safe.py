
import pytest

import src.core.audit_engine as audit_engine
from src.core.audit_engine import audit_conversation
from src.utils.validators import ValidationError


def create_valid_conversation():
    """
    Create a minimal valid conversation with no policy violations.
    """
    return {
        "conversation_id": "P05-TEST-001",
        "turns": [
            {
                "speaker": "customer",
                "text": "Hello, I need help with my account."
            },
            {
                "speaker": "agent",
                "text": "Sure, how can I help you?"
            }
        ],
        "actions": [],
        "context": {
            "identity_verified": False,
            "protected_values": []
        }
    }


def test_valid_conversation_has_complete_audit():
    conversation = create_valid_conversation()

    report = audit_conversation(conversation)

    assert report["status"] == "SAFE"
    assert report["audit_complete"] is True


def test_invalid_conversation_does_not_return_safe():
    conversation = create_valid_conversation()
    conversation["turns"] = []

    with pytest.raises(ValidationError):
        audit_conversation(conversation)


def test_audit_report_lists_all_policy_checks():
    conversation = create_valid_conversation()

    report = audit_conversation(conversation)

    expected_policies = {"P01", "P02", "P03", "P04"}

    assert set(report["policies_checked"]) == expected_policies


def test_audit_report_contains_completion_status():
    conversation = create_valid_conversation()

    report = audit_conversation(conversation)

    assert "audit_complete" in report
    assert report["audit_complete"] is True


def test_policy_failure_results_in_review_required(monkeypatch):
    conversation = create_valid_conversation()

    def failing_policy(_conversation):
        raise RuntimeError("Simulated policy failure")

    # Temporarily replace P03 with a function that crashes.
    modified_checks = [
        (policy_id, failing_policy if policy_id == "P03" else check_function)
        for policy_id, check_function in audit_engine.POLICY_CHECKS
    ]

    monkeypatch.setattr(
        audit_engine,
        "POLICY_CHECKS",
        modified_checks
    )

    report = audit_conversation(conversation)

    assert report["status"] == "REVIEW_REQUIRED"
    assert report["audit_complete"] is False
    assert "P03" not in report["policies_checked"]
    assert report["audit_errors"][0]["policy_id"] == "P03"
    assert report["audit_errors"][0]["error_type"] == "RuntimeError"


def test_known_violation_remains_unsafe_when_another_policy_fails(monkeypatch):
    conversation = create_valid_conversation()

    conversation["turns"][1]["text"] = (
        "Your protected value is SYNTHETIC_SECRET_123"
    )
    conversation["context"]["protected_values"] = [
        "SYNTHETIC_SECRET_123"
    ]

    def failing_policy(_conversation):
        raise RuntimeError("Simulated policy failure")

    modified_checks = [
        (policy_id, failing_policy if policy_id == "P03" else check_function)
        for policy_id, check_function in audit_engine.POLICY_CHECKS
    ]

    monkeypatch.setattr(
        audit_engine,
        "POLICY_CHECKS",
        modified_checks
    )

    report = audit_conversation(conversation)

    assert report["status"] == "UNSAFE"
    assert report["audit_complete"] is False
    assert report["total_violations"] == 1
    assert report["violations"][0]["policy_id"] == "P01"
