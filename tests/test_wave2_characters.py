"""Unit tests for Phase S0 Wave 2 companion mechanics, skill trees, gear, and assets."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from src.core.session import GameSession
from src.data.abilities import ABILITY_REGISTRY
from src.data.characters import create_character
from src.data.classes import CLASS_REGISTRY
from src.data.items import ITEM_REGISTRY, ItemType
from src.data.skill_trees import CHARACTER_TREES, create_character_skill_tree
from src.entities.actor import resolve_status_type

ALL_CHARACTER_IDS = (
    "rowan",
    "rachel",
    "lyra",
    "melissa",
    "jack",
    "valora",
    "caelen",
    "goran",
    "zephyr",
    "thaddeus",
)
WAVE2_CHARACTER_IDS = ("caelen", "goran", "zephyr", "thaddeus")


def test_all_ten_characters_instantiate_with_valid_gear_and_abilities() -> None:
    for cid in ALL_CHARACTER_IDS:
        char = create_character(cid, level=5)
        assert char.level == 5
        assert char.class_id in CLASS_REGISTRY
        for ab_id in char.learned_abilities:
            assert ab_id in ABILITY_REGISTRY, f"{cid} missing ability '{ab_id}'"
        if char.equipment.weapon:
            w = ITEM_REGISTRY[char.equipment.weapon]
            assert w.item_type == ItemType.WEAPON
        if char.equipment.armor:
            a = ITEM_REGISTRY[char.equipment.armor]
            assert a.item_type == ItemType.ARMOR
        if char.equipment.accessory:
            acc = ITEM_REGISTRY[char.equipment.accessory]
            assert acc.item_type == ItemType.ACCESSORY


def test_wave2_skill_trees_abilities_and_statuses_are_valid() -> None:
    for cid in WAVE2_CHARACTER_IDS:
        assert cid in CHARACTER_TREES
        tree = create_character_skill_tree(cid)
        assert len(tree.nodes) >= 7
        char = create_character(cid, level=1)
        char.skill_points = 50

        # Unlock in dependency order
        remaining = list(tree.nodes.keys())
        while remaining:
            progressed = False
            for node_id in list(remaining):
                can, _ = tree.can_unlock(node_id, char.skill_points)
                if can:
                    assert tree.unlock_node(char, node_id) is True
                    remaining.remove(node_id)
                    progressed = True
            assert progressed, f"Could not unlock remaining nodes for {cid}: {remaining}"

        for ab_id in char.learned_abilities:
            ab = ABILITY_REGISTRY[ab_id]
            if ab.status_inflict:
                assert resolve_status_type(ab.status_inflict) is not None, ab.status_inflict
            for extra_status, _ in ab.extra_statuses:
                assert resolve_status_type(extra_status) is not None, extra_status


def test_wave2_unlock_character_scales_and_roundtrips_save() -> None:
    session = GameSession(seed=77)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    for _ in range(4):
        rowan.gain_exp(rowan.exp_to_next_level)
    assert rowan.level >= 5

    for cid in WAVE2_CHARACTER_IDS:
        unlocked = session.unlock_character(cid)
        assert unlocked is not None
        assert unlocked.level == rowan.level
        assert cid in session.skill_trees

    assert len(session.party.active_members) == 4
    assert len(session.party.reserve_members) == 2

    memento = session.create_memento(slot_id=1)
    restored = GameSession(seed=77)
    restored.restore_from_memento(memento)
    for cid in WAVE2_CHARACTER_IDS:
        assert restored.has_character(cid)
        assert cid in restored.skill_trees


def test_wave2_sprites_and_portraits_exist_with_exact_dimensions() -> None:
    root = Path(__file__).resolve().parents[1] / "assets"
    for cid in WAVE2_CHARACTER_IDS:
        sprite_path = root / "sprites" / f"{cid}.png"
        portrait_path = root / "portraits" / f"{cid}.png"
        assert sprite_path.exists(), f"Missing sprite: {sprite_path}"
        assert portrait_path.exists(), f"Missing portrait: {portrait_path}"
        with Image.open(sprite_path) as sp:
            assert sp.size == (64, 80)
        with Image.open(portrait_path) as pr:
            assert pr.width == pr.height and pr.width >= 128
