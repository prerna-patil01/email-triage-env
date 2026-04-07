from typing import Optional, List
from .models import Observation, Action, StepResult, StateResult, Email
from .tasks import TASKS


class EmailTriageEnv:
    def __init__(self):
        self.task_id: str = "sort_inbox"
        self.inbox: List[Email] = []
        self.processed: List[str] = []
        self.action_history: List[str] = []
        self.step_count: int = 0
        self.max_steps: int = 0
        self.cumulative_reward: float = 0.0
        self.done: bool = False
        self._task_config = {}

    def reset(self, task_id: str = "sort_inbox") -> Observation:
        self.task_id = task_id
        self._task_config = TASKS[task_id]
        self.inbox = self._task_config["get_inbox"]()
        self.processed = []
        self.action_history = []
        self.step_count = 0
        self.cumulative_reward = 0.0
        self.done = False
        self.max_steps = self._task_config["max_steps"]
        return self._make_observation()

    def step(self, action: Action) -> StepResult:
        if self.done:
            return StepResult(
                observation=self._make_observation(),
                reward=0.0,
                done=True,
                info={"error": "Episode already finished"},
            )

        email = self._find_email(action.email_id)

        if not email:
            return StepResult(
                observation=self._make_observation(),
                reward=-0.2,
                done=False,
                info={"error": f"Email {action.email_id} not found"},
            )

        reward, reason = self._grade(action, email)

        self.cumulative_reward += reward
        self.step_count += 1
        self.processed.append(action.email_id)
        self.action_history.append(
            f"{self.step_count}. {action.action_type} -> {email.id} | {reason}"
        )

        self.inbox = [e for e in self.inbox if e.id != action.email_id]
        self.done = len(self.inbox) == 0 or self.step_count >= self.max_steps

        return StepResult(
            observation=self._make_observation(),
            reward=round(reward, 3),
            done=self.done,
            info={
                "reason": reason,
                "step": str(self.step_count),
                "remaining": str(len(self.inbox)),
            },
        )

    def state(self) -> StateResult:
        return StateResult(
            current_task=self.task_id,
            step_count=self.step_count,
            max_steps=self.max_steps,
            inbox_size=len(self.inbox),
            emails_processed=len(self.processed),
            remaining_emails=len(self.inbox),
            cumulative_reward=round(self.cumulative_reward, 3),
        )

    def _make_observation(self) -> Observation:
        return Observation(
            inbox=self.inbox,
            current_email=self.inbox[0] if self.inbox else None,
            action_history=self.action_history,
            step_count=self.step_count,
            max_steps=self.max_steps,
            task_id=self.task_id,
            task_description=self._task_config.get("description", ""),
        )

    def _find_email(self, email_id: str) -> Optional[Email]:
        return next((e for e in self.inbox if e.id == email_id), None)

    def _grade(self, action: Action, email: Email) -> tuple[float, str]:
        if self.task_id == "sort_inbox":
            if email.category == "urgent" and action.action_type == "flag_urgent":
                return 1.0, "Correct urgent classification"
            if email.category == "spam" and action.action_type == "mark_spam":
                return 1.0, "Correct spam classification"
            if email.category == "normal" and action.action_type == "archive":
                return 1.0, "Correct normal classification"
            if action.action_type == "do_nothing":
                return -0.2, "Ignored email"
            return -0.5, "Wrong classification"

        elif self.task_id == "reply_professionally":
            if action.action_type != "reply":
                return -0.3, "Should have replied"
            reply = (action.reply_text or "").lower()
            score = 0.0
            if len(reply) > 30:
                score += 0.3
            if any(w in reply for w in ["thank", "sorry", "assist", "help", "apolog", "resolve", "please"]):
                score += 0.4
            if any(w in reply for w in email.subject.lower().split()):
                score += 0.3
            return round(min(score, 1.0), 3), "Reply evaluated"

        elif self.task_id == "triage_under_pressure":
            if email.category == "urgent" and action.action_type == "flag_urgent":
                base = 1.0
            elif email.category == "spam" and action.action_type == "mark_spam":
                base = 1.0
            elif email.category == "normal" and action.action_type == "archive":
                base = 1.0
            else:
                base = -0.5
            efficiency = 1.0 - (self.step_count / self.max_steps) * 0.3
            return round(base * efficiency, 3), "Triage scoring applied"

        return 0.0, "Unknown task"