import math

import game_framework
import game_world
import game_progress
from pico2d import (
    SDL_BUTTON_LEFT,
    SDL_BUTTON_RIGHT,
    SDL_KEYDOWN,
    SDL_MOUSEBUTTONDOWN,
    SDL_MOUSEMOTION,
    SDL_QUIT,
    SDLK_ESCAPE,
    SDLK_e,
    SDLK_p,
    SDLK_q,
    SDLK_r,
    SDLK_w,
    get_events,
    update_canvas,
    clear_canvas,
)

from player import Player
from boss import Boss
from monster import Monster
from stage_config import (
    ACTIVE_SKILL_EFFECT_DURATION,
    AIM_MAX_DURATION,
    AUTO_ATTACK_RANGE,
    AUTO_ATTACK_SPEED,
    GROUND_TOP,
    MELEE_AREA_RADIUS,
    MELEE_DASH_HITBOX_WIDTH,
    MELEE_SLASH_BAND_HEIGHT,
    MAX_FRAME_DELTA,
    PLAYER_XP_PER_MONSTER,
    RANGED_ARROW_RAIN_COUNT,
    RANGED_ARROW_RAIN_WIDTH,
    RANGED_EXPLOSION_RADIUS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    STAGE_DURATION,
    CHEST_UPGRADE_TOKENS,
    DEBUG_MODE,
)
from stage_objects import (
    ArrowProjectile,
    CircleSkillEffect,
    DeathEffect,
    ExplosiveArrow,
    FallingArrow,
    Ground,
    HorizontalSlashWave,
    Projectile,
    ScrollingBackground,
    StageSpawner,
    TreasureChest,
    create_initial_platforms,
)
from stage_rules import intersects, simulation_scale
from stage_ui import draw_centered_text, draw_hud
import stage_node_mode


_PLAYER_SKILL_KEYS = {
    SDLK_w: "w",
    SDLK_e: "e",
    SDLK_r: "r",
}

_player = None
_boss = None
_spawner = None
_platforms = []
_stage_events = []
_mouse_x = SCREEN_WIDTH / 2
_mouse_y = SCREEN_HEIGHT / 2
_remaining_time = STAGE_DURATION
_outcome = None
_aim_elapsed = 0.0
_survival_transitioned = False


def consume_events():
    pending = list(_stage_events)
    _stage_events.clear()
    return pending


def _emit_event(event_type, **payload):
    _stage_events.append({"type": event_type, **payload})


def _skill_damage_values(skill_key):
    skill = _player.active_skills[skill_key]
    level = min(5, max(1, _player.active_skill_levels.get(skill_key, 1)))
    count = max(1, int(skill.projectile_count))
    base_total = int(skill.damage) * count
    scaled_total = int(base_total * (1 + 0.75 * (level - 1)) + 0.5)
    quotient, remainder = divmod(scaled_total, count)
    return tuple(quotient + (1 if index < remainder else 0) for index in range(count))


def _objects_of_type(object_type):
    for layer in game_world.world:
        for obj in tuple(layer):
            if isinstance(obj, object_type):
                yield obj


def _set_mouse_position(x, y):
    global _mouse_x, _mouse_y
    _mouse_x = max(0, min(SCREEN_WIDTH, float(x)))
    _mouse_y = max(0, min(SCREEN_HEIGHT, float(y)))
    if _player is not None and _player.state == "AIM":
        _player.set_aim_target(_mouse_x, _mouse_y)


def _start_aim(skill_key):
    global _aim_elapsed
    if _player.start_aiming(skill_key, _mouse_x, _mouse_y):
        _aim_elapsed = 0.0
        return True
    return False


def _fire_active_skill():
    global _aim_elapsed
    skill_key = _player.selected_skill
    if _player.state != "AIM" or skill_key not in _player.active_skills:
        return

    _aim_elapsed = 0.0
    skill = _player.active_skills[skill_key]
    skill_damage = _skill_damage_values(skill_key)
    damage = skill_damage[0]
    origin_x = _player.x + _player.aim_direction * 26
    origin_y = _player.y + _player.height * 0.68

    if skill.kind == "slash":
        game_world.add_object(
            HorizontalSlashWave(
                origin_x,
                origin_y,
                _player.aim_direction,
                damage,
                skill.projectile_speed,
            ),
            1,
        )
    elif skill.kind == "dash":
        _player.start_dash(
            _mouse_x,
            _mouse_y,
            damage,
        )
        _resolve_dash_hits()
        _player.finish_dash()
    elif skill.kind == "area":
        _apply_circle_attack(
            _player.x,
            _player.y + _player.height / 2,
            MELEE_AREA_RADIUS,
            damage,
            (255, 113, 92),
        )
    elif skill.kind == "spread":
        base_angle = math.atan2(_mouse_y - origin_y, _mouse_x - origin_x)
        count = max(1, int(skill.projectile_count))
        if count == 1:
            offsets = (0.0,)
        else:
            offsets = tuple(
                -skill.spread_angle / 2
                + skill.spread_angle * index / (count - 1)
                for index in range(count)
            )
        for index, angle_offset in enumerate(offsets):
            angle = base_angle + angle_offset
            velocity = (
                math.cos(angle) * skill.projectile_speed,
                math.sin(angle) * skill.projectile_speed,
            )
            game_world.add_object(
                ArrowProjectile(
                    origin_x,
                    origin_y,
                    1 if velocity[0] >= 0 else -1,
                    skill_damage[index],
                    skill.projectile_speed,
                    active_skill=True,
                    velocity=velocity,
                ),
                1,
            )
    elif skill.kind == "rain":
        count = max(1, int(RANGED_ARROW_RAIN_COUNT))
        half_width = RANGED_ARROW_RAIN_WIDTH / 2
        for index in range(count):
            fraction = 0.5 if count == 1 else index / (count - 1)
            arrow_x = _mouse_x - half_width + RANGED_ARROW_RAIN_WIDTH * fraction
            if 0 <= arrow_x <= SCREEN_WIDTH:
                game_world.add_object(
                    FallingArrow(
                        arrow_x,
                        SCREEN_HEIGHT + 16,
                        -1,
                        skill_damage[index],
                        skill.projectile_speed,
                        active_skill=True,
                    ),
                    1,
                )
    elif skill.kind == "explosive":
        game_world.add_object(
            ExplosiveArrow(
                origin_x,
                origin_y,
                _mouse_x,
                _mouse_y,
                skill.projectile_speed,
                _player.auto_attack_damage,
                damage,
                RANGED_EXPLOSION_RADIUS,
            ),
            1,
        )

    _player.cooldowns[skill_key] = skill.cooldown
    if _player.state == "AIM":
        _player.selected_skill = None
        _player.cancel_aim()
    else:
        _player.selected_skill = None


def init():
    global _player, _boss, _spawner, _platforms
    global _remaining_time, _outcome, _stage_events, _aim_elapsed
    global _survival_transitioned

    game_world.clear()
    _stage_events = []
    _remaining_time = STAGE_DURATION
    _outcome = None
    _aim_elapsed = 0.0
    _survival_transitioned = False
    game_framework.simulation_scale = 1.0

    game_world.add_object(ScrollingBackground(), 0)
    game_world.add_object(Ground(), 0)
    _boss = Boss()
    game_world.add_object(_boss, 1)
    _platforms = create_initial_platforms()
    _player = Player()
    game_world.add_object(_player, 1)
    _spawner = StageSpawner()


def handle_events():
    global _outcome, _aim_elapsed, _remaining_time

    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return

        if event.type == SDL_KEYDOWN and event.key == SDLK_p:
            if DEBUG_MODE and _outcome is None:
                _remaining_time = 3.0
            continue

        if event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            if _player is not None and _player.state == "AIM":
                _player.cancel_aiming()
                _aim_elapsed = 0.0
            else:
                game_framework.quit()
                return

        if event.type == SDL_KEYDOWN and event.key in _PLAYER_SKILL_KEYS:
            if _player is not None and _outcome is None:
                _start_aim(_PLAYER_SKILL_KEYS[event.key])

        elif event.type == SDL_KEYDOWN and event.key == SDLK_q:
            if _player is not None and _outcome is None:
                _player.use_potion()

        elif event.type == SDL_MOUSEMOTION:
            _set_mouse_position(
                event.x, SCREEN_HEIGHT - float(event.y)
            )

        elif event.type == SDL_MOUSEBUTTONDOWN:
            _set_mouse_position(
                event.x, SCREEN_HEIGHT - float(event.y)
            )
            if event.button == SDL_BUTTON_LEFT:
                if _player is not None and _outcome is None:
                    _fire_active_skill()
            elif event.button == SDL_BUTTON_RIGHT:
                if _player is not None:
                    _player.cancel_aiming()
                    _aim_elapsed = 0.0

        if _player is not None and _outcome is None:
            _player.handle_event(event)


def _player_box():
    return (
        _player.left,
        _player.bottom,
        _player.right,
        _player.top,
    )


def _object_box(obj):
    return (
        obj.x - obj.width / 2,
        obj.ground_y,
        obj.x + obj.width / 2,
        obj.ground_y + obj.height,
    )


def _circle_intersects_box(center_x, center_y, radius, box):
    left, bottom, right, top = box
    nearest_x = min(right, max(left, center_x))
    nearest_y = min(top, max(bottom, center_y))
    dx = center_x - nearest_x
    dy = center_y - nearest_y
    return dx * dx + dy * dy <= radius * radius


def _segment_intersects_box(x1, y1, x2, y2, box):
    left, bottom, right, top = box
    t_min, t_max = 0.0, 1.0
    for start, delta, lower, upper in (
        (x1, x2 - x1, left, right),
        (y1, y2 - y1, bottom, top),
    ):
        if abs(delta) < 1e-9:
            if start < lower or start > upper:
                return False
            continue
        enter = (lower - start) / delta
        leave = (upper - start) / delta
        if enter > leave:
            enter, leave = leave, enter
        t_min = max(t_min, enter)
        t_max = min(t_max, leave)
        if t_min > t_max:
            return False
    return True


def _segment_hits_object(segment, obj, half_width, half_height):
    x1, y1, x2, y2 = segment
    left, bottom, right, top = _object_box(obj)
    return _segment_intersects_box(
        x1,
        y1,
        x2,
        y2,
        (
            left - half_width,
            bottom - half_height,
            right + half_width,
            top + half_height,
        ),
    )


def _damage_monster(monster, damage):
    killed = monster.take_damage(damage)
    if killed:
        game_world.add_object(
            DeathEffect(monster.x, monster.ground_y + monster.height / 2),
            1,
        )
    return killed


def _apply_circle_attack(center_x, center_y, radius, damage, color):
    for monster in tuple(_objects_of_type(Monster)):
        if monster.alive and _circle_intersects_box(
            center_x,
            center_y,
            radius,
            _object_box(monster),
        ):
            _damage_monster(monster, damage)

    if _boss is not None and _boss.alive and _circle_intersects_box(
        center_x,
        center_y,
        radius,
        (
            _boss.x - _boss.width / 2,
            _boss.ground_y,
            _boss.x + _boss.width / 2,
            _boss.ground_y + _boss.height,
        ),
    ):
        if _boss.take_damage(damage, active_skill=True):
            _finish_stage("boss_defeated")

    game_world.add_object(
        CircleSkillEffect(
            center_x,
            center_y,
            radius,
            color,
            ACTIVE_SKILL_EFFECT_DURATION,
        ),
        1,
    )


def _resolve_dash_hits():
    segment = _player.dash_segment
    if segment is None:
        return

    for monster in tuple(_objects_of_type(Monster)):
        if (
            monster.alive
            and monster not in _player.dash_hit_targets
            and _segment_hits_object(
                segment,
                monster,
                MELEE_DASH_HITBOX_WIDTH / 2,
                MELEE_DASH_HITBOX_WIDTH / 2,
            )
        ):
            _player.dash_hit_targets.add(monster)
            _damage_monster(monster, _player.dash_damage)

    if (
        _boss is not None
        and _boss.alive
        and "boss" not in _player.dash_hit_targets
        and _segment_hits_object(
            segment,
            _boss,
            MELEE_DASH_HITBOX_WIDTH / 2,
            MELEE_DASH_HITBOX_WIDTH / 2,
        )
    ):
        _player.dash_hit_targets.add("boss")
        if _boss.take_damage(_player.dash_damage, active_skill=True):
            _finish_stage("boss_defeated")
    _player.dash_segment = None


def _resolve_platform_landing():
    if _player.state == "DASH":
        return

    active_platforms = [
        platform for platform in _platforms
        if platform in game_world.world[1]
    ]
    _platforms[:] = active_platforms

    if _player.drop_requested:
        _player.drop_requested = False
        if _player.grounded and _player.y > GROUND_TOP:
            platform = next(
                (
                    candidate for candidate in active_platforms
                    if _player.right > candidate.x
                    and _player.left < candidate.x + candidate.width
                    and abs(_player.y - candidate.top) < 1
                ),
                None,
            )
            if platform is not None:
                _player.drop_through_platform = platform
                _player.grounded = False

    ignored_platform = _player.drop_through_platform
    if ignored_platform is not None and (
        ignored_platform not in active_platforms
        or _player.top < ignored_platform.top
    ):
        _player.drop_through_platform = None

    if _player.grounded and _player.y > GROUND_TOP:
        standing = any(
            _player.right > platform.x
            and _player.left < platform.x + platform.width
            and abs(_player.y - platform.top) < 1
            for platform in active_platforms
        )
        if not standing:
            _player.grounded = False

    if _player.grounded or _player.velocity_y > 0:
        return

    for platform in active_platforms:
        if platform is _player.drop_through_platform:
            continue
        horizontal_overlap = (
            _player.right > platform.x
            and _player.left < platform.x + platform.width
        )
        crossed_top = (
            _player.previous_y >= platform.top
            and _player.y <= platform.top
        )
        if horizontal_overlap and crossed_top:
            _player.land_on(platform.top)
            return


def _emit_upgrade_event(source, tokens):
    if tokens <= 0:
        return
    _emit_event(
        "upgrade_requested",
        source=source,
        tokens=tokens,
        total_tokens=_player.upgrade_tokens,
    )


def _resolve_projectile_hits():
    monsters = tuple(_objects_of_type(Monster))
    for projectile in tuple(_objects_of_type(Projectile)):
        if not projectile.alive:
            continue
        segment = (
            projectile.previous_x,
            projectile.previous_y,
            projectile.x,
            projectile.y,
        )

        for monster in monsters:
            if not monster.alive or monster in projectile.hit_targets:
                continue
            if _segment_hits_object(
                segment,
                monster,
                projectile.width / 2,
                projectile.height / 2,
            ):
                _damage_monster(monster, projectile.damage)
                if projectile.piercing:
                    projectile.hit_targets.add(monster)
                else:
                    projectile.hit()
                    break

        if not projectile.alive:
            continue

        if isinstance(projectile, ExplosiveArrow) and projectile.arrived:
            _apply_circle_attack(
                projectile.x,
                projectile.y,
                projectile.explosion_radius,
                projectile.explosion_damage,
                (255, 145, 69),
            )
            projectile.hit()
            continue

        # The explosive arrow's flight path deals ordinary monster damage;
        # its active-skill damage is reserved for the detonation.
        if isinstance(projectile, ExplosiveArrow):
            continue

        if (
            projectile.active_skill
            and _boss is not None
            and _boss.alive
            and "boss" not in projectile.hit_targets
            and _segment_hits_object(
                segment,
                _boss,
                projectile.width / 2,
                projectile.height / 2,
            )
        ):
            if projectile.piercing:
                projectile.hit_targets.add("boss")
                if _boss.take_damage(projectile.damage, active_skill=True):
                    _finish_stage("boss_defeated")
            else:
                defeated = _boss.take_damage(
                    projectile.damage,
                    active_skill=True,
                )
                projectile.hit()
                if defeated:
                    _finish_stage("boss_defeated")

        if isinstance(projectile, FallingArrow) and projectile.reached_ground:
            projectile.hit()


def _award_monster_experience():
    levels_gained = _player.add_experience(PLAYER_XP_PER_MONSTER)
    _emit_event(
        "monster_defeated",
        experience=PLAYER_XP_PER_MONSTER,
        levels_gained=levels_gained,
    )
    if levels_gained:
        _emit_upgrade_event("level_up", levels_gained)


def _resolve_death_effects():
    for effect in tuple(_objects_of_type(DeathEffect)):
        if effect.complete and not effect.rewarded:
            effect.rewarded = True
            game_world.remove_object(effect)
            _award_monster_experience()


def _try_auto_attack():
    if not _player.alive or not _player.next_auto_attack_ready():
        return

    target = None
    closest_distance = AUTO_ATTACK_RANGE
    for monster in _objects_of_type(Monster):
        distance = _player.x - monster.x
        if 0 < distance < closest_distance:
            closest_distance = distance
            target = monster
    if target is None:
        _player.auto_attack_timer = 0.2
        return

    origin_y = _player.y + _player.height * 0.68
    target_y = target.ground_y + target.height * 0.55
    slope = (target_y - origin_y) / max(1.0, _player.x - target.x)
    game_world.add_object(
        Projectile(
            _player.x - 26,
            origin_y,
            -1,
            _player.auto_attack_damage,
            AUTO_ATTACK_SPEED,
            angle=slope,
        ),
        1,
    )


def _resolve_actor_collisions():
    player_box = _player_box()
    if _boss.alive and intersects(
        *player_box,
        _boss.x - _boss.width / 2,
        _boss.ground_y,
        _boss.x + _boss.width / 2,
        _boss.ground_y + _boss.height,
    ):
        _player.touch_boss()

    if not _player.alive:
        _finish_stage("player_died")
        return

    for monster in tuple(_objects_of_type(Monster)):
        if intersects(*player_box, *_object_box(monster)):
            _player.take_monster_damage()
            if not _player.alive:
                _finish_stage("player_died")
                return

    for chest in tuple(_objects_of_type(TreasureChest)):
        if chest.collected:
            continue
        if intersects(*player_box, *_object_box(chest)):
            chest.collected = True
            game_world.remove_object(chest)
            _player.add_upgrade_token(CHEST_UPGRADE_TOKENS)
            _emit_event(
                "chest_collected",
                upgrade_tokens=CHEST_UPGRADE_TOKENS,
            )
            _emit_upgrade_event("chest", CHEST_UPGRADE_TOKENS)


def _finish_stage(outcome):
    global _outcome
    if _outcome is not None:
        return
    _outcome = outcome
    game_framework.simulation_scale = 1.0
    _emit_event(outcome)


def _route_survived_event():
    global _survival_transitioned
    if _survival_transitioned:
        return False

    if not any(event["type"] == "survived" for event in _stage_events):
        return False

    pending = consume_events()
    _stage_events.extend(
        event for event in pending if event["type"] != "survived"
    )
    game_progress.record_stage_clear()
    _survival_transitioned = True
    game_framework.change_mode(stage_node_mode)
    return True


def update():
    global _remaining_time, _aim_elapsed

    dt = min(MAX_FRAME_DELTA, max(0.0, game_framework.frame_time))
    game_framework.frame_time = dt
    if _outcome is not None:
        _route_survived_event()
        return

    if _player.state == "AIM":
        _aim_elapsed += dt
        if _aim_elapsed >= AIM_MAX_DURATION - 1e-9:
            _fire_active_skill()
    else:
        _aim_elapsed = 0.0

    game_framework.simulation_scale = simulation_scale(
        _player.state == "AIM"
    )
    game_world.update()
    scaled_dt = dt * game_framework.simulation_scale
    _remaining_time = max(0.0, _remaining_time - scaled_dt)

    _resolve_dash_hits()
    _resolve_platform_landing()
    _resolve_actor_collisions()
    if _outcome is not None:
        return

    _resolve_death_effects()
    _spawner.update(_platforms)
    _try_auto_attack()
    _resolve_projectile_hits()
    if _outcome is not None:
        return

    if _remaining_time <= 0:
        _finish_stage("survived")
        _route_survived_event()


def render():
    clear_canvas()
    game_world.render()
    if _player is not None and _boss is not None:
        draw_hud(
            _player,
            _boss,
            _remaining_time,
            _stage_events,
            _outcome,
        )
        if _outcome is None:
            scale = min(SCREEN_WIDTH / 1920, SCREEN_HEIGHT / 1080)
            font_scale = max(1, min(3, int(round(2 * scale))))
            draw_centered_text(
                "A/D MOVE  SPACE JUMP  S+SPACE DROP  W/E/R AIM  Q HEAL",
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT - int(round(32 * scale)),
                SCREEN_WIDTH - int(round(40 * scale)),
                font_scale,
                (237, 223, 199),
            )
    update_canvas()


def pause():
    pass


def resume():
    pass


def finish():
    global _player, _boss, _spawner, _platforms
    game_framework.simulation_scale = 1.0
    if _player is not None:
        game_progress.store_player_state(_player)
    game_world.clear()
    _player = None
    _boss = None
    _spawner = None
    _platforms = []
