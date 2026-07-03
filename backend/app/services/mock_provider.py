from typing import List, Optional, Dict
from app.schemas.learning_path import RepositoryBrief, Stage, LearningPathResponse
from app.services.base_provider import BaseProvider


class MockProvider(BaseProvider):
    async def generate(self, repos: List[RepositoryBrief], user_profile: Optional[Dict] = None, db=None) -> LearningPathResponse:
        names = [r.name for r in repos]
        repo_name = names[0].split("/")[-1] if "/" in names[0] else names[0]

        stages_data = [
            ("\u57fa\u7840", "\u5148\u5b66\u4e60\u57fa\u7840\u9879\u76ee", [names[0]] if len(names) >= 1 else []),
            ("\u8fdb\u9636", "\u6df1\u5165\u5b66\u4e60\u6838\u5fc3\u9879\u76ee", [names[1]] if len(names) >= 2 else []),
        ]

        remaining = names[2:]
        stage_idx = 0
        for r in remaining:
            stages_data[stage_idx % 2][2].append(r)
            stage_idx += 1

        stages = [
            Stage(name=s[0], description=s[1], repositories=s[2])
            for s in stages_data
        ]

        return LearningPathResponse(
            title=f"{repo_name} \u5b66\u4e60\u8def\u7ebf",
            stages=stages,
        )
