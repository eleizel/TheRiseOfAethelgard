"""Tests for the Oakhaven Bramble Hound culling sidequest (Mira by the Inn)."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.core.math_utils import calculate_exp_threshold
from src.core.session import GameSession
from src.data.items import ITEM_REGISTRY
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.systems.combat.round_combat import CombatPhase, RoundCombat
from src.systems.exploration.map_data import load_map


def _ensure_pygame() -> None:
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))


def test_oakhaven_forager_trigger_alignment_and_disambiguation() -> None:
    _ensure_pygame()
    tm = load_map("oakhaven_village_main")

    barrel_girl = next(p for p in tm.props if p.id == "npc_7")
    assert barrel_girl.sprite == "assets/sprites/npcs/npc_variant_10_mujer_sentada_barril.png"

    forager_trig = next(t for t in tm.triggers if t.id == "talk_oakhaven_forager")
    inn_trig = next(t for t in tm.triggers if t.id == "trigger_enter_inn_oakhaven")
    assert forager_trig.dialogue_id == "oakhaven_forager_hounds"
    assert not forager_trig.intersects_rect(inn_trig.x, inn_trig.y, inn_trig.width, inn_trig.height)

    # Standing in front of Mira triggers her dialogue, not the inn door
    session = GameSession(seed=17)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)
    ev = ExplorationView(session)
    ev.switch_map("oakhaven_village_main", 295.0, 290.0)
    ev.facing = "up"
    ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert session.pending_dialogue_id == "oakhaven_forager_hounds"

    # Standing in front of the Inn door still triggers the inn door
    session.pending_dialogue_id = None
    session.transition_to(GameMode.EXPLORATION)
    ev.switch_map("oakhaven_village_main", 223.0, 286.0)
    ev.facing = "up"
    ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert session.pending_dialogue_id == "enter_inn_oakhaven"


def test_bramble_hound_cull_full_lifecycle_and_rewards() -> None:
    from src.data.enemies import create_enemy
    from src.data.quests import QUEST_REGISTRY

    _ensure_pygame()
    assert "healing_poultice" in ITEM_REGISTRY
    assert "mana_draught" in ITEM_REGISTRY
    session = GameSession(seed=42)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)

    qm = session.quest_manager
    dv = DialogueView(session)
    defn = QUEST_REGISTRY["bramble_hound_cull"]
    assert defn.reward.exp == 250
    assert defn.reward.gold == 200
    assert defn.reward.items == {"healing_poultice": 2, "mana_draught": 2}

    # 1. Talking to Mira before accepting shows intro dialogue
    dv.start_dialogue("oakhaven_forager_hounds")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_forager_hounds"
    # Declining does not start the quest
    dv._advance_to_node("forager_decline")
    dv._advance_node()
    assert not qm.is_quest_active("bramble_hound_cull")

    # 2. Accepting starts the quest
    dv.start_dialogue("oakhaven_forager_hounds")
    dv._advance_to_node("forager_accept")
    dv._advance_node()  # executes START_QUEST:bramble_hound_cull and advances to Rowan's reply
    assert qm.is_quest_active("bramble_hound_cull")
    step = qm.get_current_step("bramble_hound_cull")
    assert step is not None and step.id == "kill_bramble_hounds"
    assert step.required_count == 10
    dv._advance_node()  # finishes dialogue

    # 3. Talking to Mira while in progress shows reminder dialogue
    dv.start_dialogue("oakhaven_forager_hounds")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_forager_hounds_active"
    dv._advance_node()
    assert qm.is_quest_active("bramble_hound_cull")

    # 4. Defeat 2 Bramble Hounds via real CombatView victory hook
    hounds = [
        create_enemy("bramble_hound", "bh_1"),
        create_enemy("bramble_hound", "bh_2"),
    ]
    for h in hounds:
        h.current_hp = 0
    combat = RoundCombat(party=session.party, enemies=hounds, event_bus=session.event_bus, seed=7)
    combat.phase = CombatPhase.VICTORY
    session.combat = combat
    cv = CombatView(session)
    cv.update(0.016)
    assert qm.active_quests["bramble_hound_cull"].current_count == 2

    # Defeat 2 more and verify save/restore preserves 4/10 progress
    qm.on_enemy_defeated("bramble_hound", 2)
    assert qm.active_quests["bramble_hound_cull"].current_count == 4
    memento = session.create_memento(slot_id=1)
    restored = GameSession(seed=42)
    restored.restore_from_memento(memento)
    assert restored.quest_manager.active_quests["bramble_hound_cull"].current_count == 4

    # 5. Defeat remaining 6 Bramble Hounds (total 10) -> advances to return_to_forager
    restored_qm = restored.quest_manager
    restored_qm.on_enemy_defeated("bramble_hound", 6)
    next_step = restored_qm.get_current_step("bramble_hound_cull")
    assert next_step is not None and next_step.id == "return_to_forager"

    # Snapshot party state before turning in
    gold_before = restored.party.gold
    poultices_before = restored.party.inventory.get("healing_poultice", 0)
    mana_before = restored.party.inventory.get("mana_draught", 0)
    total_exp_before = {
        m.id: (m.level, m.current_exp) for m in restored.party.active_members
    }

    # 6. Return to Mira -> routes to turn-in dialogue, completes on close, grants rewards
    restored_dv = DialogueView(restored)
    restored_dv.start_dialogue("oakhaven_forager_hounds")
    assert restored_dv.current_tree is not None
    assert restored_dv.current_tree.id == "oakhaven_forager_hounds_turnin"

    # Advance through all turn-in nodes to close dialogue
    while restored_dv.current_node is not None:
        restored_dv._advance_node()

    assert restored_qm.is_quest_completed("bramble_hound_cull")
    assert restored.party.quest_flags.get("bramble_hound_cull_complete") is True
    assert restored.party.gold == gold_before + 200
    assert restored.party.inventory.get("healing_poultice", 0) == poultices_before + 2
    assert restored.party.inventory.get("mana_draught", 0) == mana_before + 2
    for m in restored.party.active_members:
        lvl_before, exp_before = total_exp_before[m.id]
        gained_exp = m.current_exp - exp_before + sum(
            calculate_exp_threshold(lvl) for lvl in range(lvl_before, m.level)
        )
        assert gained_exp == 250

    # 7. Talking to Mira after completion shows post-quest dialogue and grants no duplicate reward
    gold_after = restored.party.gold
    restored_dv.start_dialogue("oakhaven_forager_hounds")
    assert restored_dv.current_tree is not None
    assert restored_dv.current_tree.id == "oakhaven_forager_hounds_done"
    restored_dv._advance_node()
    assert restored.party.gold == gold_after
