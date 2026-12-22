import requests

GITHUB_API_URL = "https://api.github.com"


class GitHubAnalysisError(Exception):
    pass


def analyze_github_profile(username: str) -> dict:
    clean_username = username.strip()
    if not clean_username:
        raise GitHubAnalysisError("GitHub username cannot be empty.")

    url = f"{GITHUB_API_URL}/users/{clean_username}/repos"
    response = requests.get(url, params={"per_page": 100}, timeout=10)

    if response.status_code == 404:
        raise GitHubAnalysisError(f"GitHub user '{clean_username}' not found.")
    if response.status_code == 403:
        raise GitHubAnalysisError("GitHub API rate limit exceeded. Please try again later.")
    if response.status_code != 200:
        raise GitHubAnalysisError(f"GitHub API request failed ({response.status_code}).")

    repos = response.json()
    analysis = {
        "repos": [],
        "languages": [],
        "descriptions": [],
        "forked": 0,
        "original": 0,
        "total_repos": len(repos),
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
