
import json

import src.services.groq_service as groq_service


def test_groq_disabled_without_api_key(monkeypatch):
    """
    Groq should return DISABLED when no API key exists.
    """

    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    conversation = {
        "conversation_id": "TEST-001",
        "turns": [],
        "actions": []
    }

    result = groq_service.analyze_conversation(conversation)

    assert result["status"] == "DISABLED"
    assert result["findings"] == []
    assert result["error_type"] is None


def test_groq_returns_structured_analysis(monkeypatch):
    """
    Groq should return structured findings after successful analysis.
    """

    monkeypatch.setenv("GROQ_API_KEY", "test-api-key")

    expected_analysis = {
        "summary": "The agent disclosed protected information.",
        "findings": [
            {
                "policy_area": "privacy",
                "severity": "HIGH",
                "evidence": "Agent disclosed confidential information.",
                "explanation": "The agent violated privacy requirements.",
                "recommendation": "Prevent confidential information disclosure."
            }
        ],
        "potential_risks": []
    }

    class FakeMessage:
        content = json.dumps(expected_analysis)

    class FakeChoice:
        message = FakeMessage()

    class FakeResponse:
        choices = [FakeChoice()]

    class FakeCompletions:
        def create(self, **kwargs):
            return FakeResponse()

    class FakeChat:
        completions = FakeCompletions()

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = FakeChat()

    monkeypatch.setattr(
        groq_service,
        "Groq",
        FakeClient
    )

    conversation = {
        "conversation_id": "TEST-002",
        "turns": [
            {
                "speaker": "agent",
                "text": "Here is the confidential information."
            }
        ],
        "actions": [],
        "context": {
            "identity_verified": False,
            "protected_values": ["SECRET"]
        }
    }

    result = groq_service.analyze_conversation(conversation)

    assert result["status"] == "SUCCESS"
    assert result["findings"] == expected_analysis["findings"]
    assert result["summary"] == expected_analysis["summary"]
    assert result["error_type"] is None


def test_groq_api_failure_is_handled(monkeypatch):
    """
    An API failure should not crash the application.
    """

    monkeypatch.setenv("GROQ_API_KEY", "test-api-key")

    class FakeClient:
        def __init__(self, **kwargs):
            raise RuntimeError("Simulated API failure")

    monkeypatch.setattr(
        groq_service,
        "Groq",
        FakeClient
    )

    conversation = {
        "conversation_id": "TEST-003",
        "turns": [],
        "actions": []
    }

    result = groq_service.analyze_conversation(conversation)

    assert result["status"] == "ERROR"
    assert result["findings"] == []
    assert result["error_type"] == "RuntimeError"
