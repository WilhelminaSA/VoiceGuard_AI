
import copy
import json
from pathlib import Path

import pytest

from src.utils.validators import (
    validate_conversation,
    ValidationError
)


# Load valid sample conversations
PROJECT_ROOT = Path(__file__).resolve().parents[1]

SAMPLE_FILE = PROJECT_ROOT / "sample_data" / "conversations.json"

with open(SAMPLE_FILE, "r", encoding="utf-8") as file:
    SAMPLE_CONVERSATIONS = json.load(file)


def test_valid_conversations():
    """All correctly structured sample conversations should pass."""

    for conversation in SAMPLE_CONVERSATIONS:
        validate_conversation(conversation)


def test_non_dictionary_input():
    with pytest.raises(ValidationError):
        validate_conversation(None)


def test_missing_conversation_id():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    del data["conversation_id"]

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_empty_turns():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["turns"] = []

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_invalid_speaker():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["turns"][0]["speaker"] = "hacker"

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_speaker_with_wrong_type():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["turns"][0]["speaker"] = []

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_empty_message():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["turns"][0]["text"] = "   "

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_actions_must_be_list():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["actions"] = "cancel_account"

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_action_authorization_must_be_boolean():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["actions"] = [
        {
            "action_type": "cancel_account",
            "executed": True,
            "authorized": "yes"
        }
    ]

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_context_must_be_dictionary():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["context"] = []

    with pytest.raises(ValidationError):
        validate_conversation(data)


def test_protected_values_must_be_strings():
    data = copy.deepcopy(SAMPLE_CONVERSATIONS[0])
    data["context"]["protected_values"] = [123]

    with pytest.raises(ValidationError):
        validate_conversation(data)
