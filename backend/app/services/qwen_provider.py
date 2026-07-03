import json
import logging
import time
from typing import List, Dict, Any, Optional
import httpx

from app.core.config import settings
from app.schemas.learning_path import RepositoryBrief, Stage, LearningPathResponse
from app.services.base_provider import BaseProvider
from app.services.github_context_service import (
    _parse_owner_repo,
    fetch_repo_readme_with_updated_at,
)
from sqlalchemy.orm import Session
from app.services.repository_knowledge_service import (
    get_repository_knowledge,
    save_repository_knowledge,
)
from app.prompts.repository_analysis_prompt import (
    build_analysis_system_prompt,
    build_analysis_user_prompt,
)
from app.prompts.learning_planner_prompt import (
    build_planner_system_prompt,
    build_planner_user_prompt,
)

logger = logging.getLogger("mvp")

DASH_SCOPE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL_NAME = "qwen-max"
TIMEOUT_SECONDS = 120


class QwenProvider(BaseProvider):
    """Learning path provider with RAG cache - Repository Knowledge architecture."""

    async def generate(self, repos: List[RepositoryBrief], user_profile: Optional[Dict[str, Any]] = None, db: Optional[Session] = None) -> LearningPathResponse:
        if not settings.QWEN_API_KEY:
            raise RuntimeError("QWEN_API_KEY 未配置")

        repo_items = []
        for r in repos:
            repo_items.append({
                "name": r.name,
                "description": r.description or "",
                "language": r.language or "",
                "stars": r.stars or 0,
                "updatedAt": r.updatedAt or "",
                "githubUrl": r.githubUrl or "",
            })

        for attempt in range(2):
            try:
                return await self._generate_with_cache(repo_items, user_profile, db=db)
            except Exception as e:
                logger.warning(
                    "学习路线生成失败，正在重试",
                    extra={"attempt": attempt + 1, "error": str(e)[:200]},
                )
                if attempt == 0:
                    continue
                raise RuntimeError("学习路线生成失败，请稍后重试")

        raise RuntimeError("学习路线生成失败，请稍后重试")

    async def _generate_with_cache(self, repo_items: list, user_profile: Optional[Dict[str, Any]] = None, db: Optional[Session] = None) -> LearningPathResponse:
        """
        RAG 缓存流程：
        1. 对每个仓库检查 RAG 缓存（含 github_updated_at 过期判断）
        2. 缓存未命中或过期 -> 获取 README + 单仓库分析 -> 存入缓存
        3. 所有仓库知识汇总 -> 传入 Planner
        4. Planner 仅使用知识 JSON + 用户画像，不包含 README
        """
        # Phase 1: Check RAG cache for each repo
        cached_knowledge = []
        repos_to_fetch = []

        for item in repo_items:
            name = item.get("name", "")
            gh_updated = item.get("updatedAt", "")
            cached = get_repository_knowledge(db, name, github_updated_at=gh_updated)
            if cached:
                cached_knowledge.append(cached)
                logger.info("使用缓存知识", extra={"repo": name})
            else:
                repos_to_fetch.append(item)

        # Phase 2: Fetch READMEs for uncached/stale repos (parallel download)
        if repos_to_fetch:
            logger.info("需要获取仓库信息", extra={"count": len(repos_to_fetch)})
            enriched_repos = await self._fetch_and_enrich(repos_to_fetch)

            # Phase 3: Analyze each repo one at a time
            for enriched in enriched_repos:
                try:
                    analysis = await self._analyze_single_repository(enriched)
                    if analysis:
                        name = analysis.get("name", "")
                        # Get github_updated_at from enriched data
                        gh_updated = enriched.get("github_updated_at", "") or enriched.get("updatedAt", "")

                        # Save to RAG cache
                        save_repository_knowledge(db, name, {
                            "domain": analysis.get("technical_domain", ""),
                            "difficulty": analysis.get("difficulty", ""),
                            "skills": analysis.get("core_technologies", []),
                            "core_concepts": analysis.get("prerequisite_knowledge", []),
                            "prerequisites": analysis.get("prerequisite_knowledge", []),
                            "learning_value": analysis.get("practical_value", ""),
                            "recommended_order": [],
                        }, github_updated_at=gh_updated)

                        # Add to cached_knowledge list for planner
                        cached_knowledge.append({
                            "repository_full_name": name,
                            "domain": analysis.get("technical_domain", ""),
                            "difficulty": analysis.get("difficulty", ""),
                            "skills": analysis.get("core_technologies", []),
                            "core_concepts": analysis.get("prerequisite_knowledge", []),
                            "prerequisites": analysis.get("prerequisite_knowledge", []),
                            "learning_value": analysis.get("practical_value", ""),
                        })
                except Exception as e:
                    logger.error(
                        "仓库分析失败，跳过该仓库",
                        extra={"repo": enriched.get("name", ""), "error": str(e)[:200]},
                    )
                    # Graceful degradation: add minimal metadata
                    cached_knowledge.append({
                        "repository_full_name": enriched.get("name", ""),
                        "domain": enriched.get("language", ""),
                        "difficulty": "intermediate",
                        "skills": [],
                        "core_concepts": [],
                        "prerequisites": [],
                        "learning_value": "medium",
                    })

        # Phase 4: Plan learning path using only knowledge + user profile
        if not cached_knowledge:
            raise RuntimeError("没有可用的仓库知识，无法生成学习路线")

        analyses_input = json.dumps({"analyses": cached_knowledge}, ensure_ascii=False, indent=2)
        result = await self._plan_learning_path(analyses_input, user_profile)
        return result

    async def _fetch_and_enrich(self, repo_items: list) -> list:
        """
        并行获取多个仓库的 README 和元数据。
        每个仓库独立获取，互不影响。
        """
        import asyncio

        async def enrich_single(item: dict) -> dict:
            enriched = dict(item)
            enriched["topics"] = []
            enriched["readme"] = None
            enriched["github_updated_at"] = ""
            name = item.get("name", "")
            owner, repo_name = _parse_owner_repo(name)
            if not owner or not repo_name:
                logger.warning("仓库名称格式无效", extra={"name": name})
                return enriched

            try:
                topics, updated_at, cleaned = await fetch_repo_readme_with_updated_at(owner, repo_name)
                enriched["topics"] = topics
                enriched["github_updated_at"] = updated_at
                enriched["readme"] = cleaned
            except Exception as e:
                logger.warning(
                    "获取仓库信息失败，使用元数据降级",
                    extra={"repo": name, "error": str(e)[:100]},
                )
            return enriched

        tasks = [enrich_single(item) for item in repo_items]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        enriched_list = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(
                    "获取仓库信息异常",
                    extra={"repo": repo_items[i].get("name", ""), "error": str(result)[:100]},
                )
                enriched_list.append(dict(repo_items[i]))
            else:
                enriched_list.append(result)

        return enriched_list

    async def _analyze_single_repository(self, repo_item: dict) -> Optional[dict]:
        """
        分析单个仓库，返回结构化知识 JSON。
        输入：仓库基础信息 + 清洗后的 README。
        输出：Repository Knowledge JSON。
        """
        system_msg = build_analysis_system_prompt()
        user_msg = build_analysis_user_prompt(repo_item)
        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ]

        try:
            content = await self._call_dashscope_raw(messages)
            content = content.strip()
            if content.startswith("```"):
                lines = content.split("\n")
                content = "\n".join(lines[1:-1]) if len(lines) > 2 else content
            content = content.strip()
            data = json.loads(content)
            if "name" not in data:
                raise ValueError("Analysis missing name field")
            return data
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(
                "仓库分析响应解析失败",
                extra={"repo": repo_item.get("name", ""), "error": str(e)[:200]},
            )
            return None
        except Exception as e:
            logger.error(
                "仓库分析失败",
                extra={"repo": repo_item.get("name", ""), "error": str(e)[:200]},
            )
            return None

    async def _plan_learning_path(
        self, analyses_json: str, user_profile: Optional[Dict[str, Any]] = None
    ) -> LearningPathResponse:
        """
        学习路线规划。
        输入：Repository Knowledge JSON + User Profile。
        禁止包含 README 原文。禁止再次调用仓库分析。
        """
        system_msg = build_planner_system_prompt()
        user_msg = build_planner_user_prompt(analyses_json, user_profile)
        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ]
        content = await self._call_dashscope_raw(messages)
        return self._parse_response(content)

    async def _call_dashscope_raw(self, messages: list) -> str:
        headers = {
            "Authorization": f"Bearer {settings.QWEN_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": settings.QWEN_MODEL or MODEL_NAME,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 8192,
        }
        start_time = time.time()
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            response = await client.post(DASH_SCOPE_URL, headers=headers, json=payload)
        duration = round((time.time() - start_time) * 1000)
        if response.status_code != 200:
            logger.error(
                "DashScope API 错误",
                extra={
                    "status_code": response.status_code,
                    "duration_ms": duration,
                    "model": settings.QWEN_MODEL or MODEL_NAME,
                },
            )
            raise RuntimeError(f"API 返回错误: {response.status_code}")
        result = response.json()
        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as e:
            logger.error("DashScope 响应结构异常", extra={"error": str(e)})
            raise RuntimeError("AI 服务响应格式异常")
        logger.info(
            "Qwen API 调用完成",
            extra={
                "model": settings.QWEN_MODEL or MODEL_NAME,
                "duration_ms": duration,
                "response_status": "success",
            },
        )
        return content

    def _parse_response(self, content: str) -> LearningPathResponse:
        content = content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1]) if len(lines) > 2 else content
        content = content.strip()
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            logger.error("学习路线 JSON 解析失败", extra={"error": str(e)[:200]})
            raise RuntimeError("学习路线生成失败，请稍后重试")
        title = data.get("title", "")
        if not title:
            logger.error("学习路线缺少标题")
            raise RuntimeError("学习路线生成失败，请稍后重试")
        stages_data = data.get("stages", [])
        if not stages_data or len(stages_data) < 2:
            logger.error("学习路线阶段数不足", extra={"count": len(stages_data)})
            raise RuntimeError("学习路线生成失败，请稍后重试")
        stages = []
        for s in stages_data:
            name = s.get("name", "")
            goal = s.get("goal", "")
            repos = s.get("repositories", [])
            if not name or not repos:
                logger.warning("阶段缺少必要字段", extra={"stage": name})
                continue
            stages.append(Stage(name=name, description=goal, repositories=repos))
        if len(stages) < 2:
            logger.error("解析后有效阶段不足")
            raise RuntimeError("学习路线生成失败，请稍后重试")
        return LearningPathResponse(title=title, stages=stages)
