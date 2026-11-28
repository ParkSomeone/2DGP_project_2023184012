import os
from dataclasses import dataclass
from typing import Dict, Literal, Mapping, Optional

from game_progress import CharacterType


SkillKind = Literal["slash", "dash", "area", "spread", "rain", "explosive"]


@dataclass(frozen=True)
class ActiveSkill:
    key: str
    name: str
    kind: SkillKind
    description: str
    damage: int
    cooldown: float
    projectile_speed: float
    projectile_count: int
    spread_angle: float = 0.0


@dataclass(frozen=True)
class CharacterDefinition:
    character_type: CharacterType
    image_filename: str
    active_skills: Mapping[str, ActiveSkill]

    @property
    def image_path(self):
        return os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                "image",
                self.image_filename,
            )
        )


CHARACTERS: Dict[CharacterType, CharacterDefinition] = {
    "melee": CharacterDefinition(
        character_type="melee",
        image_filename="character_type1.png",
        active_skills={
            "w": ActiveSkill(
                "w", "검기", "slash", "조준 방향으로 검기를 날립니다.",
                12, 3.0, 780.0, 1,
            ),
            "e": ActiveSkill(
                "e", "발도", "dash", "조준 지점까지 돌진해 경로를 벱니다.",
                8, 5.0, 690.0, 1,
            ),
            "r": ActiveSkill(
                "r", "난도", "area", "플레이어 주변을 원형으로 공격합니다.",
                30, 9.0, 520.0, 1,
            ),
        },
    ),
    "ranged": CharacterDefinition(
        character_type="ranged",
        image_filename="character_type2.png",
        active_skills={
            "w": ActiveSkill(
                "w", "산탄", "spread", "여러 발의 화살을 부채꼴로 발사합니다.",
                8, 3.0, 780.0, 5, 0.28,
            ),
            "e": ActiveSkill(
                "e", "화살비", "rain", "조준 지점 주변에 화살비를 내립니다.",
                8, 5.0, 690.0, 5, 0.18,
            ),
            "r": ActiveSkill(
                "r", "폭발화살", "explosive", "조준 지점에서 폭발하는 화살입니다.",
                30, 9.0, 520.0, 1,
            ),
        },
    ),
}


def get_character_definition(
    character_type: Optional[CharacterType],
) -> CharacterDefinition:
    selected_type = character_type or "melee"
    try:
        return CHARACTERS[selected_type]
    except KeyError as error:
        raise ValueError(f"Unknown character type: {selected_type}") from error
