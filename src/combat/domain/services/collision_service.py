# src\combat\domain\services\collision_service.py
from src.combat.domain.model.Enemy import Enemy
from src.combat.domain.model.Player import Player


class CollisionService:
    def process_enemy_player_collision(self, enemy: Enemy, player: Player) -> bool:
        # Apply enemy power to player and return true if player died
        return player.take_damage(enemy.power)

    def process_weapon_enemy_collision(self, weapon_damage: int, enemy: Enemy) -> bool:
        # Apply weapon damage to enemy and return true if enemy died
        return enemy.take_damage(weapon_damage)