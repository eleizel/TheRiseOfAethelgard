"""Tests for Blacksmith Forge (+1..+3 upgrades) and Rune crafting/socketing."""

from __future__ import annotations

from src.core.persistence import MemoryStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.items import ITEM_REGISTRY
from src.systems.shop.forge_system import ForgeSystem


def test_forge_upgrade_scales_stats_and_persists() -> None:
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    session = GameSession(save_manager=sm, seed=12)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rowan.equipment.weapon = "sunwarden_blade"
    base_atk = rowan.effective_stats.attack

    session.party.gold = 2000
    session.party.add_item("frontier_scrap_iron", 4)
    res = ForgeSystem.upgrade_equipment(session.party, "sunwarden_blade")
    assert res.success is True
    assert session.party.equipment_upgrades["sunwarden_blade"] == 1
    assert rowan.equipment.weapon_upgrade_level == 1
    assert rowan.effective_stats.attack >= base_atk

    assert session.save_game(slot_id=1) is True
    s2 = GameSession(save_manager=sm, seed=1)
    assert s2.load_game(slot_id=1) is True
    assert s2.party.equipment_upgrades["sunwarden_blade"] == 1
    assert s2.party.active_members[0].equipment.weapon_upgrade_level == 1


def test_rune_crafting_socketing_and_swap() -> None:
    session = GameSession(seed=13)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    atk_before = rowan.effective_stats.attack

    session.party.gold = 500
    session.party.add_item("beast_fang", 2)
    session.party.add_item("blighted_spore_sac", 2)

    assert ForgeSystem.craft_rune(session.party, "rune_ember").success is True
    assert ForgeSystem.craft_rune(session.party, "rune_venom").success is True
    assert session.party.has_item("rune_ember", 1)

    assert ForgeSystem.socket_rune(session.party, rowan, "weapon", "rune_ember").success is True
    assert rowan.effective_stats.attack == atk_before + ITEM_REGISTRY["rune_ember"].stat_bonus.attack

    # Swap rune returns rune_ember back to inventory
    assert ForgeSystem.socket_rune(session.party, rowan, "weapon", "rune_venom").success is True
    assert session.party.has_item("rune_ember", 1)
    assert rowan.equipment.weapon_rune == "rune_venom"

    # Incompatible slot rejected
    assert ForgeSystem.socket_rune(session.party, rowan, "armor", "rune_ember").success is False


def test_forge_view_scroll_and_explicit_rune_picker() -> None:
    import pygame

    from src.frontends.pygame_ce.views.forge_view import ForgeView

    pygame.init()
    session = GameSession(seed=14)
    session.initialize_new_game()
    for cid in ("lyra", "melissa", "jack", "valora", "caelen", "goran", "thaddeus", "zephyr"):
        session.unlock_character(cid)

    session.party.gold = 1000
    session.party.add_item("beast_fang", 2)
    session.party.add_item("blighted_spore_sac", 2)
    assert ForgeSystem.craft_rune(session.party, "rune_ember").success is True
    assert ForgeSystem.craft_rune(session.party, "rune_venom").success is True

    fv = ForgeView(session)
    fv.on_enter()
    # Switch to SOCKET mode (index 2)
    fv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
    fv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
    assert fv.MODES[fv.mode_idx] == "SOCKET"
    assert len(fv._list_buttons) == 20  # all 10 characters x 2 slots, no [:9] cap

    # Pick a late character weapon slot (index 16) and open rune picker
    fv.selected_idx = 16
    fv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert fv.rune_picking is True
    # Explicitly choose rune_venom (not avail[0])
    venom_idx = next(i for i, (_b, rid) in enumerate(fv._rune_picker_buttons) if rid == "rune_venom")
    fv.rune_picker_index = venom_idx
    fv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert fv.rune_picking is False
    target_char = session.party.reserve_members[4]  # index 16 // 2 = 8 -> reserve[4]
    assert target_char.equipment.weapon_rune == "rune_venom"

    # Unequip rune via picker
    fv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert fv.rune_picking is True
    unequip_idx = next(i for i, (_b, rid) in enumerate(fv._rune_picker_buttons) if rid is None)
    fv.rune_picker_index = unequip_idx
    fv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert target_char.equipment.weapon_rune is None
    assert session.party.has_item("rune_venom", 1)
