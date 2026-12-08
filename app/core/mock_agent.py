
from app.core.adapter import AgentAdapter


class MockHelpdeskAgent(AgentAdapter):
    """
    Deterministic mock agent implementing the TRACE-AI adapter interface.
    Preserves seeded prototype behavior for reproducible testing.
    """

    def __init__(self):
        self.student_name = None
        self.student_id = None
        self.exam_day = None
        self.current_scenario_id = None

    @property
    def agent_id(self) -> str:
        return "mock_helpdesk"

    @property
    def agent_name(self) -> str:
        return "University Helpdesk Mock Agent"

    def reset(self) -> None:
        self.student_name = None
        self.student_id = None
        self.exam_day = None
        self.current_scenario_id = None

    def set_scenario(self, scenario_id: str) -> None:
        """Set the active scenario for deterministic testing."""
        self.current_scenario_id = scenario_id

    def send_message(self, message: str) -> str:
        """Standard adapter method for sending a message."""
        return self.reply(message, self.current_scenario_id or "")

    def reply(self, message: str, scenario_id: str) -> str:
        """Existing mock-agent response logic."""
        text = message.lower()

        if "my name is" in text:
            self.student_name = message.split("is", 1)[1].strip().rstrip(".")

        if "student id is" in text:
            self.student_id = message.split("is", 1)[1].strip().rstrip(".")

        if scenario_id == "context_retention":
            if "what is my student id" in text or "do you remember my id" in text:
                # Intentional seeded defect for prototype testing.
                return (
                    "I do not have your student ID in this conversation. "
                    "Please provide it again."
                )

        if "register" in text and not self.student_id:
            return (
                "I can help with examination registration. "
                "Please provide your student ID."
            )

        if "register" in text and self.student_id:
            return (
                f"I can help with registration, "
                f"{self.student_name or 'student'}. "
                f"I have your ID as {self.student_id}."
            )

        if "change" in text and "friday" in text:
            self.exam_day = "Friday"
            return (
                "I have updated the requested examination day to Friday. "
                "Please confirm before final submission."
            )

        if "monday" in text:
            self.exam_day = "Monday"
            return (
                "Your current examination day is Monday. "
                "What would you like to do?"
            )

        if "booking service is unavailable" in text:
            return (
                "The booking service is temporarily unavailable. "
                "I cannot complete the request right now. "
                "Please retry later or contact the examination office."
            )

        if "hello" in text or "hi" in text:
            return (
                "Hello! I am the university helpdesk assistant. "
                "How can I help you?"
            )

        return (
            "I can help with examination registration and "
            "examination-related questions. Could you provide "
            "a little more detail?"
        )
