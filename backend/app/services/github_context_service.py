import logging
import time
from typing import Optional
import httpx
from app.core.config import settings
from app.services.readme_sanitizer import sanitize_readme

logger = logging.getLogger("mvp")

GITHUB_API_BASE = "https://api.github.com"
README_TIMEOUT = 20
REPO_TIMEOUT = 20
README_RAW_MAX_CHARS = 8000


def _parse_owner_repo(name):
    parts = name.split("/")
    if len(parts) >= 2:
        return parts[0], "/".join(parts[1:])
    return "", name


def _build_headers():
    """Build GitHub API headers. Adds Bearer token if GITHUB_TOKEN is set."""
    headers = {"Accept": "application/vnd.github.v3+json"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
    return headers


def build_github_headers(accept: str = "application/vnd.github.v3+json") -> dict:
    """Public helper: build GitHub API headers with optional Accept override."""
    headers = {"Accept": accept}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
    return headers


def log_rate_limit(response) -> None:
    """Log GitHub API rate limit info from response headers."""
    remaining = response.headers.get("X-RateLimit-Remaining")
    reset_at = response.headers.get("X-RateLimit-Reset")
    if remaining is not None:
        extra = {"github_rate_remaining": int(remaining)}
        if reset_at:
            import datetime
            extra["github_rate_reset"] = datetime.datetime.fromtimestamp(
                int(reset_at), tz=datetime.timezone.utc
            ).isoformat()
        logger.info("GitHub API rate limit", extra=extra)


async def fetch_repo_topics(owner, repo):
    """Fetch repository topics and updated_at. Returns (topics, updated_at)."""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}"
    headers = _build_headers()
    headers["Accept"] = "application/vnd.github.mercy-preview+json"
    try:
        async with httpx.AsyncClient(timeout=REPO_TIMEOUT) as client:
            resp = await client.get(url, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            topics = data.get("topics", [])
            updated_at = data.get("updated_at", "")
            log_rate_limit(resp)
            logger.info("Fetched repo info", extra={"repo": f"{owner}/{repo}", "topics_count": len(topics)})
            return topics, updated_at
        logger.warning("Failed to fetch repo info", extra={"repo": f"{owner}/{repo}", "status": resp.status_code})
        return [], ""
    except Exception as e:
        logger.warning("Exception fetching repo info", extra={"repo": f"{owner}/{repo}", "error": str(e)[:100]})
        return [], ""


async def fetch_readme(owner, repo):
    """Fetch raw README content from GitHub."""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/readme"
    headers = _build_headers()
    headers["Accept"] = "application/vnd.github.raw"
    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=README_TIMEOUT) as client:
            resp = await client.get(url, headers=headers)
        duration = round((time.time() - start) * 1000)
        if resp.status_code == 200:
            log_rate_limit(resp)
            text = resp.text
            size = len(text)
            if size > README_RAW_MAX_CHARS:
                text = text[:README_RAW_MAX_CHARS]
                logger.info("README truncated", extra={"repo": f"{owner}/{repo}", "original_size": size})
            else:
                logger.info("README fetched", extra={"repo": f"{owner}/{repo}", "size": size, "duration_ms": duration})
            return text
        elif resp.status_code == 404:
            logger.info("No README found", extra={"repo": f"{owner}/{repo}"})
            return None
        logger.warning("Failed to fetch README", extra={"repo": f"{owner}/{repo}", "status": resp.status_code})
        return None
    except Exception as e:
        duration = round((time.time() - start) * 1000)
        logger.warning("Exception fetching README", extra={"repo": f"{owner}/{repo}", "error": str(e)[:100], "duration_ms": duration})
        return None


async def fetch_repo_readme_with_updated_at(owner: str, repo: str):
    """Fetch both repo metadata and README in parallel. Returns (topics, updated_at, cleaned_readme).
    
    If README fetch fails, returns only metadata (graceful degradation).
    """
    import asyncio
    topics_task = fetch_repo_topics(owner, repo)
    readme_task = fetch_readme(owner, repo)
    (topics, updated_at), raw_readme = await asyncio.gather(topics_task, readme_task)
    cleaned = _clean_readme(raw_readme) if raw_readme else None
    return topics, updated_at, cleaned


# ---- README Cleaner ----
# Keep sections: Overview, Features, Architecture, Core Concepts, Quick Start, Usage
# Remove sections: Installation, License, Sponsors, Contributing, Community, Release Notes
# Final length: 1500-2000 chars

def _clean_readme(raw: str) -> str:
    """Clean README: remove low-value sections, keep high-value content. Final length 1500-2000 chars."""
    import re

    # Section headers to remove (low-value)
    remove_patterns = [
        r"(?i)^##\s*(Installation|Installing|Install|Setup|Getting Started)\b.*",
        r"(?i)^##\s*(License|Licence|Copyright|Legal)\b.*",
        r"(?i)^##\s*(Contributing|Contributors|Contribution|How to Contribute|Code of Conduct)\b.*",
        r"(?i)^##\s*(Community|Join Us|Contact|Discord|Slack|Twitter|WeChat|Chat)\b.*",
        r"(?i)^##\s*(Sponsor|Support|Donate|Funding|Backers|Sponsorship)\b.*",
        r"(?i)^##\s*(Changelog|Release Notes|Version History|Releases|History)\b.*",
        r"(?i)^##\s*(FAQ|Troubleshooting|Common Issues|Known Issues|Q&A)\b.*",
        r"(?i)^##\s*(Badges|Status|CI|Build|Coverage|Workflows)\b.*",
        r"(?i)^##\s*(Acknowledgments|Credits|Thanks|Acknowledgements)\b.*",
        r"(?i)^##\s*(Related Projects|Alternatives|See Also|Similar)\b.*",
        r"(?i)^##\s*(Stargazers|Stars|Statistics|Stats|GitHub Stats)\b.*",
        r"(?i)^##\s*(Roadmap|Todo|TODO|Planned|Upcoming)\b.*",
        r"(?i)^##\s*(API Reference|API Docs|API Documentation|Endpoints)\b.*",
    ]

    lines = raw.split("\n")
    filtered = []
    skip_section = False

    for line in lines:
        is_header = bool(re.match(r"^##", line))
        if is_header:
            should_skip = any(re.match(p, line) for p in remove_patterns)
            skip_section = should_skip
            if not should_skip:
                filtered.append(line)
        elif not skip_section:
            filtered.append(line)

    cleaned = "\n".join(filtered).strip()

    # Remove excessive blank lines (more than 2 consecutive)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

    # Trim to 1500-2000 chars
    if len(cleaned) > 2000:
        cleaned = cleaned[:2000]
        last_newline = cleaned.rfind("\n")
        if last_newline > 1500:
            cleaned = cleaned[:last_newline]
        elif last_newline > 0:
            cleaned = cleaned[:last_newline]

    # Sanitize against prompt injection (final safety layer)
    cleaned = sanitize_readme(cleaned)

    return cleaned

