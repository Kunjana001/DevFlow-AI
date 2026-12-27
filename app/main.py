from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.services.github_service import clone_repository
from app.services.code_retrieval import search_code

app = FastAPI(
    title="DevFlow AI",
    description="An AI-powered autonomous software engineering agent",
    version="0.3.0"
)


class InvestigationRequest(BaseModel):
    repo_url: str
    issue_description: str


@app.get("/")
def home():
    return {
        "message": "Welcome to DevFlow AI!",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/investigate")
def investigate(request: InvestigationRequest):

    if not request.issue_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Issue description cannot be empty."
        )

    try:
        repository_data = clone_repository(request.repo_url)

        repo_path = (
            Path("workspace")
            / repository_data["repository_name"]
        )

        relevant_files = search_code(
            repo_path,
            request.issue_description
        )

        return {
            "message": "Repository investigation completed!",
            "issue": request.issue_description,
            "repository_analysis": repository_data,
            "code_search_results": relevant_files,
            "status": "code_search_completed"
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
