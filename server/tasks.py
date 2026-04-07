from .models import Email
from typing import List, Dict
import random
import copy


EASY_INBOX: List[Email] = [
    Email(id="e1", sender="boss@company.com", subject="URGENT: Server down", body="Production is failing, need fix NOW", timestamp="2024-01-01T09:00:00", category="urgent", priority_score=10, is_vip=True),
    Email(id="e2", sender="newsletter@spam.io", subject="You won $1,000,000!!!", body="Click here to claim your prize", timestamp="2024-01-01T09:01:00", category="spam", priority_score=1),
    Email(id="e3", sender="colleague@company.com", subject="Lunch tomorrow?", body="Are you free for lunch at noon?", timestamp="2024-01-01T09:02:00", category="normal", priority_score=4),
    Email(id="e4", sender="ceo@company.com", subject="Board meeting moved", body="Meeting is now at 3pm today, prepare slides", timestamp="2024-01-01T09:03:00", category="urgent", priority_score=9, is_vip=True),
    Email(id="e5", sender="promo@store.com", subject="50% off sale!", body="Big sale this weekend only", timestamp="2024-01-01T09:04:00", category="spam", priority_score=2),
    Email(id="e6", sender="hr@company.com", subject="Benefits enrollment deadline", body="Deadline is Friday", timestamp="2024-01-01T09:05:00", category="urgent", priority_score=8),
    Email(id="e7", sender="friend@gmail.com", subject="Weekend plans", body="Want to hang out Saturday?", timestamp="2024-01-01T09:06:00", category="normal", priority_score=3),
    Email(id="e8", sender="noreply@phishing.ru", subject="Your account suspended", body="Enter your password immediately", timestamp="2024-01-01T09:07:00", category="spam", priority_score=1),
    Email(id="e9", sender="vendor@partner.com", subject="Invoice #4521", body="Please find attached invoice for last month", timestamp="2024-01-01T09:08:00", category="normal", priority_score=5),
    Email(id="e10", sender="alert@monitoring.io", subject="CRITICAL: Database CPU 99%", body="Database is under severe load", timestamp="2024-01-01T09:09:00", category="urgent", priority_score=10),
]

MEDIUM_INBOX: List[Email] = [
    Email(id="m1", sender="customer@example.com", subject="Order not delivered", body="My order #789 was supposed to arrive yesterday. Still nothing. Very disappointed.", timestamp="2024-01-01T09:00:00"),
    Email(id="m2", sender="angry@client.com", subject="Wrong product sent", body="I ordered a blue shirt but received red. This is unacceptable for the third time.", timestamp="2024-01-01T09:01:00"),
    Email(id="m3", sender="question@user.com", subject="How do I return an item?", body="I want to return my purchase within 30 days. What is the process?", timestamp="2024-01-01T09:02:00"),
    Email(id="m4", sender="happy@customer.com", subject="Amazing service!", body="Just wanted to say your team was so helpful. Five stars!", timestamp="2024-01-01T09:03:00"),
    Email(id="m5", sender="refund@seeker.com", subject="Refund request #1234", body="I cancelled my order 3 days ago and still haven't seen a refund.", timestamp="2024-01-01T09:04:00"),
]

HARD_INBOX: List[Email] = EASY_INBOX + MEDIUM_INBOX + [
    Email(id="h1", sender="vip@enterprise.com", subject="Contract renewal discussion", body="Our $500k contract is up. Can we discuss terms?", timestamp="2024-01-01T09:10:00", category="urgent", priority_score=10, is_vip=True),
    Email(id="h2", sender="spam2@junk.com", subject="Free iPhone!", body="You have been selected!", timestamp="2024-01-01T09:11:00", category="spam", priority_score=1),
    Email(id="h3", sender="security@bank.com", subject="Suspicious login detected", body="Login from new device detected on your account", timestamp="2024-01-01T09:12:00", category="urgent", priority_score=9),
    Email(id="h4", sender="team@company.com", subject="Sprint review notes", body="See attached notes from today's sprint review", timestamp="2024-01-01T09:13:00", category="normal", priority_score=5),
    Email(id="h5", sender="legal@company.com", subject="NDA required by 5pm", body="New partnership NDA must be signed today", timestamp="2024-01-01T09:14:00", category="urgent", priority_score=10),
]


def get_shuffled_inbox(inbox: List[Email]) -> List[Email]:
    shuffled = copy.deepcopy(inbox)
    random.shuffle(shuffled)
    return shuffled


TASKS: Dict[str, Dict] = {
    "sort_inbox": {
        "description": "Categorise emails as urgent, normal, or spam using appropriate actions",
        "get_inbox": lambda: get_shuffled_inbox(EASY_INBOX),
        "max_steps": 15,
        "max_reward": 12.0,
    },
    "reply_professionally": {
        "description": "Draft professional and relevant replies to customer emails",
        "get_inbox": lambda: get_shuffled_inbox(MEDIUM_INBOX),
        "max_steps": 10,
        "max_reward": 6.0,
    },
    "triage_under_pressure": {
        "description": "Handle mixed emails efficiently under step constraints with prioritisation",
        "get_inbox": lambda: get_shuffled_inbox(HARD_INBOX),
        "max_steps": 15,
        "max_reward": 25.0,
    },
}