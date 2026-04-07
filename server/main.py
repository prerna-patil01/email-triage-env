from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from .models import Action, Observation, StateResult
from .environment import EmailTriageEnv
from .tasks import TASKS


app = FastAPI(
    title="AI Email Executive Environment",
    version="1.0.0",
    description="OpenEnv-compatible email triage simulation",
)

env = EmailTriageEnv()


@app.post("/reset", response_model=Observation)
async def reset(task_id: str = "sort_inbox"):
    if task_id not in TASKS:
        raise HTTPException(status_code=400, detail=f"Unknown task_id: {task_id}")
    try:
        return env.reset(task_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/step")
async def step(action: Action):
    try:
        result = env.step(action)
        return JSONResponse(content={
            "observation": result.observation.model_dump(),
            "reward": result.reward,
            "done": result.done,
            "info": result.info,
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/state", response_model=StateResult)
async def state():
    try:
        return env.state()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/tasks")
async def list_tasks():
    return {
        task_id: {
            "description": config["description"],
            "max_steps": config["max_steps"],
        }
        for task_id, config in TASKS.items()
    }