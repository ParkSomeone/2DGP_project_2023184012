from random import choice, random, randrange
from typing import Literal, Optional


CharacterType = Literal["melee", "ranged"]
_CHARACTER_TYPES = ("melee", "ranged")
LANE_COUNT = 5
VISIBLE_LEVEL_COUNT = 5
ADJACENT_CONNECTION_CHANCE = 0.25

NodeId = tuple[int, int]
stage_paths: dict[NodeId, tuple[NodeId, ...]] = {}
cleared_lanes: dict[int, int] = {}
boss_nodes: set[NodeId] = set()
_highest_level = 0

selected_character: Optional[CharacterType] = None
current_stage = 1
current_lane = 2
last_cleared_stage: Optional[int] = None
player_state: Optional[dict[str, object]] = None

_PLAYER_STATE_FIELDS = (
    "hp",
    "max_hp",
    "level",
    "experience",
    "potions",
    "upgrade_tokens",
    "permanent_upgrades",
    "auto_attack_upgrade_level",
    "active_skill_levels",
    "active_skill_upgrade_stacks",
)


def reset():
    global selected_character, current_stage, current_lane, last_cleared_stage
    global _highest_level, player_state
    selected_character = None
    current_stage = 1
    current_lane = 2
    last_cleared_stage = None
    _highest_level = 0
    player_state = None
    stage_paths.clear()
    cleared_lanes.clear()
    boss_nodes.clear()


def start_new_game():
    """Clear all run progress; call only from the title's New Game action."""
    reset()


def select_character(character_type: CharacterType):
    if character_type not in _CHARACTER_TYPES:
        raise ValueError(f"Unknown character type: {character_type}")
    global selected_character
    selected_character = character_type


def store_player_state(player):
    global player_state
    player_state = {}
    for name in _PLAYER_STATE_FIELDS:
        default = [] if name == "permanent_upgrades" else {}
        value = getattr(player, name, default)
        if value is not None:
            player_state[name] = (
                list(value) if name == "permanent_upgrades" else
                dict(value) if isinstance(value, dict) else value
            )


def restore_player_state(player):
    if player_state is None:
        return False
    for name, value in player_state.items():
        setattr(
            player,
            name,
            list(value) if name == "permanent_upgrades" else
            dict(value) if isinstance(value, dict) else value,
        )
    return True


def record_stage_clear():
    global current_stage, last_cleared_stage
    cleared_lanes[current_stage] = current_lane
    last_cleared_stage = current_stage
    if current_stage == 1:
        stage_paths[(1, current_lane)] = ()
        for level in range(2, VISIBLE_LEVEL_COUNT + 1):
            _append_level(level)
    elif current_stage >= 4:
        _append_level(current_stage + 2)
    current_stage += 1


def _append_level(level):
    global _highest_level
    nodes = tuple((level, lane) for lane in range(LANE_COUNT))
    if level % 10 == 0:
        boss_nodes.add(nodes[randrange(LANE_COUNT)])

    if level == 2:
        stage_paths[(1, current_lane)] = nodes
    else:
        for lane in range(LANE_COUNT):
            previous = (level - 1, lane)
            if previous not in boss_nodes:
                adjacent = tuple(
                    node for node in nodes if abs(node[1] - lane) == 1
                )
                branches = [
                    node for node in adjacent
                    if random() < ADJACENT_CONNECTION_CHANCE
                ]
                # A terminal's predecessor must also offer a normal route.
                if nodes[lane] in boss_nodes and not branches:
                    branches.append(choice(adjacent))
                stage_paths[previous] = tuple(sorted([nodes[lane], *branches]))

    stage_paths.update((node, ()) for node in nodes)
    _highest_level = level


def visible_levels():
    first = max(1, _highest_level - VISIBLE_LEVEL_COUNT + 1)
    return range(first, _highest_level + 1)


def available_lanes():
    if last_cleared_stage is None:
        return tuple(
            lane for lane in range(LANE_COUNT) if abs(lane - current_lane) <= 1
        )
    cleared_node = (last_cleared_stage, cleared_lanes[last_cleared_stage])
    return tuple(
        node[1] for node in stage_paths[cleared_node] if node not in boss_nodes
    )


def choose_next_lane(lane: int):
    global current_lane
    if lane not in available_lanes():
        return False
    current_lane = lane
    return True
