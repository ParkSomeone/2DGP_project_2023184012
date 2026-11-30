import math

import game_framework
import game_progress
from character_data import get_character_definition
from pico2d import (
    SDL_KEYDOWN,
    SDL_KEYUP,
    SDLK_SPACE,
    SDLK_a,
    SDLK_d,
    SDLK_s,
    draw_circle,
    draw_line,
    draw_rectangle,
    load_image,
)
from transitions import Machine

from stage_config import (
    GRAVITY,
    GROUND_TOP,
    PLAYER_HEIGHT,
    PLAYER_INVULNERABLE_DURATION,
    PLAYER_JUMP_VELOCITY,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
    PLAYER_START_POTIONS,
    PLAYER_START_X,
    PLAYER_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    MELEE_AREA_RADIUS,
    MELEE_DASH_AIM_THICKNESS,
    MELEE_SLASH_BAND_HEIGHT,
    RANGED_ARROW_RAIN_WIDTH,
    RANGED_EXPLOSIVE_AIM_RADIUS,
    RANGED_SHOTGUN_PREVIEW_RANGE,
    WORLD_SCROLL_SPEED,
    XP_REQUIRED_PER_LEVEL,
    LEVEL_UPGRADE_TOKENS,
    MONSTER_DAMAGE_RATIO,
    PLAYER_HITSTUN_DURATION,
)
from stage_rules import aim_direction, award_experience


class Player:
    def __init__(self):
        self.character = get_character_definition(
            game_progress.selected_character
        )
        self.image = load_image(self.character.image_path)
        self.character_type = self.character.character_type
        self.active_skills = self.character.active_skills
        self.x = float(PLAYER_START_X)
        self.y = float(GROUND_TOP)
        self.previous_x = self.x
        self.previous_y = self.y
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.speed = PLAYER_SPEED
        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP
        self.level = 1
        self.experience = 0
        self.potions = PLAYER_START_POTIONS
        self.upgrade_tokens = 0
        self.permanent_upgrades = []
        self.auto_attack_upgrade_level = 0
        self.active_skill_levels = {key: 1 for key in self.active_skills}
        self.active_skill_upgrade_stacks = {key: 0 for key in self.active_skills}
        self.cooldowns = {
            key: 0.0 for key in self.active_skills
        }
        self.passive_slots = [0.0, 0.0, 0.0]
        self.auto_attack_timer = 0.5
        self.invulnerable_timer = 0.0
        self.hitstun_timer = 0.0
        self.knockback_speed = WORLD_SCROLL_SPEED
        self.velocity_y = 0.0
        self.grounded = True
        self.previous_y = self.y
        self.jump_requested = False
        self.drop_requested = False
        self.drop_through_platform = None
        self.move_direction = 0
        self.pressed_keys = set()
        self.animation_time = 0.0
        self.selected_skill = None
        self.aim_direction = -1
        self.aim_mouse_x = self.x - 100
        self.aim_mouse_y = self.y + self.height * 0.7
        self.dash_damage = 0
        self.dash_hit_targets = set()
        self.dash_segment = None
        self.death_reported = False

        game_progress.restore_player_state(self)

        self.machine = Machine(
            model=self,
            states=("RUN", "AIM", "DASH", "HITSTUN", "DEAD"),
            initial="RUN",
            auto_transitions=False,
            transitions=(
                {"trigger": "begin_aim", "source": "RUN", "dest": "AIM"},
                {"trigger": "cancel_aim", "source": "AIM", "dest": "RUN"},
                {"trigger": "begin_dash", "source": "AIM", "dest": "DASH"},
                {"trigger": "finish_dash", "source": "DASH", "dest": "RUN"},
                {
                    "trigger": "start_hitstun",
                    "source": ("RUN", "AIM", "DASH"),
                    "dest": "HITSTUN",
                },
                {"trigger": "recover", "source": "HITSTUN", "dest": "RUN"},
                {
                    "trigger": "transition_to_dead",
                    "source": ("RUN", "AIM", "DASH", "HITSTUN"),
                    "dest": "DEAD",
                },
            ),
        )

    @property
    def left(self):
        return self.x - self.width / 2

    @property
    def right(self):
        return self.x + self.width / 2

    @property
    def bottom(self):
        return self.y

    @property
    def top(self):
        return self.y + self.height

    @property
    def alive(self):
        return self.state != "DEAD"

    def handle_event(self, event):
        if event.type == SDL_KEYDOWN:
            self.pressed_keys.add(event.key)
            if event.key == SDLK_SPACE:
                if SDLK_s in self.pressed_keys:
                    self.drop_requested = True
                else:
                    self.jump_requested = True
        elif event.type == SDL_KEYUP:
            self.pressed_keys.discard(event.key)
        if SDLK_d in self.pressed_keys:
            self.move_direction = 1
        elif SDLK_a in self.pressed_keys:
            self.move_direction = -1
        else:
            self.move_direction = 0

    def set_aim_target(self, mouse_x, mouse_y):
        self.aim_mouse_x = float(mouse_x)
        self.aim_mouse_y = float(mouse_y)
        self.aim_direction = aim_direction(self.aim_mouse_x, self.x)

    def can_use_skill(self, key):
        return (
            self.alive
            and self.state == "RUN"
            and key in self.cooldowns
            and self.cooldowns[key] <= 0
        )

    def start_aiming(self, key, mouse_x, mouse_y):
        if not self.can_use_skill(key):
            return False
        self.selected_skill = key
        self.set_aim_target(mouse_x, mouse_y)
        self.begin_aim()
        return True

    def start_dash(self, target_x, target_y, damage):
        if self.state != "AIM":
            return False
        destination = (
            min(SCREEN_WIDTH - self.width / 2, max(self.width / 2, float(target_x))),
            min(
                SCREEN_HEIGHT - self.height,
                max(GROUND_TOP, float(target_y) - self.height / 2),
            ),
        )
        start_x, start_y = self.x, self.y
        self.x, self.y = destination
        self.previous_x, self.previous_y = start_x, start_y
        self.velocity_y = 0.0
        self.grounded = False
        self.drop_through_platform = None
        self.dash_segment = (
            start_x,
            start_y + self.height / 2,
            self.x,
            self.y + self.height / 2,
        )
        self.dash_damage = int(damage)
        self.dash_hit_targets.clear()
        self.begin_dash()
        return True

    def cancel_aiming(self):
        if self.state != "AIM":
            return False
        self.selected_skill = None
        self.cancel_aim()
        return True

    def take_monster_damage(self):
        if not self.alive or self.invulnerable_timer > 0:
            return False
        self.hp = max(0.0, self.hp - self.max_hp * MONSTER_DAMAGE_RATIO)
        self.invulnerable_timer = PLAYER_INVULNERABLE_DURATION
        self.hitstun_timer = PLAYER_HITSTUN_DURATION
        self.selected_skill = None
        if self.hp <= 0:
            self.transition_to_dead()
        else:
            self.start_hitstun()
        return True

    def touch_boss(self):
        if not self.alive:
            return False
        self.hp = 0.0
        self.selected_skill = None
        self.transition_to_dead()
        return True

    def add_experience(self, amount):
        self.experience, levels_gained = award_experience(
            self.experience, amount, XP_REQUIRED_PER_LEVEL
        )
        if levels_gained:
            self.level += levels_gained
            self.upgrade_tokens += LEVEL_UPGRADE_TOKENS * levels_gained
        return levels_gained

    def collect_chest(self):
        self.upgrade_tokens += 2

    def use_potion(self):
        if not self.alive or self.potions <= 0 or self.hp >= self.max_hp:
            return False
        self.potions -= 1
        self.hp = min(self.max_hp, self.hp + self.max_hp * 0.5)
        return True

    def update(self):
        dt = game_framework.frame_time
        movement_dt = dt * game_framework.simulation_scale
        if dt <= 0 or not self.alive:
            return

        self.previous_x = self.x
        self.previous_y = self.y
        self.dash_segment = None
        self.animation_time += dt
        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)
        for key in self.cooldowns:
            self.cooldowns[key] = max(0.0, self.cooldowns[key] - dt)
        self.auto_attack_timer -= dt
        self.passive_slots = [max(0.0, value - dt) for value in self.passive_slots]

        if self.state == "HITSTUN":
            self.x += self.knockback_speed * movement_dt
            self.hitstun_timer -= dt
            if self.hitstun_timer <= 0:
                self.recover()
        elif self.move_direction:
            self.x += self.move_direction * self.speed * movement_dt

        self.x = min(SCREEN_WIDTH - self.width / 2, max(self.width / 2, self.x))

        if self.jump_requested:
            if self.grounded and self.state in ("RUN", "AIM"):
                self.velocity_y = PLAYER_JUMP_VELOCITY
                self.grounded = False
            self.jump_requested = False

        if not self.grounded:
            self.y += self.velocity_y * movement_dt
            self.velocity_y -= GRAVITY * movement_dt
            if self.y <= GROUND_TOP:
                self.y = GROUND_TOP
                self.velocity_y = 0.0
                self.grounded = True

    def land_on(self, platform_top):
        self.y = float(platform_top)
        self.velocity_y = 0.0
        self.grounded = True

    def draw(self):
        if self.invulnerable_timer > 0 and int(self.invulnerable_timer * 12) % 2:
            return
        frame = int(self.animation_time * 10) % 4
        self.image.clip_composite_draw(
            frame * 64,
            0,
            64,
            96,
            0,
            "h" if self.state in ("AIM", "DASH") and self.aim_direction > 0 else "",
            self.x,
            self.y + self.height / 2,
            self.width,
            self.height,
        )
        if self.state == "AIM":
            self._draw_skill_aim_indicator()

    def _draw_skill_aim_indicator(self):
        skill = self.active_skills.get(self.selected_skill)
        if skill is None:
            return

        origin_x = self.x + self.aim_direction * self.width / 2
        origin_y = self.y + self.height * 0.68
        mouse_x = self.aim_mouse_x
        mouse_y = self.aim_mouse_y

        if skill.kind == "slash":
            end_x = SCREEN_WIDTH if self.aim_direction > 0 else 0
            half_height = MELEE_SLASH_BAND_HEIGHT / 2
            bounds = (
                min(origin_x, end_x),
                origin_y - half_height,
                max(origin_x, end_x),
                origin_y + half_height,
            )
            draw_rectangle(*bounds, 67, 205, 255, 45, True)
            draw_rectangle(*bounds, 134, 231, 255, 220, False)
            return

        if skill.kind == "dash":
            dash_origin_x = self.x
            dash_origin_y = self.y + self.height / 2
            dx, dy = mouse_x - dash_origin_x, mouse_y - dash_origin_y
            length = max(1.0, math.hypot(dx, dy))
            half_width = MELEE_DASH_AIM_THICKNESS / 2
            perpendicular_x = -dy / length * half_width
            perpendicular_y = dx / length * half_width
            points = (
                (dash_origin_x + perpendicular_x, dash_origin_y + perpendicular_y),
                (mouse_x + perpendicular_x, mouse_y + perpendicular_y),
                (mouse_x - perpendicular_x, mouse_y - perpendicular_y),
                (dash_origin_x - perpendicular_x, dash_origin_y - perpendicular_y),
            )
            for index in range(4):
                start = points[index]
                end = points[(index + 1) % 4]
                draw_line(*start, *end, 255, 209, 102, 210)
            draw_line(dash_origin_x, dash_origin_y, mouse_x, mouse_y, 255, 239, 185, 150)
            return

        if skill.kind == "area":
            center_y = self.y + self.height / 2
            draw_circle(self.x, center_y, int(MELEE_AREA_RADIUS), 255, 109, 91, 110)
            draw_circle(self.x, center_y, int(MELEE_AREA_RADIUS), 255, 143, 121, 230)
            return

        if skill.kind == "spread":
            base_angle = math.atan2(mouse_y - origin_y, mouse_x - origin_x)
            half_angle = skill.spread_angle / 2
            radius = RANGED_SHOTGUN_PREVIEW_RANGE
            segment_count = 12
            previous = None
            for index in range(segment_count + 1):
                angle = base_angle - half_angle + skill.spread_angle * index / segment_count
                point = (origin_x + math.cos(angle) * radius, origin_y + math.sin(angle) * radius)
                draw_line(origin_x, origin_y, *point, 93, 228, 192, 45)
                if previous is not None:
                    draw_line(*previous, *point, 93, 228, 192, 220)
                previous = point
            return

        if skill.kind == "rain":
            half_width = RANGED_ARROW_RAIN_WIDTH / 2
            bounds = (mouse_x - half_width, 0, mouse_x + half_width, SCREEN_HEIGHT)
            draw_rectangle(*bounds, 255, 211, 91, 42, True)
            draw_rectangle(*bounds, 255, 224, 139, 220, False)
            draw_line(mouse_x, SCREEN_HEIGHT - 18, mouse_x, 18, 255, 225, 153, 180)
            return

        if skill.kind == "explosive":
            draw_line(origin_x, origin_y, mouse_x, mouse_y, 255, 165, 91, 150)
            draw_circle(
                mouse_x,
                mouse_y,
                RANGED_EXPLOSIVE_AIM_RADIUS,
                255,
                143,
                82,
                95,
            )
            draw_circle(
                mouse_x,
                mouse_y,
                RANGED_EXPLOSIVE_AIM_RADIUS,
                255,
                176,
                105,
                230,
            )

    def add_upgrade_token(self, count):
        self.upgrade_tokens += max(0, int(count))

    @property
    def auto_attack_damage(self):
        return 1 + max(0, int(self.auto_attack_upgrade_level))

    def apply_upgrade(self, upgrade_key):
        """Apply one selected upgrade stack and spend one upgrade token."""
        if self.upgrade_tokens <= 0:
            return False
        if upgrade_key == "auto_attack":
            self.auto_attack_upgrade_level += 1
        else:
            key = upgrade_key[6:] if upgrade_key.startswith("skill_") else upgrade_key
            if key not in self.active_skill_levels:
                return False
            if self.active_skill_levels[key] >= 5:
                return False
            if key not in self.active_skill_upgrade_stacks:
                self.active_skill_upgrade_stacks[key] = 0
            self.active_skill_upgrade_stacks[key] += 1
            if self.active_skill_upgrade_stacks[key] >= 5:
                self.active_skill_upgrade_stacks[key] = 0
                self.active_skill_levels[key] = min(
                    5, self.active_skill_levels[key] + 1
                )
        self.upgrade_tokens -= 1
        return True

    def next_auto_attack_ready(self):
        if self.auto_attack_timer > 0:
            return False
        self.auto_attack_timer = 1.1
        return True
