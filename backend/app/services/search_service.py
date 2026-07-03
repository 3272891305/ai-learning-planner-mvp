import httpx
from datetime import datetime, timedelta, timezone
from typing import List
import logging

from app.core.config import settings
from app.services.github_context_service import build_github_headers, log_rate_limit
from app.schemas.search import RepositoryItem

logger = logging.getLogger("mvp")

GITHUB_API_URL = "https://api.github.com/search/repositories"
MAX_PAGES = 3
TIMEOUT_SECONDS = 10


async def search_repositories(keyword: str) -> List[RepositoryItem]:
    """Search GitHub repositories, filter by rules, return exactly 8 results."""
    results: List[RepositoryItem] = []
    page = 1
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=365)

    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        while len(results) < 8 and page <= MAX_PAGES:
            params = {
                "q": keyword,
                "sort": "stars",
                "order": "desc",
                "per_page": 30,
                "page": page,
            }
            headers = build_github_headers()

            try:
                resp = await client.get(GITHUB_API_URL, params=params, headers=headers)
            except httpx.TimeoutException:
                logger.warning("GitHub API timeout", extra={"keyword": keyword, "page": page})
                raise RuntimeError("GitHub 搜索超时，请稍后重试")
            except httpx.RequestError:
                logger.warning("GitHub API unavailable", extra={"keyword": keyword, "page": page})
                raise RuntimeError("GitHub 服务暂时不可用")

            log_rate_limit(resp)

            if resp.status_code == 403:
                logger.warning("GitHub API rate limited", extra={"keyword": keyword, "page": page})
                raise RuntimeError("GitHub 请求频繁，请稍后再试")

            if resp.status_code != 200:
                logger.error("GitHub API error", extra={"status_code": resp.status_code, "keyword": keyword})
                raise RuntimeError("GitHub 搜索失败，请稍后重试")

            data = resp.json()
            items = data.get("items", [])

            if not items:
                break

            for item in items:
                if len(results) >= 8:
                    break

                if not _is_valid(item, cutoff_date):
                    continue

                results.append(_to_repo_item(item))

            page += 1

    return results


def _is_valid(item: dict, cutoff_date: datetime) -> bool:
    """Check if a repository satisfies all filter rules."""
    if item.get("archived", False):
        return False
    if item.get("disabled", False):
        return False
    if item.get("stargazers_count", 0) < 500:
        return False
    if not item.get("description"):
        return False
    if not item.get("language"):
        return False

    updated_str = item.get("updated_at")
    if updated_str:
        try:
            updated_at = datetime.fromisoformat(updated_str.replace("Z", "+00:00"))
            if updated_at < cutoff_date:
                return False
        except (ValueError, TypeError):
            return False
    else:
        return False

    return True


def _to_repo_item(item: dict) -> RepositoryItem:
    """Convert GitHub API item to RepositoryItem schema."""
    return RepositoryItem(
        id=item["id"],
        name=item["full_name"],
        owner=item["owner"]["login"],
        description=item.get("description") or "",
        language=item.get("language"),
        stars=item["stargazers_count"],
        updatedAt=item["updated_at"],
        githubUrl=item["html_url"],
    )
