import requests

GITHUB_API_URL = "https://api.github.com"

class GitHubAnalysisError(Exception):
    pass


def analyze_github_profile(username: str) -> dict:
    url = f"{GITHUB_API_URL}/users/{username}/repos"
    response = requests.get(url, params={"per_page": 100})
    if response.status_code != 200:
        raise GitHubAnalysisError(f"GitHub API request failed: {response.status_code}")

    repos = response.json()
    analysis = {
        "repos": [],
        "languages": [],
        "descriptions": [],
        "forked": 0,
        "original": 0,
    }
    for repo in repos:
        analysis["repos"].append({
            "name": repo.get("name"),
            "language": repo.get("language"),
            "description": repo.get("description"),
            "fork": repo.get("fork"),
            "updated_at": repo.get("updated_at"),
        })
        if repo.get("language"):
            analysis["languages"].append(repo.get("language"))
        if repo.get("description"):
            analysis["descriptions"].append(repo.get("description"))
        if repo.get("fork"):
            analysis["forked"] += 1
        else:
            analysis["original"] += 1

    return analysis
