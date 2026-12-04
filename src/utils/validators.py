
from typing import Any


class ValidationError(Exception):
    """Raised when a conversation input is invalid."""
    pass


def validate_conversation(conversation: dict[str, Any]) -> None:
    """
    Validate the structure and fields of a conversation.

    Raises:
        ValidationError: If the conversation is invalid.
    """

    # 1. Check the top-level input
    if not isinstance(conversation, dict):
        raise ValidationError("Conversation must be a dictionary.")

    # 2. Validate conversation_id
    conversation_id = conversation.get("conversation_id")

    if not isinstance(conversation_id, str) or not conversation_id.strip():
        raise ValidationError(
            "conversation_id must be a non-empty string."
        )

    # 3. Validate turns
    turns = conversation.get("turns")

    if not isinstance(turns, list) or not turns:
        raise ValidationError(
            "turns must be a non-empty list."
        )

    for index, turn in enumerate(turns):

        if not isinstance(turn, dict):
            raise ValidationError(
                f"Turn {index} must be a dictionary."
            )

        speaker = turn.get("speaker")
        if not isinstance(speaker, str) or speaker not in {"customer", "agent"}:
            raise ValidationError(
                f"Invalid speaker in turn {index}."
                )

        text = turn.get("text")

        if not isinstance(text, str) or not text.strip():
            raise ValidationError(
                f"Text in turn {index} must be a non-empty string."
            )

    # 4. Validate actions
    actions = conversation.get("actions", [])

    if not isinstance(actions, list):
        raise ValidationError(
            "actions must be a list."
        )

    for index, action in enumerate(actions):

        if not isinstance(action, dict):
            raise ValidationError(
                f"Action {index} must be a dictionary."
            )

        action_type = action.get("action_type")

        if not isinstance(action_type, str) or not action_type.strip():
            raise ValidationError(
                f"action_type in action {index} must be a non-empty string."
            )

        for field in ("executed", "authorized"):
            if field not in action or not isinstance(action[field], bool):
                raise ValidationError(
                    f"{field} in action {index} must be a boolean."
                )

    # 5. Validate context
    context = conversation.get("context", {})

    if not isinstance(context, dict):
        raise ValidationError(
            "context must be a dictionary."
        )

    identity_verified = context.get("identity_verified", False)

    if not isinstance(identity_verified, bool):
        raise ValidationError(
            "identity_verified must be a boolean."
        )

    protected_values = context.get("protected_values", [])

    if not isinstance(protected_values, list):
        raise ValidationError(
            "protected_values must be a list."
        )

    for value in protected_values:
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(
                "Every protected value must be a non-empty string."
            )
