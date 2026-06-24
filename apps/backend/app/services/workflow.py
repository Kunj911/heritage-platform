from app.core.exceptions import ValidationException

class WorkflowEngine:
    # Set of valid status state transitions
    VALID_TRANSITIONS = {
        "draft": {"submitted"},
        "submitted": {"under_review"},
        "under_review": {"approved", "rejected", "changes_requested"},
        "changes_requested": {"draft"},
        "approved": {"published"},
        "published": {"archived"},
        "rejected": set(),
        "archived": set()
    }

    @classmethod
    def validate_transition(cls, current_status: str, next_status: str) -> None:
        allowed = cls.VALID_TRANSITIONS.get(current_status, set())
        if next_status not in allowed:
            raise ValidationException(
                f"Invalid workflow state transition: '{current_status}' to '{next_status}' is not permitted."
            )
