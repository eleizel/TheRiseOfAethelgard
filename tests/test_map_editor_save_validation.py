import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from src.tools.map_editor import VisualMapEditor


def test_duplicate_ids_block_save_without_touching_map_json(tmp_path):
    map_dir = tmp_path / "test_map"
    map_dir.mkdir()
    map_json_path = map_dir / "map.json"
    original_content = '{ "original": true }'
    map_json_path.write_text(original_content, encoding="utf-8")

    editor = VisualMapEditor.__new__(VisualMapEditor)
    editor.maps_dir = tmp_path
    editor.map_id = "test_map"
    editor.map_data = {
        "dimensions": {"width": 128, "height": 96},
        "collisions": [
            {"id": "col_1", "x": 0, "y": 0, "w": 16, "h": 16},
            {"id": "col_1", "x": 32, "y": 0, "w": 16, "h": 16},
        ],
        "triggers": [],
        "props": [],
    }
    editor.set_status = lambda message: setattr(editor, "status_message", message)

    result = editor.save_map()

    assert result is False
    assert map_json_path.read_text(encoding="utf-8") == original_content
    assert not (map_dir / "map.json.bak").exists()
    assert editor.status_message.startswith("Save blocked:")
    assert "Duplicate ID 'col_1'" in editor.status_message


def test_map_editor_npc_prop_creation_and_rendering(tmp_path):
    import json
    from pathlib import Path

    import pygame

    from src.frontends.pygame_ce.hd2d_renderer import HD2DRenderer
    from src.systems.exploration.map_data import load_zone_map_from_json
    from src.tools.map_editor import MODE_NPC, MODE_PROP

    project_root = Path(__file__).resolve().parent.parent
    editor = VisualMapEditor.__new__(VisualMapEditor)
    editor.project_root = project_root
    editor._prop_sprite_cache = {}
    editor.available_npc_sprites = editor._discover_npc_sprites()
    editor.selected_npc_sprite_idx = 0
    editor.available_prop_sprites = editor._discover_prop_sprites()
    editor.selected_prop_sprite_idx = 0
    editor.current_mode = MODE_NPC
    editor.map_data = {"collisions": [], "triggers": [], "props": []}
    editor.selected_item = None
    editor.selected_category = None
    editor.set_status = lambda message: setattr(editor, "status_message", message)

    assert len(editor.available_npc_sprites) >= 1
    assert len(editor.available_prop_sprites) >= 1
    editor._create_new_element(120, 160, 64, 80)

    assert len(editor.map_data["props"]) == 1
    npc_dict = editor.map_data["props"][0]
    assert npc_dict["prop_type"] == "npc"
    assert npc_dict["sprite"].startswith("assets/sprites/npcs/")
    assert npc_dict["solid_rect"] == [16, 58, 32, 20]

    editor.current_mode = MODE_PROP
    editor._create_new_element(200, 160, 64, 64)
    assert len(editor.map_data["props"]) == 2
    prop_dict = editor.map_data["props"][1]
    assert prop_dict["prop_type"] == "prop"
    assert prop_dict["sprite"].startswith("assets/sprites/props/")
    field_names = [name for name, _ in editor._get_editable_fields()]
    assert {"prop_type", "sprite", "solid"}.issubset(set(field_names))

    # Verify round-trip through map_data + HD2DRenderer
    map_path = tmp_path / "map.json"
    map_path.write_text(
        json.dumps(
            {
                "id": "npc_test",
                "name": "NPC Test",
                "dimensions": {"width": 320, "height": 240},
                "props": [prop_dict],
            }
        ),
        encoding="utf-8",
    )
    tilemap = load_zone_map_from_json(map_path)
    assert len(tilemap.props) == 1
    assert tilemap.props[0].sprite == prop_dict["sprite"]

    # Verify native size helper uses actual image dimensions (e.g., 128x144 for root_goliath)
    goliath_rel = "assets/sprites/npcs/root_goliath.png"
    if (project_root / goliath_rel).exists():
        assert editor._get_prop_sprite_native_size(goliath_rel) == (128, 144)

    renderer = HD2DRenderer(view_width=320, view_height=240)
    surf = pygame.Surface((320, 240))
    renderer.draw_prop(surf, tilemap.props[0], 120, 160, 0.0)


def test_map_editor_reload_resources_button_and_discovery(tmp_path):
    import json

    import pygame

    maps_dir = tmp_path / "assets" / "maps" / "zone_a"
    maps_dir.mkdir(parents=True)
    (maps_dir / "map.json").write_text(
        json.dumps({"id": "zone_a", "name": "Zone A", "dimensions": {"width": 128, "height": 128}}),
        encoding="utf-8",
    )
    npcs_dir = tmp_path / "assets" / "sprites" / "npcs"
    props_dir = tmp_path / "assets" / "sprites" / "props"
    npcs_dir.mkdir(parents=True)
    props_dir.mkdir(parents=True)

    surf = pygame.Surface((16, 16))
    pygame.image.save(surf, str(npcs_dir / "villager.png"))

    editor = VisualMapEditor(tmp_path, "zone_a")
    assert editor.available_npc_sprites == ["assets/sprites/npcs/villager.png"]
    assert editor.available_prop_sprites == []

    # Add a new prop sprite and a new map on disk, then click Reload
    pygame.image.save(surf, str(props_dir / "barrel.png"))
    zone_b = tmp_path / "assets" / "maps" / "zone_b"
    zone_b.mkdir(parents=True)
    (zone_b / "map.json").write_text(
        json.dumps({"id": "zone_b", "name": "Zone B", "dimensions": {"width": 128, "height": 128}}),
        encoding="utf-8",
    )

    reload_rect = editor._get_sidebar_layout()["reload_rect"]
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=reload_rect.center))
    editor.handle_events()

    assert editor.available_maps == ["zone_a", "zone_b"]
    assert editor.available_prop_sprites == ["assets/sprites/props/barrel.png"]
    assert editor.status_message.startswith("Reloaded:")
