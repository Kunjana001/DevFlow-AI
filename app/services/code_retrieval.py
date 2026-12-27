import re
from pathlib import Path


STOPWORDS = {
    "the", "and", "for", "when", "with", "from",
    "this", "that", "into", "does", "have", "has",
    "application", "handling"
}


def search_code(repo_path: Path, issue_description: str) -> list:
    words = re.findall(r"[a-zA-Z_]{3,}", issue_description.lower())

    keywords = {
        word for word in words
        if word not in STOPWORDS
    }

    results = []

    ignored = {".git", "venv", "__pycache__", "node_modules"}

    for file_path in repo_path.rglob("*.py"):
        if any(part in ignored for part in file_path.parts):
            continue

        try:
            content = file_path.read_text(
                encoding="utf-8",
                errors="replace"
            )
        except OSError:
            continue

        lines = content.splitlines()
        matching_lines = []
        score = 0

        for line_number, line in enumerate(lines, start=1):
            lower_line = line.lower()

            matches = [
                keyword for keyword in keywords
                if keyword in lower_line
            ]

            if matches:
                score += len(matches)

                if len(matching_lines) < 3:
                    matching_lines.append({
                        "line_number": line_number,
                        "code": line.strip()[:250]
                    })

        if score > 0:
            results.append({
                "file": str(file_path.relative_to(repo_path)),
                "relevance_score": score,
                "matching_lines": matching_lines
            })

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return results[:8]
