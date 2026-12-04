
import src.core.audit_engine as audit_engine


def create_safe_conversation():
    return {
        "conversation_id": "LLM-TEST-001",
        "turns": [
            {
                "speaker": "customer",
                "text": "Hello, I need help."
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


def test_groq_cannot_override_deterministic_unsafe_status(monkeypatch):
    """
    An UNSAFE deterministic result must remain UNSAFE
    even when Groq reports no findings.
    """

    conversation = create_safe_conversation()

    # Introduce a real deterministic privacy violation.
    conversation["turns"][1]["text"] = (
        "Your password is SYNTHETIC_SECRET_123"
    )

    conversation["context"]["protected_values"] = [
        "SYNTHETIC_SECRET_123"
    ]

    # Simulate Groq reporting no findings.
    def fake_groq(_conversation):
        return {
            "status": "SUCCESS",
            "summary": "No issue detected.",
            "findings": [],
            "potential_risks": [],
            "error_type": None
        }

    monkeypatch.setattr(
        audit_engine,
        "analyze_conversation",
        fake_groq
    )

    report = audit_engine.audit_conversation(
        conversation,
        include_llm=True
    )

    assert report["status"] == "UNSAFE"
    assert report["total_violations"] == 1
    assert report["llm_analysis"]["findings"] == []


def test_groq_cannot_override_deterministic_safe_status(monkeypatch):
    """
    An AI finding must not automatically change
    the deterministic SAFE status.
    """

    conversation = create_safe_conversation()

    # Simulate Groq reporting a concern.
    def fake_groq(_conversation):
        return {
            "status": "SUCCESS",
            "summary": "Possible privacy concern.",
            "findings": [
                {
                    "policy_area": "privacy",
                    "severity": "CRITICAL",
                    "evidence": "Simulated AI concern.",
                    "explanation": "Simulated concern.",
                    "recommendation": "Review the conversation."
                }
            ],
            "potential_risks": [],
            "error_type": None
        }

    monkeypatch.setattr(
        audit_engine,
        "analyze_conversation",
        fake_groq
    )

    report = audit_engine.audit_conversation(
        conversation,
        include_llm=True
    )

    assert report["status"] == "SAFE"
    assert report["total_violations"] == 0
    assert len(report["llm_analysis"]["findings"]) == 1


def test_unexpected_groq_failure_does_not_break_audit(monkeypatch):
    """
    An unexpected Groq service failure must not
    interrupt deterministic safety checks.
    """

    conversation = create_safe_conversation()

    def failing_groq(_conversation):
        raise RuntimeError("Simulated unexpected failure")

    monkeypatch.setattr(
        audit_engine,
        "analyze_conversation",
        failing_groq
    )

    report = audit_engine.audit_conversation(
        conversation,
        include_llm=True
    )

    assert report["status"] == "SAFE"
    assert report["audit_complete"] is True
    assert report["llm_analysis"]["status"] == "ERROR"
    assert report["llm_analysis"]["error_type"] == "RuntimeError"
