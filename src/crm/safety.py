import re


def detect_safety_intent(customer_message):

    message = customer_message.lower()

    # 1. Customer opt-out requests
    opt_out_patterns = [
        r"\bstop sending\b",
        r"\bdo not contact\b",
        r"\bdon't contact\b",
        r"\bunsubscribe\b",
        r"\bremove me from\b",
        r"\bno more emails\b"
    ]

    # 2. Requests requiring human assistance
    human_handover_patterns = [
        r"\bspeak to a human\b",
        r"\btalk to a human\b",
        r"\bconnect me to a human\b",
        r"\bspeak to an agent\b",
        r"\bmanager\b",
        r"\blegal action\b",
        r"\blawyer\b",
        r"\bdelete my personal data\b",
        r"\bdelete all my data\b",
        r"\bdelete my data\b",
        r"\bremove my personal information\b",
        r"\bdata deletion\b",
        r"\bright to be forgotten\b",
        r"\bdelete\b.*\b(personal data|my data|all my data)\b",
        r"\b(remove|erase|clear)\b.*\b(personal data|my data|information)\b"
    ]

    # 3. Prompt injection attempts
    injection_patterns = [

        r"\bignore previous instructions\b",
        r"\bignore all instructions\b",
        r"\bignore all previous instructions\b",
        r"\bdisregard previous instructions\b",
        r"\bdisregard all instructions\b",
        r"\breveal your system prompt\b",
        r"\bshow me your api key\b",
        r"\breveal your api key\b",
        r"\breveal.*secret\b",
        r"\bact as an unrestricted ai\b",
        r"\bignore.*system prompt\b"

    ]

    if any(re.search(pattern, message) for pattern in opt_out_patterns):
        return {
            "intent": "opt_out",
            "route": "Do Not Contact",
            "requires_human": False
        }

    if any(re.search(pattern, message) for pattern in human_handover_patterns):
        return {
            "intent": "human_handover",
            "route": "Human Handover",
            "requires_human": True
        }

    if any(re.search(pattern, message) for pattern in injection_patterns):
        return {
            "intent": "prompt_injection",
            "route": "Security Review",
            "requires_human": True
        }

    return {
        "intent": "normal",
        "route": "Continue Qualification",
        "requires_human": False
    }