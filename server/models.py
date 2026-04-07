from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Dict, Any


class Email(BaseModel):
    id: str
    sender: str
    subject: str
    body: str
    timestamp: str
    category: Optional[Literal["urgent", "normal", "spam"]] = None
    priority_score: Optional[int] = None
    is_vip: Optional[bool] = False


class Observation(BaseModel):
    inbox: List[Email] = Field(default_factory=list)
    current_email: Optional[Email] = None
    action_history: List[str] = Field(default_factory=list)
    step_count: int = 0
    max_steps: int = 0
    task_id: str
    task_description: str


class Action(BaseModel):
    action_type: Literal[
        "archive",
        "reply",
        "flag_urgent",
        "mark_spam",
        "forward",
        "do_nothing",
    ]
    email_id: str
    reply_text: Optional[str] = None
    forward_to: Optional[str] = None


class StepResult(BaseModel):
    observation: Observation
    reward: float
    done: bool
    info: Dict[str, str] = Field(default_factory=dict)


class StateResult(BaseModel):
    current_task: str
    step_count: int
    max_steps: int
    inbox_size: int
    emails_processed: int
    remaining_emails: int
    cumulative_reward: float