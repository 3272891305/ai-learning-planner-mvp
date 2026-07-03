import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("mvp")


def build_planner_system_prompt() -> str:
    """
    系统提示词：学习路线规划。
    输入仅为：Repository Knowledge（结构化 JSON）和 User Profile（用户画像）。
    禁止直接读取 README。禁止再次调用仓库分析。
    """
    return (
        "你是一位资深学习路线规划导师。你的任务是根据仓库知识图谱和用户画像，"
        "生成个性化的学习路线。\n\n"
        "核心原则：\n"
        "1. 只基于提供的仓库知识（Repository Knowledge）进行规划\n"
        "2. 仓库知识是结构化的 JSON 数据，包含了技术领域、核心概念等信息\n"
        "3. 无需重新分析仓库，知识已足够做出规划\n"
        "4. 无需查看任何 README 原文\n"
        "5. 根据用户的技术水平合理安排学习顺序\n"
        "6. 学习路线应当循序渐进，由浅入深\n\n"
        "输出必须是严格的 JSON 格式，不要包含 markdown 代码块标记。"
    )


def build_planner_user_prompt(
    analyses_text: str,
    user_profile: Optional[Dict[str, Any]] = None
) -> str:
    """
    构建用户提示。
    
    输入：
    - analyses_text: 仓库知识 JSON（Repository Knowledge）
    - user_profile: 用户画像（可选），包含技能水平、偏好等
    
    禁止包含 README 原文内容。禁止再次调用仓库分析。
    """
    # User profile section
    profile_section = ""
    if user_profile:
        level = user_profile.get("skill_level", "beginner")
        style = user_profile.get("learning_style", "hands-on")
        goals = user_profile.get("goals", "")
        profile_section = (
            f"### 用户画像\n"
            f"- 技能水平: {level}\n"
            f"- 学习风格: {style}\n"
        )
        if goals:
            profile_section += f"- 学习目标: {goals}\n"
    else:
        profile_section = "### 用户画像\n- 技能水平: beginner（默认）\n- 学习风格: hands-on（默认）\n"

    return (
        f"请根据以下仓库知识和用户画像，生成个性化学习路线。\n\n"
        f"---\n\n"
        f"{profile_section}\n"
        f"---\n\n"
        f"### 仓库知识（Repository Knowledge）\n"
        f"{analyses_text}\n\n"
        f"---\n\n"
        f"请生成学习路线，包含以下结构：\n\n"
        f"**阶段 1 - 基础入门**\n"
        f"从基础知识开始，适合初学者建立基础\n\n"
        f"**阶段 2 - 核心进阶**\n"
        f"深入核心技术，开始实践项目\n\n"
        f"**阶段 3 - 高级实战**\n"
        f"综合运用所学，完成复杂项目\n\n"
        f"要求：\n"
        f"1. stages 数量应在 2 到 6 个之间\n"
        f"2. 根据用户技能水平调整难度\n"
        f"3. 每个阶段应包含相关仓库引用\n"
        f"4. 学习路线应当有明确的学习目标和验收标准\n"
        f"5. 基于 Repository Knowledge 中的核心概念和前置知识进行规划\n\n"
        f"JSON 输出格式：\n"
        '{\n'
        '  "title": "学习路线标题",\n'
        '  "summary": "路线概述",\n'
        '  "estimated_weeks": 12,\n'
        '  "weekly_hours": 10,\n'
        '  "final_capability": "最终能力描述",\n'
        '  "stages": [\n'
        '    {\n'
        '      "name": "阶段名称",\n'
        '      "goal": "学习目标",\n'
        '      "why": "为什么这样安排",\n'
        '      "prerequisite": [],\n'
        '      "skills": [],\n'
        '      "repositories": [],\n'
        '      "resources": [],\n'
        '      "project": "实践项目描述",\n'
        '      "completion": "完成标准",\n'
        '      "estimated_days": 7\n'
        '    }\n'
        '  ]\n'
        '}'
    )
