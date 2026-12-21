"""Small GitHub REST client for connecting JARVIS to a user's repositories."""
from __future__ import annotations

import json
import urllib.error
import urllib.request


class GitHubConnectionError(RuntimeError):
    pass


class GitHubClient:
    API = "https://api.github.com"

    def __init__(self, token: str, timeout: float = 20.0) -> None:
        if not token.strip():
            raise ValueError("GitHub personal access token is required.")
        self.token = token.strip()
        self.timeout = timeout

    def _get(self, path: str):
        if not path.startswith("/") or ".." in path:
            raise ValueError("Invalid GitHub API path.")
        request = urllib.request.Request(
            self.API + path,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": "Bearer " + self.token,
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "SHEHARYAR-JARVIS-59-KING",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:800]
            raise GitHubConnectionError(f"GitHub HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            raise GitHubConnectionError("GitHub connection failed: " + str(exc)) from exc

    def test_connection(self) -> dict:
        data = self._get("/user")
        return {"login": data.get("login", ""), "name": data.get("name", "")}

    def list_repositories(self, per_page: int = 30) -> list[dict]:
        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100.")
        data = self._get(f"/user/repos?per_page={per_page}&sort=updated")
        if not isinstance(data, list):
            raise GitHubConnectionError("GitHub returned an unexpected repository list.")
        return [{"name": item.get("full_name", ""), "url": item.get("html_url", ""),
                 "private": bool(item.get("private", False))}
                for item in data]
