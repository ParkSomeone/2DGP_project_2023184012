from typing import Literal, Optional


CharacterType = Literal["melee", "ranged"]
_CHARACTER_TYPES = ("melee", "ranged")

selected_character: Optional[CharacterType] = None
current_stage = 1
current_lane = 2
last_cleared_stage: Optional[int] = None


def reset():
    global selected_character, current_stage, current_lane, last_cleared_stage
    selected_character = None
    current_stage = 1
    current_lane = 2
    last_cleared_stage = None


def select_character(character_type: CharacterType):
    if character_type not in _CHARACTER_TYPES:
        raise ValueError(f"Unknown character type: {character_type}")
    global selected_character
    reset()
    selected_character = character_type


def record_stage_clear():
    global current_stage, last_cleared_stage
    last_cleared_stage = current_stage
    current_stage += 1


def choose_next_lane(lane: int):
    global current_lane
    if lane < 0 or lane >= 5 or abs(lane - current_lane) > 1:
        return False
    current_lane = lane
    return True
