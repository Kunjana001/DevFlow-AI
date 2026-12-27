import re
import shutil
from pathlib import Path

from git import Repo, GitCommandError


WORKSPACE = Path("workspace")
WORKSPACE.mkdir(exist_ok=True)


def validate_github_url(repo_url: str) -> str:
    repo_url = repo_url.strip()

    # Accept raw URLs and Markdown-formatted links.
    markdown_match = re.fullmatch(
        r"\[https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)\]\(https?://github\.com/\1/\2\)",
        repo_url
    )

    if markdown_match:
        repo_url = f"https://github.com/{markdown_match.group(1)}/{markdown_match.group(2)}"

    pattern = r"^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/?$"

    if not re.fullmatch(pattern, repo_url):
        raise ValueError("Please provide a valid public GitHub repository URL.")

    return repo_url.rstrip("/")


def clone_repository(repo_url: str) -> dict:
    repo_url = validate_github_url(repo_url)

    repo_name = repo_url.split("/")[-1].removesuffix(".git")
    destination = WORKSPACE / repo_name

    if destination.exists():
        shutil.rmtree(destination)

    try:
        Repo.clone_from(
            repo_url,
            destination,
            depth=1
        )
    except GitCommandError as error:
        raise ValueError(
            "Unable to clone repository. Check that it exists and is publicly accessible."
        ) from error

    files = [
        str(path.relative_to(destination))
        for path in destination.rglob("*")
        if path.is_file()
        and ".git" not in path.parts
        and len(path.parts) <= 5
    ]

    python_files = [
        file for file in files
        if file.endswith(".py")
    ]

    return {
        "repository": repo_url,
        "repository_name": repo_name,
        "total_files": len(files),
        "python_files": python_files[:50],
        "file_list": files[:100],
        "status": "cloned"
    }
