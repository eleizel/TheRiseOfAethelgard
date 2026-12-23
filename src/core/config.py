"""Build configuration and Act I Demo ('Vertical Slice') gate rules (pure domain)."""

from __future__ import annotations

import os
from typing import Final

from src.core.i18n import t_or
from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

DEMO_BUILD: bool = False

DEMO_ALLOWED_MAPS: Final[frozenset[str]] = frozenset(
    {
        "oakhaven_village",
        "oakhaven_village_main",
        "inn_interior_oakhaven",
        "shop_interior_oakhaven",
        "armory_interior_oakhaven",
        "townhall_interior_oakhaven",
        "briarwood_verge",
        "rooted_hollows",
        "amberfell_pass_south",
        "amberfell_pass_north",
    }
)


def is_demo_build() -> bool:
    """Return True when running as the Act I Vertical Slice demo build."""
    if DEMO_BUILD:
        return True
    return os.environ.get("AETHELGARD_DEMO", "").strip().lower() in ("1", "true", "yes")


def check_demo_map_gate(
    target_map_id: str,
    *,
    demo_mode: bool | None = None,
) -> tuple[bool, str | None]:
    """Return (allowed, cliffhanger_message) for a map transition."""
    active_demo = is_demo_build() if demo_mode is None else demo_mode
    if not active_demo or target_map_id in DEMO_ALLOWED_MAPS:
        return True, None
    msg = t_or(
        "demo.act1_gate_text",
        "Thank you for playing The Rise of Aethelgard — Act I Demo! "
        "Beyond Amberfell Pass lies Act II and the truth of the Astral Void. "
        "Your progress has been auto-saved to Slot 0 and transfers seamlessly to the full game.",
    )
    return False, msg


def build_demo_cliffhanger_dialogue(target_map_id: str) -> DialogueTree:
    """Build a concise cliffhanger DialogueTree when reaching the Act I Demo boundary."""
    _allowed, text = check_demo_map_gate(target_map_id, demo_mode=True)
    title = t_or("demo.act1_gate_title", "Act I Demo Complete")
    saved_note = t_or(
        "demo.act1_gate_saved",
        "Auto-saved to Slot 0. Continue your adventure in the full edition!",
    )
    return DialogueTree(
        id="demo_act1_cliffhanger",
        start_node_id="n1",
        nodes={
            "n1": DialogueNode(
                id="n1",
                speaker_id="narrator",
                speaker_name=title,
                text=text or "",
                next_node_id="n2",
            ),
            "n2": DialogueNode(
                id="n2",
                speaker_id="narrator",
                speaker_name="Aethelgard",
                text=saved_note,
                next_node_id=None,
            ),
        },
    )
