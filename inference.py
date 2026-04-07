import asyncio
import json
import os
import httpx
from openai import OpenAI

API_BASE_URL        = os.environ.get("API_BASE_URL",   "http://localhost:7860")
MODEL_NAME          = os.environ.get("MODEL_NAME",     "gpt-4o-mini")
HF_TOKEN            = os.environ.get("HF_TOKEN",       "")
OPENAI_API_KEY      = os.environ.get("OPENAI_API_KEY", "")

MAX_STEPS               = 15
MAX_TOTAL_REWARD        = 10.0
SUCCESS_SCORE_THRESHOLD = 0.6

client = OpenAI(api_key=OPENAI_API_KEY)


def log_start(task_id: str):
    print(f"[START] task={task_id} model={MODEL_NAME} max_steps={MAX_STEPS}", flush=True)


def log_step(step: int, action: dict, reward: float, done: bool, error=None):
    err = f" error={error}" if error else ""
    print(
        f"[STEP] step={step} action={action.get('action_type')} "
        f"email={action.get('email_id')} reward={reward:.3f} done={done}{err}",
        flush=True,
    )


def log_end(success: bool, steps: int, score: float, rewards: list):
    print(
        f"[END] success={success} steps={steps} "
        f"score={score:.4f} total_reward={sum(rewards):.3f}",
        flush=True,
    )


def smart_action(obs: dict, task_id: str) -> dict:
    inbox = obs.get("inbox", [])
    if not inbox:
        return {"action_type": "do_nothing", "email_id": ""}

    email = inbox[0]
    eid   = email["id"]
    subj  = email.get("subject", "").lower()
    body  = email.get("body", "").lower()

    if task_id == "reply_professionally":
        topic = email.get("subject", "your issue")
        return {
            "action_type": "reply",
            "email_id": eid,
            "reply_text": (
                f"Thank you for reaching out regarding '{topic}'. "
                "I understand your concern and I'm sorry for any inconvenience. "
                "I will help resolve this as quickly as possible. "
                "Please let me know if you need anything else."
            ),
        }

    spam_signals   = ["won", "free", "prize", "suspended", "selected", "click here", "million"]
    urgent_signals = ["urgent", "critical", "asap", "immediately", "deadline", "nda", "contract"]

    if any(s in subj or s in body for s in spam_signals):
        return {"action_type": "mark_spam", "email_id": eid}

    if any(s in subj or s in body for s in urgent_signals):
        return {"action_type": "flag_urgent", "email_id": eid}

    return {"action_type": "archive", "email_id": eid}


async def run_task(task_id: str):
    rewards     = []
    steps_taken = 0
    success     = False
    score       = 0.0

    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=30.0) as http:
        log_start(task_id)

        try:
            resp = await http.post("/reset", params={"task_id": task_id})
            resp.raise_for_status()
            obs = resp.json()

            for step in range(1, MAX_STEPS + 1):
                if not obs.get("inbox"):
                    break

                action = smart_action(obs, task_id)
                error  = None

                try:
                    resp = await http.post("/step", json=action)
                    resp.raise_for_status()
                    result = resp.json()
                except Exception as e:
                    error = e
                    log_step(step, action, 0.0, False, e)
                    break

                reward      = result.get("reward", 0.0)
                done        = result.get("done", False)
                obs         = result.get("observation", obs)
                steps_taken = step

                rewards.append(reward)
                log_step(step, action, reward, done, error)

                if done:
                    break

            score   = sum(r for r in rewards if r > 0) / MAX_TOTAL_REWARD
            score   = min(max(score, 0.0), 1.0)
            success = score >= SUCCESS_SCORE_THRESHOLD

        except Exception as e:
            print(f"[ERROR] Task {task_id} failed: {e}", flush=True)

        finally:
            log_end(success, steps_taken, score, rewards)


async def main():
    for task_id in ["sort_inbox", "reply_professionally", "triage_under_pressure"]:
        print(f"\n{'='*50}", flush=True)
        await run_task(task_id)


if __name__ == "__main__":
    asyncio.run(main())