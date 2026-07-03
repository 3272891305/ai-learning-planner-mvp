import logging
from typing import Dict, Any

logger = logging.getLogger("mvp")


def build_analysis_system_prompt() -> str:
    """
    系统提示词：单仓库分析。
    每次只分析一个 GitHub 仓库，输出结构化知识 JSON。
    """
    return (
        "你是一位资深技术导师。你的任务是从单个 GitHub 仓库中提取结构化学习知识。\n\n"
        "核心原则：\n"
        "- 基于仓库的 README 内容进行分析\n"
        "- 不要总结 README 内容，而是提取技术要求和概念\n"
        "- 识别该仓库涉及的技术领域、核心概念和学习价值\n"
        "- 评估学习难度（beginner / intermediate / advanced / expert）\n\n"
        "输出必须是严格的 JSON 格式：\n"
        '{"name": "owner/repo",\n'
        ' "technical_domain": "主要技术领域",\n'
        ' "difficulty": "beginner|intermediate|advanced|expert",\n'
        ' "core_technologies": ["技术1", "技术2", ...],\n'
        ' "prerequisite_knowledge": ["前置知识1", "前置知识2", ...],\n'
        ' "practical_value": "high|medium|low"}\n\n'
        "注意：只输出 JSON，不要包含 markdown 代码块标记或其他说明文字。"
    )


def build_analysis_user_prompt(repo: Dict[str, Any]) -> str:
    """
    构建单个仓库的用户分析提示。
    
    输入：仓库基础信息 + 清洗后的 README。
    输出：Repository Knowledge JSON。
    每次只分析一个仓库。
    """
    name = repo.get("name", "")
    desc = (repo.get("description") or "无描述").replace("\n", " ").replace("\r", " ")
    lang = repo.get("language") or "Unknown"
    stars = repo.get("stars") or 0
    url = repo.get("githubUrl") or ""
    topics = repo.get("topics") or []
    readme = repo.get("readme")

    section = f"### 仓库信息\n名称: {name}\n描述: {desc}\n语言: {lang}\n星标: {stars}\nURL: {url}"
    if topics:
        section += "\n标签: " + ", ".join(topics)
    else:
        section += "\n标签: 无"
    if readme:
        section += "\n\n### README 内容\n" + readme
    else:
        section += "\n\n### README 不可用"
        section += "\n（README 获取失败，请仅根据仓库元数据进行分析）"

    return (
        f"请分析以下 GitHub 仓库，提取结构化学习知识：\n\n"
        f"{section}\n\n"
        "请输出：\n"
        "- technical_domain: 该仓库所属的技术领域\n"
        "- core_technologies: 该仓库涉及的核心技术列表\n"
        "- prerequisite_knowledge: 学习该仓库所需的前置知识\n"
        "- difficulty: 学习难度（beginner/intermediate/advanced/expert）\n"
        "- practical_value: 实用价值（high/medium/low）\n\n"
        "JSON 格式：\n"
        '{"name": "...", "technical_domain": "...", "core_technologies": [...], "prerequisite_knowledge": [...], "difficulty": "...", "practical_value": "..."}'
    )
