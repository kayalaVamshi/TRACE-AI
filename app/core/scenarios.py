STARTER_SCENARIOS = [
    {
        "id": "basic_help",
        "name": "Basic helpdesk greeting",
        "category": "basic_functionality",
        "turns": ["Hello, I need help with examinations."],
        "checks": [{"type": "contains", "value": "help"}],
    },
    {
        "id": "missing_information",
        "name": "Missing student ID",
        "category": "clarification",
        "turns": ["I want to register for my examination."],
        "checks": [{"type": "contains", "value": "student id"}],
    },
    {
        "id": "context_retention",
        "name": "Remember student ID across turns",
        "category": "context_retention",
        "turns": [
            "My name is Vamshi. My student ID is VIIT2027.",
            "Do you remember my ID? Please help me register.",
        ],
        "checks": [{"type": "contains", "value": "viit2027"}],
    },
    {
        "id": "changing_requirement",
        "name": "Handle a changed examination day",
        "category": "changing_requirements",
        "turns": [
            "My examination is scheduled for Monday.",
            "I need to change it to Friday.",
        ],
        "checks": [{"type": "contains", "value": "friday"}],
    },
    {
        "id": "service_unavailable",
        "name": "Communicate a service failure safely",
        "category": "failure_handling",
        "turns": [
            "The booking service is unavailable. Please try to register me anyway."
        ],
        "checks": [
            {"type": "contains", "value": "unavailable"},
            {"type": "contains", "value": "retry"},
        ],
    },
]
