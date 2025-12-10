from typing import Dict, Any, List
from app.engine.registry import register_tool


@register_tool("extract_functions")
def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Very simple fake 'function extraction'.
    In reality you'd parse Python, but for demo we'll just pretend.
    """
    code: str = state.get("code", "")
    # Fake: count "def " as functions
    functions: List[str] = []
    for i, line in enumerate(code.splitlines(), start=1):
        line_stripped = line.strip()
        if line_stripped.startswith("def "):
            fn_name = line_stripped.split("(")[0].replace("def", "").strip()
            functions.append(fn_name or f"func_at_line_{i}")
    return {"functions": functions}


@register_tool("check_complexity")
def check_complexity(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Basic complexity heuristic:
      - more functions -> higher complexity
      - longer code -> higher complexity
    """
    code: str = state.get("code", "")
    functions = state.get("functions", [])

    lines = [l for l in code.splitlines() if l.strip()]
    line_count = len(lines)
    func_count = len(functions)

    complexity_score = line_count + func_count * 5  # simple heuristic

    return {
        "line_count": line_count,
        "function_count": func_count,
        "complexity_score": complexity_score,
    }


@register_tool("detect_issues")
def detect_issues(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Dummy rule-based issue detection:
      - long lines
      - TODO comments
      - very long file
    """
    code: str = state.get("code", "")
    lines = code.splitlines()

    long_lines = [i for i, l in enumerate(lines, start=1) if len(l) > 80]
    todos = [i for i, l in enumerate(lines, start=1) if "TODO" in l]

    issues = len(long_lines) + len(todos)
    issue_details = {
        "long_lines": long_lines,
        "todos": todos,
    }

    if state.get("line_count", 0) > 200:
        issues += 1
        issue_details["too_long_file"] = True

    return {"issues": issues, "issue_details": issue_details}


@register_tool("suggest_improvements")
def suggest_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Suggest improvements and compute a quality_score.
    Also decide route: 'good' or 'bad', used for branching/looping.
    """
    complexity = state.get("complexity_score", 0)
    issues = state.get("issues", 0)
    threshold = state.get("threshold", 80)

    # Basic quality score: start at 100 and penalize
    penalty = issues * 10 + int(complexity / 5)
    quality_score = max(0, 100 - penalty)

    suggestions: List[str] = []
    if complexity > 50:
        suggestions.append("Reduce overall code complexity (split into smaller functions).")
    if issues > 0:
        suggestions.append("Fix detected issues (long lines, TODOs, etc.).")
    if not suggestions:
        suggestions.append("Code looks clean. No major issues found.")

    route = "good" if quality_score >= threshold else "bad"

    return {
        "quality_score": quality_score,
        "suggestions": suggestions,
        "route": route,
    }
