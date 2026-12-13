# src\tests\combat\domain\test_collision_service.py
import pytest
from src.combat.domain.model.Enemy import Enemy
from src.combat.domain.model.Player import Player
from src.combat.domain.services.collision_service import CollisionService


def test_enemy_player_collision_reduces_player_hp_with_armor() -> None:
    # Arrange player with armor and enemy with attack power
    service = CollisionService()
    player = Player(player_id=1, hp=100, max_hp=100, armor=3)
    enemy = Enemy(enemy_id=1, name="Slime", hp=50, max_hp=50, power=10)

    # Act
    player_died = service.process_enemy_player_collision(enemy, player)

    # Assert effective damage accounts for player armor
    assert player.hp == 93
    assert player_died is False


def test_enemy_player_collision_deals_minimum_one_damage() -> None:
    # Arrange heavily armored player against weak enemy
    service = CollisionService()
    player = Player(player_id=1, hp=50, max_hp=50, armor=20)
    enemy = Enemy(enemy_id=1, name="Slime", hp=50, max_hp=50, power=5)

    # Act
    player_died = service.process_enemy_player_collision(enemy, player)

    # Assert at least one damage is dealt
    assert player.hp == 49
    assert player_died is False


def test_enemy_player_collision_returns_true_when_player_dies() -> None:
    # Arrange player with low health receiving lethal hit
    service = CollisionService()
    player = Player(player_id=1, hp=5, max_hp=100, armor=0)
    enemy = Enemy(enemy_id=1, name="Slime", hp=50, max_hp=50, power=10)

    # Act
    player_died = service.process_enemy_player_collision(enemy, player)

    # Assert player reaches zero health and death is signaled
    assert player.hp == 0
    assert player_died is True


def test_weapon_enemy_collision_reduces_enemy_hp() -> None:
    # Arrange healthy enemy hit by non-lethal weapon attack
    service = CollisionService()
    enemy = Enemy(enemy_id=1, name="Slime", hp=50, max_hp=50, power=5)

    # Act
    enemy_died = service.process_weapon_enemy_collision(weapon_damage=20, enemy=enemy)

    # Assert enemy survives with reduced health
    assert enemy.hp == 30
    assert enemy_died is False


def test_weapon_enemy_collision_kills_enemy_on_lethal_hit() -> None:
    # Arrange enemy hit by lethal weapon damage
    service = CollisionService()
    enemy = Enemy(enemy_id=1, name="Slime", hp=15, max_hp=50, power=5)

    # Act
    enemy_died = service.process_weapon_enemy_collision(weapon_damage=25, enemy=enemy)

    # Assert enemy health is clamped at zero and death flag is true
    assert enemy.hp == 0
    assert enemy_died is True


def test_weapon_enemy_collision_rejects_negative_damage() -> None:
    # Arrange enemy and invalid negative damage value
    service = CollisionService()
    enemy = Enemy(enemy_id=1, name="Slime", hp=50, max_hp=50, power=5)

    # Act & Assert domain validation raises ValueError
    with pytest.raises(ValueError):
        service.process_weapon_enemy_collision(weapon_damage=-5, enemy=enemy)