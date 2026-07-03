import json
import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session
from app.models.learning_path import RepositoryKnowledgeModel

logger = logging.getLogger("mvp")


def get_repository_knowledge(
    db: Session, repo_full_name: str, github_updated_at: str = ""
) -> Optional[dict]:
    record = (
        db.query(RepositoryKnowledgeModel)
        .filter(RepositoryKnowledgeModel.repository_full_name == repo_full_name)
        .first()
    )
    if not record:
        return None

    if github_updated_at and record.github_updated_at:
        if github_updated_at > record.github_updated_at:
            logger.info(
                "Repository knowledge is stale, will re-analyze",
                extra={"repo": repo_full_name, "github_updated_at": github_updated_at, "knowledge_generated_at": str(record.knowledge_generated_at)},
            )
            return None

    return {
        "repository_full_name": record.repository_full_name,
        "github_updated_at": record.github_updated_at or "",
        "knowledge_generated_at": record.knowledge_generated_at.isoformat() if record.knowledge_generated_at else "",
        "domain": record.domain or "",
        "difficulty": record.difficulty or "",
        "skills": _parse_json_field(record.skills),
        "core_concepts": _parse_json_field(record.core_concepts),
        "prerequisites": _parse_json_field(record.prerequisites),
        "learning_value": record.learning_value or "",
        "recommended_order": _parse_json_field(record.recommended_order),
    }


def save_repository_knowledge(
    db: Session, repo_full_name: str, knowledge: dict, github_updated_at: str = ""
) -> None:
    record = (
        db.query(RepositoryKnowledgeModel)
        .filter(RepositoryKnowledgeModel.repository_full_name == repo_full_name)
        .first()
    )

    if record:
        record.github_updated_at = github_updated_at
        record.knowledge_generated_at = datetime.now(timezone.utc)
        record.domain = knowledge.get("domain", "")
        record.difficulty = knowledge.get("difficulty", "")
        record.skills = json.dumps(knowledge.get("skills", []), ensure_ascii=False)
        record.core_concepts = json.dumps(knowledge.get("core_concepts", []), ensure_ascii=False)
        record.prerequisites = json.dumps(knowledge.get("prerequisites", []), ensure_ascii=False)
        record.learning_value = knowledge.get("learning_value", "")
        record.recommended_order = json.dumps(knowledge.get("recommended_order", []), ensure_ascii=False)
        logger.info("Repository knowledge updated", extra={"repo": repo_full_name})
    else:
        record = RepositoryKnowledgeModel(
            repository_full_name=repo_full_name,
            github_updated_at=github_updated_at,
            knowledge_generated_at=datetime.now(timezone.utc),
            domain=knowledge.get("domain", ""),
            difficulty=knowledge.get("difficulty", ""),
            skills=json.dumps(knowledge.get("skills", []), ensure_ascii=False),
            core_concepts=json.dumps(knowledge.get("core_concepts", []), ensure_ascii=False),
            prerequisites=json.dumps(knowledge.get("prerequisites", []), ensure_ascii=False),
            learning_value=knowledge.get("learning_value", ""),
            recommended_order=json.dumps(knowledge.get("recommended_order", []), ensure_ascii=False),
        )
        db.add(record)
        logger.info("Repository knowledge saved", extra={"repo": repo_full_name})

    db.commit()


def _parse_json_field(value) -> list:
    if not value:
        return []
    if isinstance(value, list):
        return value
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []
