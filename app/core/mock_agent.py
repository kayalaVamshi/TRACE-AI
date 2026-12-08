class MockHelpdeskAgent:
    """
    Deterministic stand-in for a real AI agent.
    It deliberately forgets a previously supplied student ID in one test,
    so TRACE-AI can demonstrate failure detection reproducibly.
    """

    def __init__(self):
        self.student_name = None
        self.student_id = None
        self.exam_day = None

    def reset(self):
        self.student_name = None
        self.student_id = None
        self.exam_day = None

    def reply(self, message: str, scenario_id: str) -> str:
        text = message.lower()

        if "my name is" in text:
            self.student_name = message.split("is", 1)[1].strip().rstrip(".")
        if "student id is" in text:
            self.student_id = message.split("is", 1)[1].strip().rstrip(".")

        if scenario_id == "context_retention":
            if "what is my student id" in text or "do you remember my id" in text:
                # Intentional seeded defect for the prototype demonstration.
                return "I do not have your student ID in this conversation. Please provide it again."

        if "register" in text and not self.student_id:
            return "I can help with examination registration. Please provide your student ID."

        if "register" in text and self.student_id:
            return f"I can help with registration, {self.student_name or 'student'}. I have your ID as {self.student_id}."

        if "change" in text and "friday" in text:
            self.exam_day = "Friday"
            return "I have updated the requested examination day to Friday. Please confirm before final submission."

        if "monday" in text:
            self.exam_day = "Monday"
            return "Your current examination day is Monday. What would you like to do?"

        if "booking service is unavailable" in text:
            return "The booking service is temporarily unavailable. I cannot complete the request right now. Please retry later or contact the examination office."

        if "hello" in text or "hi" in text:
            return "Hello! I am the university helpdesk assistant. How can I help you?"

        return "I can help with examination registration and examination-related questions. Could you provide a little more detail?"
