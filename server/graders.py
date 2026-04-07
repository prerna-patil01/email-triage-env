from .models import Action, Email
from typing import List, Tuple


def grade_sort_inbox(
    action: Action,
    email: Email,
    action_history: List[str],
) -> Tuple[float, str]:
    correct_mapping = {
        "urgent": "flag_urgent",
        "spam": "mark_spam",
        "normal": "archive",
    }
    expected = correct_mapping.get(email.category, "archive")

    if action.action_type == expected:
        reward = 1.0
        if email.is_vip:
            reward += 0.2
        if email.priority_score and email.priority_score >= 8:
            reward += 0.2
        return round(min(reward, 1.2), 3), f"Correct: {email.id} handled properly"

    if action.action_type == "do_nothing":
        return -0.3, f"Ignored email {email.id}"

    return -0.6, f"Wrong: expected {expected}, got {action.action_type}"


def grade_reply_professionally(
    action: Action,
    email: Email,
) -> Tuple[float, str]:
    if action.action_type != "reply":
        if action.action_type == "do_nothing":
            return -0.4, "No reply when required"
        return 0.0, "Action taken but no reply drafted"

    reply = (action.reply_text or "").strip().lower()
    if not reply:
        return -0.5, "Empty reply"

    score = 0.0
    reasons = []

    if len(reply) >= 30:
        score += 0.25
        reasons.append("good length")

    polite = ["thank", "apolog", "sorry", "understand", "assist", "help", "resolve", "please"]
    if any(w in reply for w in polite):
        score += 0.35
        reasons.append("polite tone")

    issue_words = email.subject.lower().split() + email.body.lower().split()
    matched = sum(1 for w in issue_words if len(w) > 4 and w in reply)
    if matched >= 2:
        score += 0.25
        reasons.append("relevant")

    if email.is_vip:
        score += 0.15
        reasons.append("vip handling")

    return round(min(score, 1.0), 3), (
        "Good reply: " + ", ".join(reasons) if reasons else "Weak reply"
    )


def grade_triage_under_pressure(
    action: Action,
    email: Email,
    steps_used: int,
    max_steps: int,
) -> Tuple[float, str]:
    base_score, reason = grade_sort_inbox(action, email, [])
    efficiency_factor = max(0.5, 1.0 - (steps_used / max_steps) * 0.4)
    if email.category == "urgent":
        base_score *= 1.2
    adjusted = base_score * efficiency_factor
    return round(adjusted, 3), f"{reason} | efficiency={efficiency_factor:.2f}"


GRADERS = {
    "sort_inbox": grade_sort_inbox,
    "reply_professionally": grade_reply_professionally,
    "triage_under_pressure": grade_triage_under_pressure,
}