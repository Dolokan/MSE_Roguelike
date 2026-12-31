# src/application/game_session.py

import math
from typing import Optional
from src.progression.application.services.inventory_service import InventoryService
from src.progression.domain.events import StatsUpdated, UpgradeSelected
from src.combat.application.services.enemy_spawn_service import EnemySpawnService
from src.combat.domain.model.Player import Player
from src.combat.domain.model.Weapon import Weapon
from src.combat.domain.model.XPObject import XPObject
from src.combat.domain.services.collision_service import CollisionService
from src.combat.infrastructure.repositories import XPObjectRepository
from src.combat.infrastructure.repositories.in_memory_enemy_repository import EnemyRepository
from src.combat.infrastructure.repositories.in_memory_weapon_repository import WeaponRepository
from src.progression.domain.model.xp_progression import XPProgression
from functools import reduce
from src.progression.domain.model.inventory import Inventory
from src.progression.domain.value_objects.player_stats import PlayerStats
from src.progression.domain.value_objects.weapon_stats import WeaponStats
from src.progression.domain.value_objects.upgrade import Upgrade


class GameSession:
    def __init__(
            self,
            player: Player,
            enemy_repository: EnemyRepository,
            enemy_spawn_service: EnemySpawnService,
            weapon_repository: WeaponRepository,
            collision_service: CollisionService,
            xp_object_repository: XPObjectRepository,
            xp_progression: XPProgression,
            inventory: Inventory,
            base_player_stats: PlayerStats,
            inventory_service: Optional[InventoryService] = None,
    ) -> None:
        self._next_xp_id = 0
        self.xp_object_repository = xp_object_repository
        self.xp_progression = xp_progression
        self.player = player
        self.enemy_repository = enemy_repository
        self.enemy_spawn_service = enemy_spawn_service
        self.weapon_repository = weapon_repository
        self.collision_service = collision_service
        self.inventory = inventory
        self.base_player_stats = base_player_stats
        self.inventory_service = (
            inventory_service
            if inventory_service is not None
            else InventoryService(inventory=inventory, base_stats=base_player_stats)
        )
        self.current_xp_multiplier = base_player_stats.xp_multiplier
        self.is_paused = False
        self.is_game_over = False

        # Walkable arena boundaries for player clamping
        self.arena_bounds = (64.0, 64.0, 1184.0, 624.0)
        # Outer level edges so enemies emerge from underneath foreground trees
        self.spawn_bounds = (0.0, 0.0, 1248.0, 688.0)

        self.entity_size = 32.0
        self.player_invulnerability_timer = 0.0

        # Auto-spawner configuration
        self.spawn_interval = 3.0
        self.spawn_timer = 0.0
        self.max_active_enemies = 15

        # Orbiting weapon state
        self.orbit_angle = 0.0
        self.orbit_angular_speed = 3.5
        self.enemy_hit_cooldowns: dict[int, float] = {}

    def toggle_pause(self) -> None:
        # Toggle paused state for shop overlay or debug shortcut
        self.is_paused = not self.is_paused

    def open_shop(self) -> None:
        # Pause simulation when level-up triggers the upgrade shop
        self.is_paused = True

    def close_shop(self) -> None:
        # Resume simulation after upgrade selection
        self.is_paused = False

    def apply_upgrade(self, upgrade: Upgrade) -> None:
        # Translate direct upgrade call into UpgradeSelected domain event
        event = UpgradeSelected(
            player_id=self.player.player_id,
            upgrade_name=upgrade.name,
            stat_type=upgrade.stat_type.value,
            modifier=upgrade.modifier,
        )
        self.handle_upgrade_selected(event)

    def handle_upgrade_selected(self, event: UpgradeSelected) -> StatsUpdated:
        # Reject events addressed to a different player before mutating inventory
        if event.player_id != self.player.player_id:
            raise ValueError(
                f"Event player_id {event.player_id} does not match "
                f"session player_id {self.player.player_id}."
            )

        # Delegate persistence and player stat calculation to progression service
        stats_event = self.inventory_service.add_upgrade(event)
        self.apply_stats_updated(stats_event)

        # Keep weapon stats in sync until weapon stats emit their own event
        self._recalculate_weapon_stats()
        return stats_event

    def apply_stats_updated(self, event: StatsUpdated) -> None:
        # Reject stats events addressed to a different player
        if event.player_id != self.player.player_id:
            raise ValueError(
                f"Event player_id {event.player_id} does not match "
                f"session player_id {self.player.player_id}."
            )

        self.player.max_hp = event.max_hp
        self.player.armor = event.armor
        self.current_xp_multiplier = event.xp_multiplier

    def _recalculate_weapon_stats(self) -> None:
        # Recompute equipped weapon stats from current inventory
        for weapon in self.weapon_repository.find_all():
            new_weapon_stats = WeaponStats(
                power=weapon.base_power,
                fire_rate=weapon.base_fire_rate,
            ).calculate_with_inventory(self.inventory)
            weapon.update_stats(
                power=new_weapon_stats.power,
                fire_rate=new_weapon_stats.fire_rate,
            )
            self.weapon_repository.save(weapon)

    def get_orbit_weapon_positions(self) -> list[tuple[Weapon, float, float]]:
        # Compute current screen coordinates for all equipped orbiting weapons
        weapons = self.weapon_repository.find_all()
        if not weapons:
            return []

        positions: list[tuple[Weapon, float, float]] = []
        for index, weapon in enumerate(weapons):
            angle_offset = (2.0 * math.pi * index) / len(weapons)
            angle = self.orbit_angle + angle_offset
            weapon_x = self.player.x + math.cos(angle) * weapon.range
            weapon_y = self.player.y + math.sin(angle) * weapon.range
            positions.append((weapon, weapon_x, weapon_y))
        return positions

    def get_orbit_weapon_position(self, weapon: Weapon) -> tuple[float, float]:
        # Compute single weapon coordinates using current orbit angle
        orbit_x = self.player.x + math.cos(self.orbit_angle) * weapon.range
        orbit_y = self.player.y + math.sin(self.orbit_angle) * weapon.range
        return orbit_x, orbit_y

    def step(self, dt: float, move_dx: float, move_dy: float) -> None:
        # Halt simulation while upgrade shop is open or run has ended
        if self.is_paused or self.is_game_over:
            return

        # Advance enemy spawn timer and spawn at outer level edge
        self.spawn_timer += dt
        if self.spawn_timer + 1e-9 >= self.spawn_interval:
            self.spawn_timer = max(0.0, self.spawn_timer - self.spawn_interval)
            if len(self.enemy_repository.find_all_active()) < self.max_active_enemies:
                self.enemy_spawn_service.spawn_slime_at_arena_edge(self.spawn_bounds)

        # Decrease player invulnerability cooldown
        if self.player_invulnerability_timer > 0.0:
            self.player_invulnerability_timer = max(0.0, self.player_invulnerability_timer - dt)

        # Move player and clamp inside inner tree border
        self.player.move(move_dx, move_dy, dt)
        min_x, min_y, max_x, max_y = self.arena_bounds
        self.player.x = max(min_x, min(self.player.x, max_x))
        self.player.y = max(min_y, min(self.player.y, max_y))

        # Collect XP gems in range of the player
        self._collect_nearby_xp()

        # Move active enemies toward player and check contact damage
        for enemy in self.enemy_repository.find_all_active():
            dir_x = self.player.x - enemy.x
            dir_y = self.player.y - enemy.y
            distance = math.hypot(dir_x, dir_y)
            if distance > 0:
                enemy.move(dir_x / distance, dir_y / distance, dt)

            if self._rects_overlap(self.player.x, self.player.y, enemy.x, enemy.y):
                self._on_enemy_hit_player(enemy)

        # Update orbiting weapons and apply damage on enemy contact
        self._update_orbiting_weapons(dt)

    def _update_orbiting_weapons(self, dt: float) -> None:
        # Imperative
        # Tick down per-enemy hit cooldowns
        # for enemy_id in list(self.enemy_hit_cooldowns.keys()):
        #     remaining = self.enemy_hit_cooldowns[enemy_id] - dt
        #     if remaining <= 0.0:
        #         del self.enemy_hit_cooldowns[enemy_id]
        #     else:
        #         self.enemy_hit_cooldowns[enemy_id] = remaining

        # FPR
        # Build updated cooldown dict without mutating during iteration
        self.enemy_hit_cooldowns = {
            enemy_id: remaining - dt
            for enemy_id, remaining in self.enemy_hit_cooldowns.items()
            if remaining - dt > 0.0
        }

        weapons = self.weapon_repository.find_all()
        if not weapons:
            return

        # Advance shared orbit angle
        self.orbit_angle = (self.orbit_angle + self.orbit_angular_speed * dt) % (2.0 * math.pi)

        active_enemies = self.enemy_repository.find_all_active()
        for _, weapon_x, weapon_y in self.get_orbit_weapon_positions():
            for enemy in active_enemies:
                if enemy.enemy_id in self.enemy_hit_cooldowns:
                    continue
                if self._rects_overlap(weapon_x, weapon_y, enemy.x, enemy.y):
                    weapon = weapons[0]
                    enemy_died = self.collision_service.process_weapon_enemy_collision(weapon.power, enemy)
                    self.enemy_hit_cooldowns[enemy.enemy_id] = 1.0 / weapon.fire_rate
                    if enemy_died:
                        self._drop_xp_at(enemy.x, enemy.y, value=25)

    def _rects_overlap(self, ax: float, ay: float, bx: float, by: float) -> bool:
        # Axis-aligned bounding box overlap check without pygame dependency
        size = self.entity_size
        return ax < bx + size and ax + size > bx and ay < by + size and ay + size > by

    def _on_enemy_hit_player(self, enemy) -> None:
        # Delegate damage calculation to domain service if player is vulnerable
        if self.player_invulnerability_timer > 0.0:
            return

        player_died = self.collision_service.process_enemy_player_collision(enemy, self.player)
        self.player_invulnerability_timer = 0.5
        if player_died or self.player.hp <= 0:
            self.is_game_over = True

    def _drop_xp_at(self, x: float, y: float, value: int = 25) -> XPObject:
        # Spawn a collectible XP object where an enemy was defeated
        xp_obj = XPObject(
            xp_object_id=self._next_xp_id,
            xp_value=value,
            x=x,
            y=y,
        )
        self._next_xp_id += 1
        self.xp_object_repository.save(xp_obj)
        return xp_obj

    # Imperative
    def _collect_nearby_xp_imperative(self) -> None:
        # Collect active XP objects overlapping with the player hitbox
        for xp_obj in self.xp_object_repository.find_all_active():
            if self._rects_overlap(self.player.x, self.player.y, xp_obj.x, xp_obj.y):
                xp_obj.collect()
                xp_multiplier = self.base_player_stats.calculate_with_inventory(self.inventory).xp_multiplier
                level_up_events = self.xp_progression.add_xp(int(xp_obj.xp_value * xp_multiplier))
                if level_up_events:
                    self.open_shop()

    # FPR
    def _collect_nearby_xp(self) -> None:
        # Filter active XP objects overlapping with the player hitbox
        collected_gems = list(
            filter(
                lambda xp_obj: self._rects_overlap(self.player.x, self.player.y, xp_obj.x, xp_obj.y),
                self.xp_object_repository.find_all_active(),
            )
        )
        if not collected_gems:
            return

        # Mark matched gems as collected before aggregating XP
        for xp_obj in collected_gems:
            xp_obj.collect()

        # Aggregate collected XP values via map and reduce
        total_xp = reduce(
            lambda acc, value: acc + value,
            map(lambda xp_obj: xp_obj.xp_value, collected_gems),
            0,
        )
        # Apply active XP multiplier from recalculated player stats
        effective_xp = int(total_xp * self.current_xp_multiplier)
        if self.xp_progression.add_xp(effective_xp):
            self.open_shop()