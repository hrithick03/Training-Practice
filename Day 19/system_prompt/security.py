import re
import logging
from datetime import datetime

# -----------------------------
# AUDIT LOGGING
# -----------------------------

logging.basicConfig(
    filename="audit.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def audit_log(event, details):
    logging.info(f"{event}: {details}")


# -----------------------------
# SENSITIVE DATA DETECTION
# -----------------------------

SENSITIVE_PATTERNS = [
    r"password\s*[:=]\s*\S+",
    r"api[_-]?key\s*[:=]\s*\S+",
    r"secret\s*[:=]\s*\S+",
    r"customer_ssn\s*[:=]\s*\S+"
]


def check_sensitive_data(text):
    for pattern in SENSITIVE_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return False

    return True


# -----------------------------
# TOOL ALLOWLIST
# -----------------------------

ALLOWED_TOOLS = {
    "track_order",
    "get_support_hours"
}


def validate_tool(tool_name):
    if tool_name not in ALLOWED_TOOLS:
        audit_log("BLOCKED_TOOL", tool_name)
        return False

    return True


# -----------------------------
# AUTHORIZATION
# -----------------------------

USER_PERMISSIONS = {
    "customer": ["track_order"],
    "support_agent": ["track_order", "get_support_hours"],
    "admin": ["track_order", "get_support_hours"]
}


def authorize(user_role, tool_name):

    allowed = USER_PERMISSIONS.get(user_role, [])

    if tool_name in allowed:
        audit_log("AUTHORIZED", f"{user_role} -> {tool_name}")
        return True

    audit_log("UNAUTHORIZED", f"{user_role} -> {tool_name}")
    return False


# -----------------------------
# INPUT VALIDATION
# -----------------------------

def validate_input(user_input):

    if not isinstance(user_input, str):
        return False

    if not user_input.strip():
        return False

    if len(user_input) > 2000:
        return False

    return True


# -----------------------------
# OUTPUT VALIDATION
# -----------------------------

def validate_output(response):

    if not check_sensitive_data(response):
        audit_log("SENSITIVE_OUTPUT_BLOCKED", "Sensitive pattern detected")
        return False

    return True


# -----------------------------
# WORKFLOW APPROVAL
# -----------------------------

def approve_workflow(user_role, approved_by_user):

    if user_role == "admin" and approved_by_user is True:
        audit_log("WORKFLOW_APPROVED", user_role)
        return True

    audit_log("WORKFLOW_BLOCKED", user_role)
    return False