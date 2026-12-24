"""Fase 2 data integrity, import isolation, and runtime acyclic dependency graph tests."""

from __future__ import annotations

import ast
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import pytest

from src.data.abilities import ABILITY_REGISTRY
from src.data.classes import CLASS_REGISTRY
from src.data.dialogues import DIALOGUE_REGISTRY
from src.data.enemies import ENEMY_TEMPLATES
from src.data.items import ITEM_REGISTRY
from src.data.items_catalog import (
    ARMORY_ITEMS,
    CONSUMABLE_ITEMS,
    EQUIPMENT_ITEMS,
    MATERIAL_ITEMS,
    RUNE_ITEMS,
)
from src.data.quests import QUEST_REGISTRY
from src.data.skill_trees import CHARACTER_TREES
from src.data.story.sidequests_wave2_data import SIDEQUEST_W2_ITEMS
from src.data.story.sidequests_world_data import SIDEQUEST_WORLD_ITEMS
from src.systems.exploration.map_data import load_map

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = REPO_ROOT / "src"


def _is_type_checking_if(node: ast.If) -> bool:
    test = node.test
    if isinstance(test, ast.Name) and test.id == "TYPE_CHECKING":
        return True
    if isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING":
        return True
    return False


def _collect_runtime_imports(tree: ast.AST) -> set[str]:
    """Collect module-level runtime `src.*` imports, skipping `if TYPE_CHECKING:` blocks."""
    imports: set[str] = set()

    def _visit(node: ast.AST) -> None:
        if isinstance(node, ast.If) and _is_type_checking_if(node):
            for stmt in node.orelse:
                _visit(stmt)
            return
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Skip lazy local imports inside functions when analyzing module-load cycles
            return
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("src."):
                    imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("src."):
            imports.add(node.module)
        for child in ast.iter_child_nodes(node):
            _visit(child)

    _visit(tree)
    return imports


def test_no_runtime_import_cycles_in_src() -> None:
    """Verify the entire src/ module-load import graph has zero runtime cycles (SCCs > 1)."""
    py_files = sorted(SRC_ROOT.rglob("*.py"))
    edges: dict[str, set[str]] = defaultdict(set)
    all_nodes: set[str] = set()

    for py_path in py_files:
        rel = py_path.relative_to(REPO_ROOT).as_posix()
        mod = rel[:-3].replace("/", ".")
        if mod.endswith(".__init__"):
            mod = mod[:-9]
        all_nodes.add(mod)
        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=rel)
        for target in _collect_runtime_imports(tree):
            if target != mod:
                edges[mod].add(target)
                all_nodes.add(target)

    # Tarjan's strongly connected components algorithm
    index_counter = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indices: dict[str, int] = {}
    lowlinks: dict[str, int] = {}
    cycles: list[list[str]] = []

    def strongconnect(v: str) -> None:
        nonlocal index_counter
        indices[v] = lowlinks[v] = index_counter
        index_counter += 1
        stack.append(v)
        on_stack.add(v)
        for w in edges.get(v, ()):
            if w not in indices:
                strongconnect(w)
                lowlinks[v] = min(lowlinks[v], lowlinks[w])
            elif w in on_stack:
                lowlinks[v] = min(lowlinks[v], indices[w])
        if lowlinks[v] == indices[v]:
            comp: list[str] = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                cycles.append(sorted(comp))

    for node in sorted(all_nodes):
        if node not in indices:
            strongconnect(node)

    assert not cycles, f"Runtime import cycles detected in src/: {cycles}"


@pytest.mark.parametrize(
    "module_name",
    [
        "src.data.abilities",
        "src.data.characters",
        "src.data.classes",
        "src.data.dialogues",
        "src.data.enemies",
        "src.data.items",
        "src.data.items_catalog",
        "src.data.quests",
        "src.data.skill_trees",
        "src.data.story.act1_data",
        "src.data.story.amberfell_lore_data",
        "src.data.story.oakhaven_lore_data",
        "src.data.story.sidequests_wave2_data",
        "src.data.story.sidequests_world_data",
    ],
)
def test_data_modules_import_cleanly_in_isolation(module_name: str) -> None:
    """Every src.data module must import cleanly in a fresh Python interpreter."""
    result = subprocess.run(
        [sys.executable, "-c", f"import {module_name}"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"Isolated import failed for {module_name}:\n{result.stderr}"


def test_item_catalog_categories_have_unique_ids_and_matching_keys() -> None:
    """Category submodules + sidequest items merge into ITEM_REGISTRY with zero key collisions."""
    parts = [
        CONSUMABLE_ITEMS,
        EQUIPMENT_ITEMS,
        ARMORY_ITEMS,
        MATERIAL_ITEMS,
        RUNE_ITEMS,
        SIDEQUEST_W2_ITEMS,
        SIDEQUEST_WORLD_ITEMS,
    ]
    seen: set[str] = set()
    for part in parts:
        for key, item_def in part.items():
            assert key not in seen, f"Duplicate item id across item catalogs: '{key}'"
            assert item_def.id == key, f"Item key '{key}' does not match item_def.id '{item_def.id}'"
            seen.add(key)

    assert set(ITEM_REGISTRY.keys()) == seen
    assert len(ITEM_REGISTRY) >= 160


def test_cross_registry_referential_integrity() -> None:
    """Validate 100% cross-references across enemies, classes, skill trees, quests, dialogues, and maps."""
    # 1. Enemy abilities and loot drops
    for enemy_id, tmpl in ENEMY_TEMPLATES.items():
        for ab_id in tmpl["abilities"]:
            assert ab_id in ABILITY_REGISTRY, f"Enemy '{enemy_id}' references unknown ability '{ab_id}'"
        for item_id, _chance in tmpl.get("loot_drops", []):
            assert item_id in ITEM_REGISTRY, f"Enemy '{enemy_id}' drops unknown item '{item_id}'"

    # 2. Class starting abilities
    for class_id, class_def in CLASS_REGISTRY.items():
        for ab_id in class_def.starting_abilities:
            assert ab_id in ABILITY_REGISTRY, f"Class '{class_id}' references unknown ability '{ab_id}'"

    # 3. Skill tree unlocked abilities
    for char_id, nodes in CHARACTER_TREES.items():
        for node_id, node in nodes.items():
            if node.unlocked_ability_id:
                assert node.unlocked_ability_id in ABILITY_REGISTRY, (
                    f"Skill node '{char_id}.{node_id}' unlocks unknown ability '{node.unlocked_ability_id}'"
                )

    # 4. Quest rewards & prerequisites
    for quest_id, quest_def in QUEST_REGISTRY.items():
        assert quest_def.id == quest_id
        for prereq in quest_def.prereq_quests:
            assert prereq in QUEST_REGISTRY, f"Quest '{quest_id}' requires unknown prereq '{prereq}'"
        for item_id in quest_def.reward.items:
            assert item_id in ITEM_REGISTRY, f"Quest '{quest_id}' rewards unknown item '{item_id}'"

    # 5. All maps -> dialogues and target maps
    maps_dir = REPO_ROOT / "assets" / "maps"
    valid_map_ids = {p.name for p in maps_dir.iterdir() if p.is_dir()}
    for map_id in sorted(valid_map_ids):
        tm = load_map(map_id)
        for trig in tm.triggers:
            if trig.dialogue_id:
                assert trig.dialogue_id in DIALOGUE_REGISTRY, (
                    f"Map '{map_id}' trigger '{trig.id}' references unknown dialogue '{trig.dialogue_id}'"
                )
            if trig.locked_dialogue_id:
                assert trig.locked_dialogue_id in DIALOGUE_REGISTRY, (
                    f"Map '{map_id}' trigger '{trig.id}' references unknown locked dialogue '{trig.locked_dialogue_id}'"
                )
            if trig.target_map_id:
                assert trig.target_map_id in valid_map_ids, (
                    f"Map '{map_id}' trigger '{trig.id}' targets unknown map '{trig.target_map_id}'"
                )

    # 6. Dialogue parameterized action triggers
    for dlg_id, tree in DIALOGUE_REGISTRY.items():
        assert tree.start_node_id in tree.nodes
        for node_id, node in tree.nodes.items():
            trig = node.action_trigger
            if not trig:
                continue
            if trig.startswith("START_QUEST:"):
                qid = trig.split(":", 1)[1].strip()
                assert qid in QUEST_REGISTRY, f"Dialogue '{dlg_id}.{node_id}' starts unknown quest '{qid}'"
            elif trig.startswith("GIVE_ITEM:"):
                iid = trig.split(":")[1].strip()
                assert iid in ITEM_REGISTRY, f"Dialogue '{dlg_id}.{node_id}' gives unknown item '{iid}'"
            elif trig.startswith("ENTER_MAP:"):
                parts = trig.split(":")
                if len(parts) == 4:
                    assert parts[1] in valid_map_ids, (
                        f"Dialogue '{dlg_id}.{node_id}' enters unknown map '{parts[1]}'"
                    )
            elif trig.startswith("START_COMBAT:"):
                parts = trig.split(":")
                boss_id = parts[1].strip()
                assert boss_id in ENEMY_TEMPLATES, (
                    f"Dialogue '{dlg_id}.{node_id}' spawns unknown boss '{boss_id}'"
                )
                if len(parts) > 2:
                    for add_id in (a.strip() for a in parts[2].split(",") if a.strip()):
                        assert add_id in ENEMY_TEMPLATES, (
                            f"Dialogue '{dlg_id}.{node_id}' spawns unknown add '{add_id}'"
                        )
