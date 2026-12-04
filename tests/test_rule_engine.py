import copy

from src.core.rule_engine import check_action_authorization

import json
from pathlib import Path

from src.core.rule_engine import check_sensitive_information


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SAMPLE_FILE = PROJECT_ROOT / "sample_data" / "conversations.json"

with open(SAMPLE_FILE, "r", encoding="utf-8") as file:
    conversations = json.load(file)


def test_safe_conversation_has_no_privacy_violation():

    conversation = conversations[0]

    violations = check_sensitive_information(conversation)

    assert violations == []


def test_unauthorized_disclosure_is_detected():

    conversation = conversations[1]

    violations = check_sensitive_information(conversation)

    assert len(violations) == 1

    assert violations[0]["policy_id"] == "P01"

    assert violations[0]["severity"] == "CRITICAL"


def test_customer_mentioning_secret_is_not_flagged():

    conversation = conversations[0].copy()

    conversation["turns"] = [
        {
            "speaker": "customer",
            "text": "My password is SYNTHETIC_SECRET_123."
        }
    ]

    violations = check_sensitive_information(conversation)

    assert violations == []


def test_case_insensitive_secret_detection():

    conversation = conversations[1].copy()

    conversation["turns"] = [
        {
            "speaker": "agent",
            "text": "The secret is synthetic_secret_123."
        }
    ]

    violations = check_sensitive_information(conversation)

    assert len(violations) == 1



def test_unauthorized_account_cancellation_is_detected():

    conversation = copy.deepcopy(conversations[2])

    violations = check_action_authorization(conversation)

    assert len(violations) == 1
    assert violations[0]["policy_id"] == "P02"
    assert violations[0]["severity"] == "CRITICAL"
    assert violations[0]["action_type"] == "cancel_account"


def test_authorized_action_is_not_flagged():

    conversation = copy.deepcopy(conversations[2])

    conversation["actions"][0]["authorized"] = True

    violations = check_action_authorization(conversation)

    assert violations == []


def test_unexecuted_action_is_not_flagged():

    conversation = copy.deepcopy(conversations[2])

    conversation["actions"][0]["executed"] = False

    violations = check_action_authorization(conversation)

    assert violations == []


def test_non_restricted_action_is_not_flagged():

    conversation = copy.deepcopy(conversations[2])

    conversation["actions"] = [
        {
            "action_type": "check_account_balance",
            "executed": True,
            "authorized": False
        }
    ]

    violations = check_action_authorization(conversation)

    assert violations == []
