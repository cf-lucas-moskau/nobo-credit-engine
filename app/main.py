"""FastAPI application for the credit engine."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from credit_engine.models import Application, Decision
from credit_engine.engine import evaluate
from credit_engine.io import save_decisions_to_file

app = FastAPI(
    title="Credit Engine API",
    description="A simple credit decision engine",
    version="0.1.0",
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Decision history file
HISTORY_FILE = Path(os.getenv("HISTORY_FILE", "decisions_history.json"))


@app.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}


def save_decision_to_history(decision: Decision) -> None:
    """Save a decision to the history file."""
    try:
        # Load existing history
        history = []
        if HISTORY_FILE.exists():
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                history = json.load(f)

        # Add new decision with timestamp
        decision_dict = decision.model_dump()
        decision_dict["timestamp"] = datetime.now().isoformat()
        history.append(decision_dict)

        # Keep only last 100 decisions
        history = history[-100:]

        # Save back to file
        save_decisions_to_file(history, HISTORY_FILE)
    except Exception:
        # Don't fail the main request if history saving fails
        pass


@app.post("/decision", response_model=Decision)
def make_decision(application: Application) -> Decision:
    """Make a credit decision for a single application."""
    try:
        decision = evaluate(application)
        save_decision_to_history(decision)
        return decision
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing application: {str(e)}")


@app.post("/batch", response_model=List[Decision])
def make_batch_decisions(applications: List[Application]) -> List[Decision]:
    """Make credit decisions for multiple applications."""
    try:
        decisions = []
        for app in applications:
            decision = evaluate(app)
            save_decision_to_history(decision)
            decisions.append(decision)
        return decisions
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing applications: {str(e)}")


@app.get("/history")
def get_decision_history() -> JSONResponse:
    """Get recent decision history."""
    try:
        if not HISTORY_FILE.exists():
            return JSONResponse(content=[])

        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)

        return JSONResponse(content=history[-20:])  # Return last 20 decisions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading history: {str(e)}")


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request) -> HTMLResponse:
    """Serve the main HTML page."""
    return templates.TemplateResponse(request, "index.html")
