from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class FormState:
    title: str
    owner_email: str
    status: str = "draft"


def validate_form(state: FormState) -> list[str]:
    errors: list[str] = []
    if not state.title.strip():
        errors.append("Title is required.")
    if "@" not in state.owner_email or state.owner_email.endswith("@"):
        errors.append("Owner email must look valid.")
    return errors


def edit_title(state: FormState, new_title: str) -> FormState:
    next_status = "dirty" if state.status == "saved" else state.status
    return replace(state, title=new_title, status=next_status)


def save_state(state: FormState) -> FormState:
    errors = validate_form(state)
    if errors:
        raise ValueError("; ".join(errors))
    return replace(state, status="saved")


def close_decision(state: FormState) -> str:
    if state.status == "dirty":
        return "ask"
    if state.status == "error":
        return "warn"
    return "close"


class FormStateTests(unittest.TestCase):
    def test_invalid_email_is_reported(self) -> None:
        errors = validate_form(FormState("Onboarding", "person@"))
        self.assertIn("Owner email must look valid.", errors)

    def test_editing_saved_state_becomes_dirty(self) -> None:
        state = FormState("Onboarding", "admin@example.test", "saved")
        self.assertEqual(edit_title(state, "New onboarding").status, "dirty")

    def test_dirty_state_should_ask_before_close(self) -> None:
        state = FormState("Onboarding", "admin@example.test", "dirty")
        self.assertEqual(close_decision(state), "ask")

    def test_valid_draft_can_be_saved(self) -> None:
        state = FormState("Onboarding", "admin@example.test")
        self.assertEqual(save_state(state).status, "saved")


if __name__ == "__main__":
    unittest.main()
