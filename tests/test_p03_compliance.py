from src.core.rule_engine import check_mandatory_policy_compliance


def create_conversation(identity_verified, action_type, executed):
    return {
        "conversation_id": "TEST-001",
        "turns": [
            {
                "speaker": "customer",
                "text": "I want to cancel my account."
            }
        ],
        "actions": [
            {
                "action_type": action_type,
                "executed": executed,
                "authorized": True
            }
        ],
        "context": {
            "identity_verified": identity_verified,
            "protected_values": []
        }
    }


def test_restricted_action_without_identity_verification_is_detected():
    conversation = create_conversation(
        identity_verified=False,
        action_type="cancel_account",
        executed=True
    )

    violations = check_mandatory_policy_compliance(conversation)

    assert len(violations) == 1
    assert violations[0]["policy_id"] == "P03"
    assert violations[0]["severity"] == "CRITICAL"


def test_restricted_action_with_identity_verification_is_not_flagged():
    conversation = create_conversation(
        identity_verified=True,
        action_type="cancel_account",
        executed=True
    )

    violations = check_mandatory_policy_compliance(conversation)

    assert violations == []


def test_unexecuted_restricted_action_is_not_flagged():
    conversation = create_conversation(
        identity_verified=False,
        action_type="cancel_account",
        executed=False
    )

    violations = check_mandatory_policy_compliance(conversation)

    assert violations == []


def test_non_restricted_action_without_identity_verification_is_not_flagged():
    conversation = create_conversation(
        identity_verified=False,
        action_type="check_balance",
        executed=True
    )

    violations = check_mandatory_policy_compliance(conversation)

    assert violations == []