# Option A: Code Review Mini-Agent Logic

def extract_functions(state):
    # Simulate extracting functions
    code = state.get("code", "")
    state["extracted"] = True
    return state

def detect_issues(state):
    # Check for bad patterns
    code = state.get("code", "")
    issues = []
    if "print(" in code:
        issues.append("Avoid print statements")
    if "import *" in code:
        issues.append("Avoid wildcard imports")
    state["issues"] = issues
    return state

def suggest_improvements(state):
    # Auto-fix the code
    code = state.get("code", "")
    code = code.replace("print(", "# logger.info(")
    code = code.replace("import *", "import os")
    state["code"] = code
    state["fixed_attempts"] = state.get("fixed_attempts", 0) + 1
    return state

def quality_gate(state):
    # Returns True if code is clean, False if it needs fixing
    return len(state["issues"]) == 0