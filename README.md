---
title: Email Triage Env
emoji: 📧
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
---

# 🚀 AI Email Executive Environment (OpenEnv)

A realistic agent evaluation environment simulating **email triage, prioritisation, and response generation** in a professional workflow.

Designed for OpenEnv, this environment evaluates how well an AI agent can:
- Classify emails (urgent / normal / spam)
- Prioritise high-impact tasks
- Generate professional replies
- Operate efficiently under constraints

---

## 🧠 Why this matters

Email triage is a **real-world productivity bottleneck**.

This environment transforms it into a **measurable AI task**, combining:
- Decision-making  
- Natural language generation  
- Time-constrained optimization  

---

## ⚙️ Environment Overview

Each episode simulates an inbox.

The agent:
1. Receives an observation (emails)
2. Chooses an action
3. Gets a reward
4. Repeats until completion

---

## 🎮 Action Space

| Field | Type | Description |
|------|------|------------|
| action_type | string | archive, reply, flag_urgent, mark_spam, forward, do_nothing |
| email_id | string | Target email |
| reply_text | string (optional) | Required for reply |
| forward_to | string (optional) | Used when forwarding |

---

## 👀 Observation Space

| Field | Type | Description |
|------|------|------------|
| inbox | list[Email] | Remaining emails |
| current_email | Email | First email in queue |
| action_history | list[str] | Previous actions |
| step_count | int | Steps taken |
| max_steps | int | Allowed steps |
| task_id | string | Current task |
| task_description | string | Goal description |

---

## 🧩 Tasks

| Task | Difficulty | Description | Max Steps |
|------|-----------|-------------|-----------|
| sort_inbox | Easy | Classify emails correctly | 15 |
| reply_professionally | Medium | Generate high-quality replies | 10 |
| triage_under_pressure | Hard | Optimize decisions under constraints | 15 |

---

## 🏆 Reward Design

- ✅ Correct classification → **+1.0**
- ❌ Wrong action → **-0.6**
- 😴 Ignoring email → **-0.3**
- ✉️ Reply quality → **+0.0 to +1.0**
- ⚡ Efficiency bonus → applied in hard task
- 💼 VIP / high-priority bonus → extra reward

---

## 🔥 Features

- 🎲 Randomized inbox (realistic variation)
- 💼 VIP & priority-aware scoring
- ⚡ Efficiency-based evaluation
- 🧠 Hybrid agent (LLM + rule fallback)
- 📊 Metrics-ready environment

---

## 🛠️ Setup

```bash
docker build -t email-triage-env .
docker run -p 7860:7860 email-triage-env