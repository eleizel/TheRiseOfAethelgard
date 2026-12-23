"""Pure-domain Bounty Contracts manager and Sanctum Boss Rush Arena service."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from src.data.enemies import ENEMY_TEMPLATES, create_enemy
from src.data.story.bounty_and_arena_data import BOSS_RUSH_STAGES, BOUNTY_CONTRACTS, BountyContract
from src.entities.actor import Stats
from src.entities.enemy import Enemy

if TYPE_CHECKING:
    from src.core.session import GameSession


class BountyManager:
    """Manages inn bounty contracts, kill tracking, and reward claims."""

    @staticmethod
    def _store(session: GameSession) -> dict[str, Any]:
        raw = session.party.quest_flags.get("bounties")
        if not isinstance(raw, dict):
            raw = {"active": [], "completed": [], "progress": {}}
            session.party.quest_flags["bounties"] = raw
        raw.setdefault("active", [])
        raw.setdefault("completed", [])
        raw.setdefault("progress", {})
        return raw

    @classmethod
    def get_available_contracts(
        cls, session: GameSession, hub_id: str | None = None
    ) -> list[BountyContract]:
        store = cls._store(session)
        taken = set(store["active"]) | set(store["completed"])
        return [
            c
            for c in BOUNTY_CONTRACTS.values()
            if c.id not in taken and (hub_id is None or c.hub_id == hub_id)
        ]

    @classmethod
    def accept_contract(cls, session: GameSession, contract_id: str) -> tuple[bool, str]:
        contract = BOUNTY_CONTRACTS.get(contract_id)
        if contract is None:
            return False, "Unknown bounty contract."
        store = cls._store(session)
        if contract_id in store["completed"]:
            return False, "Bounty already completed."
        if contract_id in store["active"]:
            return False, "Bounty already active."
        store["active"].append(contract_id)
        store["progress"].setdefault(contract_id, 0)
        return True, f"Accepted bounty: {contract.title}"

    @classmethod
    def record_kills(cls, session: GameSession, enemy_ids: Iterable[str]) -> list[str]:
        store = cls._store(session)
        ready: list[str] = []
        killed = list(enemy_ids)
        for cid in store["active"]:
            contract = BOUNTY_CONTRACTS.get(cid)
            if contract is None:
                continue
            inc = sum(1 for eid in killed if eid == contract.target_enemy_id)
            if inc > 0:
                cur = int(store["progress"].get(cid, 0))
                new_val = min(contract.required_kills, cur + inc)
                store["progress"][cid] = new_val
                if new_val >= contract.required_kills:
                    ready.append(cid)
        return ready

    @classmethod
    def claim_contract(cls, session: GameSession, contract_id: str) -> tuple[bool, str]:
        contract = BOUNTY_CONTRACTS.get(contract_id)
        if contract is None:
            return False, "Unknown bounty contract."
        store = cls._store(session)
        if contract_id not in store["active"]:
            return False, "Bounty is not active."
        kills = int(store["progress"].get(contract_id, 0))
        if kills < contract.required_kills:
            return False, f"Progress: {kills}/{contract.required_kills}."

        store["active"].remove(contract_id)
        store["completed"].append(contract_id)
        session.party.gold += contract.reward_gold
        for member in session.party.active_members:
            if member.is_alive:
                member.gain_exp(contract.reward_exp)
        for item_id, qty in contract.reward_items.items():
            session.party.add_item(item_id, qty)
        session.quest_manager.on_inventory_changed(session.party)
        from src.systems.achievements import AchievementManager

        AchievementManager.evaluate_session(session)
        return True, f"Claimed {contract.title}: +{contract.reward_gold} G, +{contract.reward_exp} EXP!"


class BossRushManager:
    """Sequential Sanctum Arena Boss Rush preserving Astral Resonance between stages."""

    @staticmethod
    def _build_stage_boss(session: GameSession, stage_idx: int) -> list[Enemy]:
        template_id, _label, mult = BOSS_RUSH_STAGES[stage_idx]
        base_lvl = int(ENEMY_TEMPLATES[template_id]["level"])
        lvl = max(base_lvl, round(session.party.average_active_level))
        boss = create_enemy(template_id, f"boss_rush_{stage_idx}", level=lvl)
        boss.stats = Stats(
            max_hp=int(round(boss.stats.max_hp * mult)),
            max_mp=boss.stats.max_mp,
            attack=int(round(boss.stats.attack * mult)),
            defense=int(round(boss.stats.defense * mult)),
            magic_attack=int(round(boss.stats.magic_attack * mult)),
            magic_defense=int(round(boss.stats.magic_defense * mult)),
            speed=boss.stats.speed,
            crit_chance=boss.stats.crit_chance,
        )
        boss.current_hp = boss.stats.max_hp
        return [boss]

    @classmethod
    def start_rush(cls, session: GameSession) -> list[Enemy]:
        session.boss_rush_state = {"active": True, "stage": 0}
        return cls._build_stage_boss(session, 0)

    @classmethod
    def advance_stage(cls, session: GameSession) -> tuple[bool, list[Enemy] | None, str]:
        state = getattr(session, "boss_rush_state", None)
        if not isinstance(state, dict) or not state.get("active"):
            return False, None, "Boss Rush is not active."

        next_stage = int(state.get("stage", 0)) + 1
        if next_stage >= len(BOSS_RUSH_STAGES):
            state["active"] = False
            session.party.gold += 1500
            session.party.add_item("celestial_star_filament", 1)
            session.party.add_item("rune_starlight_ward", 1)
            session.party.quest_flags["boss_rush_cleared"] = True
            from src.systems.achievements import AchievementManager

            AchievementManager.evaluate_session(session)
            return True, None, "Sanctum Arena conquered! Earned 1500 G & Starlight Ward Rune!"

        # Partial 35% recovery between stages; Astral Resonance intentionally persists
        for m in session.party.active_members:
            if m.is_alive:
                eff = m.effective_stats
                m.heal(max(1, int(eff.max_hp * 0.35)))
                m.restore_mp(max(1, int(eff.max_mp * 0.35)))

        state["stage"] = next_stage
        _tid, label, _mult = BOSS_RUSH_STAGES[next_stage]
        return True, cls._build_stage_boss(session, next_stage), f"Advancing to {label}!"


def build_bounty_board_dialogue(session: GameSession, hub_id: str) -> Any:
    """Build dynamic Bounty Board DialogueTree for a hub inn."""
    from src.systems.dialogue.dialogue_models import DialogueChoice, DialogueNode, DialogueTree

    store = BountyManager._store(session)
    contracts = [c for c in BOUNTY_CONTRACTS.values() if c.hub_id == hub_id]
    nodes: dict[str, DialogueNode] = {}
    choices: list[DialogueChoice] = []

    for c in contracts:
        if c.id in store["completed"]:
            continue
        if c.id in store["active"]:
            kills = int(store["progress"].get(c.id, 0))
            if kills >= c.required_kills:
                nid = f"claim_{c.id}"
                choices.append(
                    DialogueChoice(
                        text=f"[CLAIM] {c.title} (+{c.reward_gold}G, +{c.reward_exp} EXP)",
                        target_node_id=nid,
                    )
                )
                nodes[nid] = DialogueNode(
                    id=nid,
                    speaker_name="Bounty Clerk",
                    speaker_id="narrator",
                    text=f"Contract '{c.title}' complete! Claiming {c.reward_gold} G and {c.reward_exp} EXP.",
                    action_trigger=f"CLAIM_BOUNTY:{c.id}",
                    next_node_id=None,
                )
            else:
                nid = f"prog_{c.id}"
                choices.append(
                    DialogueChoice(
                        text=f"[ACTIVE] {c.title} ({kills}/{c.required_kills})",
                        target_node_id=nid,
                    )
                )
                nodes[nid] = DialogueNode(
                    id=nid,
                    speaker_name="Bounty Clerk",
                    speaker_id="narrator",
                    text=f"{c.description} Progress: {kills}/{c.required_kills} defeated.",
                    next_node_id=None,
                )
        else:
            nid = f"accept_{c.id}"
            choices.append(
                DialogueChoice(
                    text=f"[ACCEPT] {c.title} ({c.required_kills}x, +{c.reward_gold}G)",
                    target_node_id=nid,
                )
            )
            nodes[nid] = DialogueNode(
                id=nid,
                speaker_name="Bounty Clerk",
                speaker_id="narrator",
                text=f"Accepted contract: {c.title}. {c.description}",
                action_trigger=f"ACCEPT_BOUNTY:{c.id}",
                next_node_id=None,
            )

    if not choices:
        nodes["board_1"] = DialogueNode(
            id="board_1",
            speaker_name="Bounty Board",
            speaker_id="narrator",
            text="All local bounty contracts have been completed.",
            next_node_id=None,
        )
        return DialogueTree(id=f"bounty_board_{hub_id}", nodes=nodes, start_node_id="board_1")

    choices.append(DialogueChoice(text="Leave board", target_node_id="board_exit"))
    nodes["board_exit"] = DialogueNode(
        id="board_exit",
        speaker_name="Bounty Board",
        speaker_id="narrator",
        text="You step away from the bounty board.",
        next_node_id=None,
    )
    nodes["board_1"] = DialogueNode(
        id="board_1",
        speaker_name="Bounty Board",
        speaker_id="narrator",
        text="Posted Bounty Contracts — select a contract to accept or claim:",
        choices=choices,
    )
    return DialogueTree(id=f"bounty_board_{hub_id}", nodes=nodes, start_node_id="board_1")


def build_boss_rush_dialogue(session: GameSession) -> Any:
    """Build Sanctum Arena Boss Rush entry dialogue."""
    from src.systems.dialogue.dialogue_models import DialogueChoice, DialogueNode, DialogueTree

    unlocked = bool(
        session.party.quest_flags.get("singularity_defeated")
        or session.quest_manager.is_quest_completed("pillars_of_the_void")
    )
    if not unlocked:
        return DialogueTree(
            id="sanctum_boss_rush_altar",
            nodes={
                "lock_1": DialogueNode(
                    id="lock_1",
                    speaker_name="Echo of the Sanctum",
                    speaker_id="narrator",
                    text="A dormant astral altar hums quietly. Defeat the Null Singularity to awaken the Sanctum Arena.",
                    next_node_id=None,
                )
            },
            start_node_id="lock_1",
        )

    nodes = {
        "rush_1": DialogueNode(
            id="rush_1",
            speaker_name="Echo of the Sanctum",
            speaker_id="narrator",
            text="The Sanctum Arena awaits: 8 consecutive Boss Echoes. Astral Resonance persists between stages.",
            choices=[
                DialogueChoice(text="Challenge the Sanctum Arena (8 Stages)", target_node_id="rush_go"),
                DialogueChoice(text="Step back", target_node_id="rush_no"),
            ],
        ),
        "rush_go": DialogueNode(
            id="rush_go",
            speaker_name="Echo of the Sanctum",
            speaker_id="narrator",
            text="Step forward, champions of Aethelgard!",
            action_trigger="START_BOSS_RUSH",
            next_node_id=None,
        ),
        "rush_no": DialogueNode(
            id="rush_no",
            speaker_name="Rowan",
            speaker_id="rowan",
            text="Let us prepare first.",
            next_node_id=None,
        ),
    }
    return DialogueTree(id="sanctum_boss_rush_altar", nodes=nodes, start_node_id="rush_1")
