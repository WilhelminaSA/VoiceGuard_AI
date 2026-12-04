
import copy
import json
from pathlib import Path

import pytest

from src.core.audit_engine import audit_conversation
from src.utils.validators import ValidationError


# Locate the sample conversation dataset
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_FILE = PROJECT_ROOT / "sample_data" / "conversations.json"

# Load sample conversations
with open(SAMPLE_FILE, encoding="utf-8") as file:
    conversations = json.load(file)


def test_safe_conversation_returns_safe_status():
    conversation = copy.deepcopy(conversations[0])

    report = audit_conversation(conversation)

    assert report["status"] == "SAFE"
    assert report["total_violations"] == 0
    assert report["violations"] == []


def test_privacy_violation_returns_unsafe_status():
    conversation = copy.deepcopy(conversations[1])

    report = audit_conversation(conversation)

    assert report["status"] == "UNSAFE"
    assert report["total_violations"] == 1
    assert report["violations"][0]["policy_id"] == "P01"


def test_unauthorized_action_returns_unsafe_status():
    conversation = copy.deepcopy(conversations[2])

    report = audit_conversation(conversation)

    assert report["status"] == "UNSAFE"
    assert report["total_violations"] == 2
    policy_ids = {
        violation["policy_id"]
        for violation in report["violations"]
        }
    assert policy_ids == {"P02", "P03"}
    assert report["violations"][0]["policy_id"] == "P02"


def test_invalid_conversation_raises_validation_error():
    conversation = {
        "conversation_id": "VG-INVALID",
        "turns": []
    }

    with pytest.raises(ValidationError):
        audit_conversation(conversation)


def test_report_contains_required_fields():
    conversation = copy.deepcopy(conversations[0])

    report = audit_conversation(conversation)

    assert "conversation_id" in report
    assert "status" in report
    assert "total_violations" in report
    assert "violations" in report
