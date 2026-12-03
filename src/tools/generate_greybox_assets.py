"""Non-destructive greybox asset generator for playable campaign whiteboxing.

Generates strictly sized placeholder backgrounds, map.json descriptors, collision overlays,
color-coded props, combat backgrounds, and normalized enemy sprites from `enemies/bck/`.
Existing files are NEVER overwritten unless `--force` is passed.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
MAPS_DIR = PROJECT_ROOT / "assets" / "maps"
PROPS_DIR = PROJECT_ROOT / "assets" / "sprites" / "props"
COMBAT_BG_DIR = PROJECT_ROOT / "assets" / "backgrounds" / "combat"
ENEMIES_DIR = PROJECT_ROOT / "assets" / "sprites" / "enemies"
ENEMIES_BCK_DIR = ENEMIES_DIR / "bck"
SPRITES_DIR = PROJECT_ROOT / "assets" / "sprites"
PORTRAITS_DIR = PROJECT_ROOT / "assets" / "portraits"

PROP_COLORS: dict[str, tuple[int, int, int, int]] = {
    "npc": (59, 130, 246, 235),       # Blue: NPCs
    "puzzle": (245, 158, 11, 235),    # Amber: Interactables / Puzzles / Shrines
    "boss": (239, 68, 68, 235),       # Red: Bosses / Hostile barricades
    "gate": (34, 197, 94, 235),       # Green: Doors / Gates
    "decor": (124, 111, 147, 235),    # Muted purple: Solid props
}


@dataclass(frozen=True)
class PropSpec:
    id: str
    filename: str
    category: str
    x: int
    y: int
    w: int
    h: int
    label: str
    solid: bool = True
    use_existing_npc: str | None = None
    light_rgb: tuple[int, int, int] | None = None


@dataclass(frozen=True)
class TriggerSpec:
    id: str
    trigger_type: str
    x: int
    y: int
    w: int
    h: int
    target_map_id: str | None = None
    target_x: float | None = None
    target_y: float | None = None
    dialogue_id: str | None = None
    required_flag: str | None = None
    locked_dialogue_id: str | None = None
    arrow_label: str = ""


@dataclass(frozen=True)
class MapGreyboxSpec:
    map_id: str
    name: str
    act: int
    width: int
    height: int
    ambient_light: tuple[int, int, int]
    ambient_particles: str
    combat_bg_tint: tuple[int, int, int] | None = None
    paths: tuple[tuple[int, int, int, int], ...] = ()
    collisions: tuple[tuple[str, int, int, int, int], ...] = ()
    props: tuple[PropSpec, ...] = ()
    triggers: tuple[TriggerSpec, ...] = ()
    notes: str = ""


def _should_write(path: Path, force: bool) -> bool:
    return force or not path.exists()


def _save_prop_placeholder(spec: PropSpec, force: bool) -> str:
    if spec.use_existing_npc:
        return f"assets/sprites/npcs/{spec.use_existing_npc}"
    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    out = PROPS_DIR / spec.filename
    if _should_write(out, force):
        img = Image.new("RGBA", (spec.w, spec.h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        fill = PROP_COLORS.get(spec.category, PROP_COLORS["decor"])
        draw.rectangle([1, 1, spec.w - 2, spec.h - 2], fill=fill, outline=(24, 24, 32, 255), width=2)
        draw.text((4, 4), f"{spec.label}\n{spec.w}x{spec.h}", fill=(255, 255, 255, 255))
        img.save(out)
    return f"assets/sprites/props/{spec.filename}"


def _draw_greybox_map_background(spec: MapGreyboxSpec, out_path: Path, force: bool) -> None:
    if not _should_write(out_path, force):
        return
    img = Image.new("RGBA", (spec.width, spec.height), (58, 63, 75, 255))
    draw = ImageDraw.Draw(img)

    # Screen grid (640x360 chunks)
    for gx in range(640, spec.width, 640):
        for gy in range(0, spec.height, 16):
            draw.line([(gx, gy), (gx, min(gy + 8, spec.height))], fill=(92, 100, 118, 255), width=2)
    for gy in range(360, spec.height, 360):
        for gx in range(0, spec.width, 16):
            draw.line([(gx, gy), (min(gx + 8, spec.width), gy)], fill=(92, 100, 118, 255), width=2)

    # Walkable main paths
    for px, py, pw, ph in spec.paths:
        draw.rectangle([px, py, px + pw, py + ph], fill=(99, 106, 122, 255), outline=(120, 128, 145, 255), width=2)

    # Solid obstacles / walls
    for _, cx, cy, cw, ch in spec.collisions:
        draw.rectangle([cx, cy, cx + cw, cy + ch], fill=(32, 36, 44, 255), outline=(20, 22, 28, 255), width=2)

    # Trigger markers & destination arrows
    for trig in spec.triggers:
        color = (34, 197, 94, 150) if trig.trigger_type == "transition" else (245, 158, 11, 140)
        outline = (34, 197, 94, 255) if trig.trigger_type == "transition" else (245, 158, 11, 255)
        draw.rectangle([trig.x, trig.y, trig.x + trig.w, trig.y + trig.h], fill=color, outline=outline, width=2)
        lbl = trig.arrow_label or trig.target_map_id or trig.dialogue_id or trig.id
        draw.text((trig.x + 4, trig.y + 4), lbl[:24], fill=(255, 255, 255, 255))

    # Top title banner
    draw.rectangle([8, 8, min(spec.width - 8, 460), 46], fill=(24, 27, 34, 220), outline=(212, 175, 55, 255), width=1)
    draw.text((16, 14), f"[GREYBOX] {spec.name} ({spec.map_id}) {spec.width}x{spec.height}", fill=(240, 232, 210, 255))
    img.save(out_path)


def _draw_collision_overlay(spec: MapGreyboxSpec, out_path: Path, force: bool) -> None:
    if not _should_write(out_path, force):
        return
    img = Image.new("RGBA", (spec.width, spec.height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for _, cx, cy, cw, ch in spec.collisions:
        draw.rectangle([cx, cy, cx + cw, cy + ch], fill=(220, 50, 50, 110), outline=(255, 80, 80, 220), width=1)
    img.save(out_path)


def _write_map_json(spec: MapGreyboxSpec, out_path: Path, force: bool) -> None:
    if not _should_write(out_path, force):
        return
    props_json: list[dict[str, Any]] = []
    for p in spec.props:
        sprite_path = _save_prop_placeholder(p, force=force)
        entry: dict[str, Any] = {
            "id": p.id,
            "prop_type": "npc" if p.category == "npc" else "prop",
            "x": p.x,
            "y": p.y,
            "width": p.w,
            "height": p.h,
            "sprite": sprite_path,
        }
        if p.solid:
            entry["solid_rect"] = [4, max(8, p.h - 22), max(12, p.w - 8), min(20, max(10, p.h // 3))]
        if p.light_rgb is not None:
            entry["light"] = {
                "x": p.x + p.w // 2,
                "y": p.y + p.h // 2,
                "radius": 95,
                "color": list(p.light_rgb),
                "intensity": 1.0,
                "flicker": True,
            }
        props_json.append(entry)

    triggers_json: list[dict[str, Any]] = []
    for t in spec.triggers:
        t_entry: dict[str, Any] = {
            "id": t.id,
            "trigger_type": t.trigger_type,
            "x": t.x,
            "y": t.y,
            "width": t.w,
            "height": t.h,
        }
        if t.target_map_id is not None:
            t_entry["target_map_id"] = t.target_map_id
        if t.target_x is not None:
            t_entry["target_x"] = t.target_x
        if t.target_y is not None:
            t_entry["target_y"] = t.target_y
        if t.dialogue_id is not None:
            t_entry["dialogue_id"] = t.dialogue_id
        if t.required_flag is not None:
            t_entry["required_flag"] = t.required_flag
        if t.locked_dialogue_id is not None:
            t_entry["locked_dialogue_id"] = t.locked_dialogue_id
        triggers_json.append(t_entry)

    payload = {
        "id": spec.map_id,
        "name": spec.name,
        "dimensions": {"width": spec.width, "height": spec.height},
        "tile_size": 32,
        "background": {
            "type": "single_composite",
            "image": f"assets/maps/{spec.map_id}/background.png",
        },
        "atmosphere": {
            "ambient_light": list(spec.ambient_light),
            "ambient_particles": spec.ambient_particles,
            "particle_count": 20,
        },
        "collisions": [
            {"id": cid, "x": cx, "y": cy, "w": cw, "h": ch}
            for cid, cx, cy, cw, ch in spec.collisions
        ],
        "props": props_json,
        "triggers": triggers_json,
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _draw_combat_bg_placeholder(spec: MapGreyboxSpec, force: bool) -> None:
    if spec.combat_bg_tint is None:
        return
    folder = COMBAT_BG_DIR / spec.map_id
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / "combat_background_01.png"
    if not _should_write(out, force):
        return
    w, h = 1280, 720
    r, g, b = spec.combat_bg_tint
    img = Image.new("RGB", (w, h), (r, g, b))
    draw = ImageDraw.Draw(img)
    # Sky / upper banner safe band
    draw.rectangle([0, 0, w, 300], fill=(max(10, r - 20), max(10, g - 20), max(10, b - 15)))
    # Ground plane
    draw.rectangle([0, 300, w, h], fill=(min(255, r + 18), min(255, g + 16), min(255, b + 12)))
    draw.line([(0, 300), (w, 300)], fill=(212, 175, 55), width=2)
    # Enemy & party staging guides
    draw.rectangle([140, 350, 480, 520], outline=(239, 68, 68), width=2)
    draw.text((150, 358), "ENEMY ZONE", fill=(255, 180, 180))
    draw.rectangle([780, 340, 1140, 510], outline=(59, 130, 246), width=2)
    draw.text((790, 348), "PARTY ZONE", fill=(180, 210, 255))
    draw.text((20, 680), f"COMBAT BG GREYBOX: {spec.name} ({spec.map_id})", fill=(230, 230, 230))
    img.save(out)


def promote_npc_as_enemy(
    npc_filename: str,
    dest: Path,
    canvas_size: tuple[int, int] = (80, 80),
    force: bool = False,
) -> None:
    """Flip a left-facing NPC sprite horizontally to face right on an enemy canvas."""
    if dest.exists() and not force:
        return
    src_path = SPRITES_DIR / "npcs" / npc_filename
    if not src_path.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_path) as raw:
        flipped = raw.convert("RGBA").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    cw, ch = canvas_size
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox = (cw - flipped.width) // 2
    oy = ch - flipped.height
    canvas.paste(flipped, (ox, oy), flipped)
    canvas.save(dest)


def normalize_bck_enemy_sprite(src_name: str, target_name: str, size: tuple[int, int], force: bool) -> None:
    src = ENEMIES_BCK_DIR / src_name
    dst = ENEMIES_DIR / target_name
    if not src.exists() or not _should_write(dst, force):
        return
    ENEMIES_DIR.mkdir(parents=True, exist_ok=True)
    raw = Image.open(src).convert("RGBA")
    bbox = raw.getbbox()
    if bbox:
        raw = raw.crop(bbox)
    tw, th = size
    scale = min((tw - 4) / raw.width, (th - 4) / raw.height)
    nw = max(1, int(round(raw.width * scale)))
    nh = max(1, int(round(raw.height * scale)))
    resized = raw.resize((nw, nh), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ox = (tw - nw) // 2
    oy = th - nh - 2
    canvas.paste(resized, (ox, oy), resized)
    canvas.save(dst)


def create_character_or_enemy_placeholder(
    path: Path,
    size: tuple[int, int],
    label: str,
    fill: tuple[int, int, int, int],
    force: bool,
) -> None:
    if not _should_write(path, force):
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([4, 4, w - 5, h - 5], fill=fill, outline=(212, 175, 55, 255), width=2)
    draw.text((8, max(8, h // 3)), f"{label}\n{w}x{h}", fill=(255, 255, 255, 255))
    img.save(path)


ACT1_MAP_SPECS: tuple[MapGreyboxSpec, ...] = (
    MapGreyboxSpec(
        map_id="townhall_interior_oakhaven",
        name="Oakhaven Town Hall",
        act=1,
        width=640,
        height=360,
        ambient_light=(195, 175, 150),
        ambient_particles="dust",
        paths=((250, 90, 140, 260), (140, 130, 360, 130)),
        collisions=(
            ("wall_n", 0, 0, 640, 48),
            ("wall_w", 0, 0, 32, 360),
            ("wall_e", 608, 0, 32, 360),
            ("wall_sw", 0, 324, 270, 36),
            ("wall_se", 370, 324, 270, 36),
        ),
        props=(
            PropSpec("hearth_fireplace", "hearth_fireplace.png", "decor", 288, 44, 64, 64, "HEARTH", light_rgb=(255, 190, 110)),
            PropSpec("banner_left", "sunwarden_banner_torn.png", "decor", 160, 46, 32, 64, "BANNER"),
            PropSpec("council_table", "council_map_table.png", "puzzle", 272, 160, 96, 64, "WAR MAP"),
            PropSpec("npc_elder_tomas", "elder_tomas_hall.png", "npc", 210, 145, 64, 80, "ELDER TOMAS", use_existing_npc="ciudadano_05_anciano_pipa.png"),
            PropSpec("npc_corin", "corin_courier.png", "npc", 372, 145, 64, 80, "CORIN", use_existing_npc="guardia_05_explorador_encapuchado.png"),
        ),
        triggers=(
            TriggerSpec("exit_townhall", "transition", 272, 330, 96, 30, target_map_id="oakhaven_village_main", target_x=570, target_y=210, arrow_label="EXIT -> OAKHAVEN"),
            TriggerSpec("talk_war_council", "dialogue", 200, 125, 240, 125, dialogue_id="townhall_war_council", arrow_label="WAR COUNCIL"),
        ),
    ),
    MapGreyboxSpec(
        map_id="amberfell_pass_south",
        name="Amberfell Pass South",
        act=1,
        width=1280,
        height=720,
        ambient_light=(165, 170, 195),
        ambient_particles="leaves",
        combat_bg_tint=(68, 72, 84),
        paths=((660, 540, 520, 110), (640, 260, 140, 340), (160, 200, 620, 120)),
        collisions=(
            ("cliff_ne", 800, 0, 480, 420),
            ("cliff_sw", 0, 340, 620, 380),
            ("cliff_nw", 0, 0, 120, 180),
            ("cliff_n", 260, 0, 1020, 140),
        ),
        props=(
            PropSpec("refugee_npc", "refugee_pass.png", "npc", 976, 510, 64, 80, "TRAVELER", use_existing_npc="ciudadano_08_hombre_viajero.png"),
            PropSpec("decree_notice", "royal_decree_notice.png", "puzzle", 688, 360, 32, 48, "DECREE"),
            PropSpec("brazier_1", "camp_brazier.png", "decor", 348, 170, 32, 48, "BRAZIER", light_rgb=(255, 180, 95)),
            PropSpec("barricade_1", "council_barricade.png", "boss", 229, 190, 96, 48, "BARRICADE"),
            PropSpec("captain_varrick_npc", "captain_varrick_npc.png", "npc", 235, 245, 64, 80, "VARRICK", use_existing_npc="guardia_09_capitan_real.png"),
        ),
        triggers=(
            TriggerSpec("exit_back_oakhaven", "transition", 1232, 540, 48, 120, target_map_id="oakhaven_village_main", target_x=56, target_y=340, arrow_label="OAKHAVEN MAIN ->"),
            TriggerSpec("talk_pass_refugee", "dialogue", 961, 500, 94, 100, dialogue_id="pass_refugee_warning", arrow_label="TRAVELER"),
            TriggerSpec("read_royal_decree", "dialogue", 671, 350, 64, 70, dialogue_id="royal_decree_sign", arrow_label="DECREE"),
            TriggerSpec("talk_varrick_boss", "dialogue", 220, 225, 130, 125, dialogue_id="varrick_boss_encounter", arrow_label="BOSS: VARRICK"),
            TriggerSpec(
                "exit_to_pass_north",
                "transition",
                0,
                195,
                60,
                130,
                target_map_id="amberfell_pass_north",
                target_x=1180,
                target_y=180,
                required_flag="varrick_defeated",
                locked_dialogue_id="amberfell_bridge_locked",
                arrow_label="<- PASS NORTH",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="amberfell_pass_north",
        name="Valley Overlook",
        act=1,
        width=1280,
        height=360,
        ambient_light=(215, 190, 175),
        ambient_particles="dust",
        paths=((40, 145, 1200, 90),),
        collisions=(
            ("ridge_n", 0, 0, 1280, 90),
            ("cliff_s", 0, 265, 1280, 95),
        ),
        props=(
            PropSpec("broken_shrine", "broken_sunwarden_shrine.png", "puzzle", 600, 100, 64, 80, "SHRINE", light_rgb=(255, 220, 145)),
            PropSpec("milepost_east", "milepost_amberfell.png", "puzzle", 268, 120, 32, 48, "MILEPOST"),
        ),
        triggers=(
            TriggerSpec("exit_back_pass_south", "transition", 1240, 140, 40, 100, target_map_id="amberfell_pass_south", target_x=110, target_y=260, arrow_label="PASS SOUTH ->"),
            TriggerSpec("shrine_overlook_dlg", "dialogue", 580, 95, 104, 110, dialogue_id="amberfell_overlook_scene", arrow_label="CAMP SCENE"),
            TriggerSpec("milepost_dlg", "dialogue", 253, 115, 64, 70, dialogue_id="amberfell_milepost_sign", arrow_label="MILEPOST"),
            TriggerSpec(
                "exit_to_amberfell",
                "transition",
                0,
                140,
                40,
                100,
                target_map_id="amberfell_town",
                target_x=1180,
                target_y=360,
                required_flag="amberfell_route_open",
                locked_dialogue_id="overlook_west_locked",
                arrow_label="<- AMBERFELL",
            ),
        ),
    ),
)

ACT2_MAP_SPECS: tuple[MapGreyboxSpec, ...] = (
    MapGreyboxSpec(
        map_id="amberfell_town",
        name="Amberfell Frontier Town",
        act=2,
        width=1280,
        height=720,
        ambient_light=(220, 210, 200),
        ambient_particles="dust",
        paths=((140, 310, 1120, 100), (580, 30, 120, 670)),
        collisions=(
            ("wall_nw", 0, 0, 560, 290),
            ("wall_ne", 720, 0, 560, 290),
            ("wall_sw", 0, 430, 560, 290),
            ("wall_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("amberfell_board", "amberfell_notice_board.png", "puzzle", 740, 235, 48, 64, "NOTICE"),
            PropSpec("amberfell_alaric", "alaric_guard_captain.png", "npc", 520, 220, 64, 80, "ALARIC", use_existing_npc="guardia_03_caballero_real.png"),
            PropSpec("amberfell_merchant", "amberfell_merchant.png", "npc", 400, 435, 64, 80, "MERCHANT", use_existing_npc="npc_10_mercader.png"),
            PropSpec("amberfell_jack", "jack_amberfell_npc.png", "npc", 730, 440, 64, 80, "JACK", use_existing_npc="guardia_08_explorador_del_bosque.png"),
            PropSpec("amberfell_inn_facade", "hunter_supply_cart.png", "gate", 240, 220, 80, 64, "INN DOOR"),
        ),
        triggers=(
            TriggerSpec("exit_to_overlook", "transition", 1232, 310, 48, 100, target_map_id="amberfell_pass_north", target_x=96, target_y=180, arrow_label="OVERLOOK ->"),
            TriggerSpec("enter_amberfell_inn", "transition", 240, 275, 80, 35, target_map_id="amberfell_inn_interior", target_x=320, target_y=295, arrow_label="INN DOOR"),
            TriggerSpec("talk_alaric", "dialogue", 500, 215, 100, 100, dialogue_id="amberfell_guard_captain", arrow_label="ALARIC"),
            TriggerSpec("read_amberfell_board", "dialogue", 725, 230, 80, 80, dialogue_id="amberfell_notice_board_dlg", arrow_label="NOTICES"),
            TriggerSpec("talk_jack_amberfell", "dialogue", 705, 430, 110, 100, dialogue_id="jack_amberfell_intro", arrow_label="JACK"),
            TriggerSpec(
                "exit_to_greywood",
                "transition",
                580,
                672,
                120,
                48,
                target_map_id="greywood_mire_west",
                target_x=640,
                target_y=90,
                required_flag="jack_greywood_unlocked",
                locked_dialogue_id="amberfell_east_locked",
                arrow_label="v GREYWOOD",
            ),
            TriggerSpec(
                "exit_to_lyceum",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="lyceum_courtyard",
                target_x=640,
                target_y=630,
                required_flag="mq5_complete",
                locked_dialogue_id="amberfell_north_locked",
                arrow_label="^ LYCEUM",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="amberfell_inn_interior",
        name="Golden Stag Inn",
        act=2,
        width=640,
        height=360,
        ambient_light=(205, 175, 140),
        ambient_particles="dust",
        paths=((240, 100, 160, 250), (120, 140, 400, 120)),
        collisions=(
            ("wall_n", 0, 0, 640, 48),
            ("wall_w", 0, 0, 32, 360),
            ("wall_e", 608, 0, 32, 360),
            ("wall_sw", 0, 324, 260, 36),
            ("wall_se", 380, 324, 260, 36),
        ),
        props=(
            PropSpec("inn_bar", "tavern_bar_counter.png", "decor", 256, 56, 128, 48, "BAR", light_rgb=(255, 195, 115)),
            PropSpec("inn_greta", "greta_innkeeper.png", "npc", 200, 125, 64, 80, "GRETA", use_existing_npc="npc_02_posadera.png"),
            PropSpec("inn_toren", "toren_hunter.png", "npc", 410, 140, 64, 80, "TOREN", use_existing_npc="guardia_08_explorador_del_bosque.png"),
        ),
        triggers=(
            TriggerSpec("exit_amberfell_inn", "transition", 265, 325, 110, 35, target_map_id="amberfell_town", target_x=280, target_y=330, arrow_label="EXIT -> AMBERFELL"),
            TriggerSpec("talk_greta_inn", "dialogue", 185, 120, 100, 95, dialogue_id="amberfell_inn_host", arrow_label="INNKEEPER"),
            TriggerSpec("talk_toren_inn", "dialogue", 395, 130, 95, 95, dialogue_id="amberfell_wounded_hunter", arrow_label="HUNTER"),
        ),
    ),
    MapGreyboxSpec(
        map_id="greywood_mire_west",
        name="Greywood Mire West",
        act=2,
        width=1280,
        height=720,
        ambient_light=(115, 130, 145),
        ambient_particles="spores",
        combat_bg_tint=(48, 62, 68),
        paths=((580, 30, 120, 380), (580, 310, 660, 110)),
        collisions=(
            ("mire_nw", 0, 0, 560, 290),
            ("mire_ne", 720, 0, 560, 290),
            ("mire_s", 0, 440, 1280, 280),
        ),
        props=(
            PropSpec("snare_prop", "hunter_snare_prop.png", "puzzle", 660, 340, 32, 32, "SNARE"),
            PropSpec("mire_shrooms", "bioluminescent_mushroom_cluster.png", "decor", 920, 260, 48, 48, "SPORES", light_rgb=(120, 220, 190)),
        ),
        triggers=(
            TriggerSpec("exit_back_amberfell", "transition", 580, 0, 120, 48, target_map_id="amberfell_town", target_x=640, target_y=630, arrow_label="^ AMBERFELL"),
            TriggerSpec("inspect_snare", "dialogue", 640, 325, 72, 72, dialogue_id="greywood_snare_inspect", arrow_label="TRACKS"),
            TriggerSpec("exit_to_spore_hollow", "transition", 1232, 310, 48, 110, target_map_id="greywood_spore_hollow", target_x=96, target_y=360, arrow_label="CLEARING ->"),
        ),
    ),
    MapGreyboxSpec(
        map_id="greywood_spore_hollow",
        name="Spore Clearing",
        act=2,
        width=1280,
        height=720,
        ambient_light=(100, 95, 140),
        ambient_particles="spores",
        combat_bg_tint=(62, 52, 88),
        paths=((40, 310, 980, 110), (680, 180, 300, 340)),
        collisions=(
            ("bog_n", 0, 0, 1280, 160),
            ("bog_s", 0, 540, 1280, 180),
            ("bog_e", 1040, 0, 240, 720),
        ),
        props=(
            PropSpec("seeding_spire", "seeding_spore_spire.png", "boss", 760, 190, 96, 144, "SPIRE", light_rgb=(190, 90, 230)),
            PropSpec("vine_cages", "vine_cage_prisoners.png", "puzzle", 890, 320, 64, 64, "HUNTERS"),
        ),
        triggers=(
            TriggerSpec("exit_back_greywood_west", "transition", 0, 310, 48, 110, target_map_id="greywood_mire_west", target_x=1180, target_y=360, arrow_label="<- MIRE WEST"),
            TriggerSpec("talk_greywood_boss", "dialogue", 730, 230, 150, 130, dialogue_id="greywood_boss_encounter", arrow_label="BOSS: ABOMINATION"),
            TriggerSpec("talk_rescued_hunters", "dialogue", 870, 305, 100, 95, dialogue_id="jack_join_dialogue", arrow_label="RESCUE JACK"),
        ),
    ),
    MapGreyboxSpec(
        map_id="lyceum_courtyard",
        name="Lyceum Courtyard",
        act=2,
        width=1280,
        height=720,
        ambient_light=(215, 225, 245),
        ambient_particles="dust",
        paths=((570, 40, 140, 640), (220, 300, 1020, 120)),
        collisions=(
            ("marble_nw", 0, 0, 550, 280),
            ("marble_ne", 730, 0, 550, 280),
            ("marble_sw", 0, 440, 550, 280),
            ("marble_se", 730, 440, 550, 280),
        ),
        props=(
            PropSpec("lyceum_obelisk", "arcane_obelisk.png", "decor", 480, 210, 48, 96, "OBELISK", light_rgb=(110, 185, 255)),
            PropSpec("lyceum_vespera", "dean_vespera.png", "npc", 510, 320, 64, 80, "VESPERA", use_existing_npc="mago_05_maga_sacerdotisa.png"),
            PropSpec("sealed_door", "sealed_archive_door.png", "gate", 608, 46, 64, 80, "ARCHIVE"),
        ),
        triggers=(
            TriggerSpec("exit_back_amberfell_n", "transition", 570, 672, 140, 48, target_map_id="amberfell_town", target_x=640, target_y=90, arrow_label="v AMBERFELL"),
            TriggerSpec("talk_dean_vespera", "dialogue", 495, 305, 100, 100, dialogue_id="lyceum_archmage_briefing", arrow_label="DEAN VESPERA"),
            TriggerSpec(
                "enter_sealed_wing",
                "transition",
                580,
                0,
                120,
                56,
                target_map_id="lyceum_sealed_wing",
                target_x=640,
                target_y=630,
                required_flag="lyceum_seal_key",
                locked_dialogue_id="lyceum_archive_locked",
                arrow_label="^ SEALED WING",
            ),
            TriggerSpec(
                "exit_to_whitebridge",
                "transition",
                1232,
                300,
                48,
                120,
                target_map_id="whitebridge_hamlet",
                target_x=96,
                target_y=360,
                required_flag="lyceum_whitebridge_unlocked",
                locked_dialogue_id="lyceum_east_locked",
                arrow_label="WHITEBRIDGE ->",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="lyceum_sealed_wing",
        name="Lyceum Sealed Wing",
        act=2,
        width=1280,
        height=720,
        ambient_light=(120, 115, 160),
        ambient_particles="dust",
        combat_bg_tint=(48, 46, 76),
        paths=((580, 40, 120, 640), (160, 310, 960, 100)),
        collisions=(
            ("shelf_nw", 0, 0, 560, 290),
            ("shelf_ne", 720, 0, 560, 290),
            ("shelf_sw", 0, 430, 560, 290),
            ("shelf_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("lectern_1", "arcane_lectern.png", "puzzle", 210, 315, 32, 48, "RUNE 1", light_rgb=(110, 185, 255)),
            PropSpec("lectern_2", "arcane_lectern.png", "puzzle", 624, 240, 32, 48, "RUNE 2", light_rgb=(110, 185, 255)),
            PropSpec("lectern_3", "arcane_lectern.png", "puzzle", 1040, 315, 32, 48, "RUNE 3", light_rgb=(110, 185, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_lyceum_court", "transition", 580, 672, 120, 48, target_map_id="lyceum_courtyard", target_x=640, target_y=90, arrow_label="v COURTYARD"),
            TriggerSpec("dlg_lectern_1", "dialogue", 195, 305, 64, 70, dialogue_id="lyceum_lectern_1_dlg", arrow_label="LECTERN 1"),
            TriggerSpec("dlg_lectern_2", "dialogue", 608, 230, 64, 70, dialogue_id="lyceum_lectern_2_dlg", arrow_label="LECTERN 2"),
            TriggerSpec("dlg_lectern_3", "dialogue", 1025, 305, 64, 70, dialogue_id="lyceum_lectern_3_dlg", arrow_label="LECTERN 3"),
            TriggerSpec(
                "enter_observatory_vault",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="lyceum_observatory_vault",
                target_x=640,
                target_y=630,
                required_flag="lyceum_lecterns_unlocked",
                locked_dialogue_id="lyceum_vault_locked",
                arrow_label="^ OBSERVATORY",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="lyceum_observatory_vault",
        name="Observatory Vault",
        act=2,
        width=1280,
        height=720,
        ambient_light=(95, 90, 145),
        ambient_particles="spores",
        combat_bg_tint=(42, 40, 72),
        paths=((440, 140, 400, 540),),
        collisions=(
            ("vault_w", 0, 0, 420, 720),
            ("vault_e", 860, 0, 420, 720),
            ("vault_n", 420, 0, 440, 120),
        ),
        props=(
            PropSpec("astral_orrery", "astral_orrery_centerpiece.png", "boss", 576, 250, 128, 128, "ORRERY", light_rgb=(175, 120, 255)),
            PropSpec("codex_pedestal", "forbidden_scroll_pedestal.png", "puzzle", 624, 150, 32, 48, "CODEX"),
        ),
        triggers=(
            TriggerSpec("exit_back_sealed_wing", "transition", 580, 672, 120, 48, target_map_id="lyceum_sealed_wing", target_x=640, target_y=90, arrow_label="v SEALED WING"),
            TriggerSpec("talk_automaton_boss", "dialogue", 556, 280, 168, 130, dialogue_id="lyceum_automaton_boss", arrow_label="BOSS: AUTOMATON"),
            TriggerSpec("inspect_codex", "dialogue", 604, 140, 72, 72, dialogue_id="lyceum_terraforming_revelation", arrow_label="FORBIDDEN CODEX"),
        ),
    ),
    MapGreyboxSpec(
        map_id="whitebridge_hamlet",
        name="Whitebridge Hamlet",
        act=2,
        width=1280,
        height=720,
        ambient_light=(185, 130, 115),
        ambient_particles="dust",
        combat_bg_tint=(95, 58, 52),
        paths=((40, 310, 1200, 110),),
        collisions=(
            ("ruin_n", 0, 0, 1280, 220),
            ("ruin_s", 0, 480, 1280, 240),
        ),
        props=(
            PropSpec("burn_barricade", "burning_barricade.png", "decor", 540, 250, 64, 48, "FIRE", light_rgb=(255, 120, 50)),
            PropSpec("solarius_npc", "inquisitor_solarius_npc.png", "boss", 680, 280, 80, 96, "SOLARIUS"),
            PropSpec("saved_villager", "whitebridge_villager.png", "npc", 960, 280, 64, 80, "VILLAGER", use_existing_npc="ciudadano_03_hombre_delantal.png"),
        ),
        triggers=(
            TriggerSpec("exit_back_lyceum", "transition", 0, 310, 48, 110, target_map_id="lyceum_courtyard", target_x=1180, target_y=360, arrow_label="<- LYCEUM"),
            TriggerSpec("talk_solarius_boss", "dialogue", 660, 265, 120, 125, dialogue_id="whitebridge_solarius_boss", arrow_label="BOSS: SOLARIUS"),
            TriggerSpec("talk_whitebridge_villager", "dialogue", 940, 270, 100, 100, dialogue_id="whitebridge_aftermath", arrow_label="VILLAGERS"),
            TriggerSpec(
                "exit_to_wellspring",
                "transition",
                1232,
                310,
                48,
                110,
                target_map_id="wellspring_sanctum_entry",
                target_x=96,
                target_y=360,
                required_flag="whitebridge_east_unlocked",
                locked_dialogue_id="whitebridge_east_locked",
                arrow_label="WELLSPRING ->",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="wellspring_sanctum_entry",
        name="East Wellspring Sanctum",
        act=2,
        width=1280,
        height=720,
        ambient_light=(130, 120, 165),
        ambient_particles="spores",
        combat_bg_tint=(62, 54, 92),
        paths=((40, 310, 1200, 110), (580, 160, 120, 400)),
        collisions=(
            ("sanctum_nw", 0, 0, 560, 290),
            ("sanctum_ne", 720, 0, 560, 290),
            ("sanctum_sw", 0, 430, 560, 290),
            ("sanctum_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("ws_pedestal_1", "sun_seal_pedestal.png", "puzzle", 624, 175, 32, 48, "SEAL N", light_rgb=(180, 90, 255)),
            PropSpec("ws_pedestal_2", "sun_seal_pedestal.png", "puzzle", 624, 495, 32, 48, "SEAL S", light_rgb=(180, 90, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_whitebridge", "transition", 0, 310, 48, 110, target_map_id="whitebridge_hamlet", target_x=1180, target_y=360, arrow_label="<- WHITEBRIDGE"),
            TriggerSpec("dlg_ws_pedestal_1", "dialogue", 608, 165, 64, 70, dialogue_id="ws_pedestal_1_dlg", arrow_label="SEAL N"),
            TriggerSpec("dlg_ws_pedestal_2", "dialogue", 608, 485, 64, 70, dialogue_id="ws_pedestal_2_dlg", arrow_label="SEAL S"),
            TriggerSpec(
                "exit_to_catacombs",
                "transition",
                1232,
                310,
                48,
                110,
                target_map_id="wellspring_catacombs",
                target_x=96,
                target_y=540,
                required_flag="wellspring_pedestals_unlocked",
                locked_dialogue_id="wellspring_catacombs_locked",
                arrow_label="CATACOMBS ->",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="wellspring_catacombs",
        name="Ether Galleries",
        act=2,
        width=1280,
        height=1080,
        ambient_light=(85, 75, 135),
        ambient_particles="spores",
        combat_bg_tint=(42, 36, 78),
        paths=((40, 490, 1200, 110),),
        collisions=(
            ("abyss_n", 0, 0, 1280, 460),
            ("abyss_s", 0, 620, 1280, 460),
        ),
        props=(
            PropSpec("starlight_1", "starlight_puddle.png", "decor", 600, 510, 64, 48, "ETHER POOL", solid=False, light_rgb=(180, 100, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_sanctum", "transition", 0, 490, 48, 110, target_map_id="wellspring_sanctum_entry", target_x=1180, target_y=360, arrow_label="<- SANCTUM"),
            TriggerSpec("exit_to_east_altar", "transition", 1232, 490, 48, 110, target_map_id="east_wellspring_altar", target_x=96, target_y=360, arrow_label="ALTAR ->"),
        ),
    ),
    MapGreyboxSpec(
        map_id="east_wellspring_altar",
        name="East Wellspring Altar",
        act=2,
        width=1280,
        height=720,
        ambient_light=(105, 80, 155),
        ambient_particles="spores",
        combat_bg_tint=(58, 38, 95),
        paths=((40, 300, 1200, 130),),
        collisions=(
            ("altar_n", 0, 0, 1280, 180),
            ("altar_s", 0, 520, 1280, 200),
            ("altar_ne", 1160, 0, 120, 280),
            ("altar_se", 1160, 450, 120, 270),
        ),
        props=(
            PropSpec("wellspring_basin", "corrupted_wellspring_basin.png", "puzzle", 560, 290, 160, 112, "WELLSPRING", light_rgb=(200, 110, 255)),
            PropSpec("astral_tear", "astral_rift_tear.png", "boss", 760, 250, 64, 128, "RIFT TEAR", light_rgb=(210, 120, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_catacombs", "transition", 0, 300, 48, 130, target_map_id="wellspring_catacombs", target_x=1180, target_y=540, arrow_label="<- CATACOMBS"),
            TriggerSpec("talk_rift_warden", "dialogue", 720, 250, 140, 140, dialogue_id="rift_warden_boss_dlg", arrow_label="BOSS: RIFT WARDEN"),
            TriggerSpec("inspect_scarred_basin", "dialogue", 540, 275, 200, 140, dialogue_id="east_wellspring_aftermath", arrow_label="EXAMINE BASIN"),
            TriggerSpec(
                "exit_to_priory",
                "transition",
                1232,
                300,
                48,
                130,
                target_map_id="broken_light_priory",
                target_x=96,
                target_y=360,
                required_flag="priory_route_open",
                locked_dialogue_id="east_altar_exit_locked",
                arrow_label="PRIORY ->",
            ),
        ),
    ),
)

ACT3_MAP_SPECS: tuple[MapGreyboxSpec, ...] = (
    MapGreyboxSpec(
        map_id="broken_light_priory",
        name="Broken Light Priory",
        act=3,
        width=1280,
        height=720,
        ambient_light=(200, 190, 210),
        ambient_particles="dust",
        paths=((40, 310, 1200, 110), (580, 40, 120, 640)),
        collisions=(
            ("priory_nw", 0, 0, 560, 290),
            ("priory_ne", 720, 0, 560, 290),
            ("priory_sw", 0, 430, 560, 290),
            ("priory_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("priory_statue", "priory_sundial_statue.png", "decor", 495, 205, 64, 96, "SUNDIAL"),
            PropSpec("priory_tent", "refugee_supply_tent.png", "decor", 740, 445, 96, 80, "REFUGEES"),
            PropSpec("valora_priory_npc", "valora_priory_npc.png", "npc", 490, 320, 64, 80, "VALORA"),
        ),
        triggers=(
            TriggerSpec("exit_back_wellspring", "transition", 0, 310, 48, 110, target_map_id="east_wellspring_altar", target_x=1180, target_y=360, arrow_label="<- WELLSPRING"),
            TriggerSpec("talk_valora_priory", "dialogue", 475, 305, 100, 100, dialogue_id="valora_priory_intro", arrow_label="VALORA"),
            TriggerSpec("enter_priory_chapel", "transition", 580, 0, 120, 48, target_map_id="priory_chapel_interior", target_x=320, target_y=290, arrow_label="^ CHAPEL"),
            TriggerSpec(
                "exit_to_lindenbrook",
                "transition",
                580,
                672,
                120,
                48,
                target_map_id="lindenbrook_village",
                target_x=640,
                target_y=90,
                required_flag="mq10_complete",
                locked_dialogue_id="priory_south_locked",
                arrow_label="v LINDENBROOK",
            ),
            TriggerSpec(
                "exit_to_highwatch_from_priory",
                "transition",
                1232,
                310,
                48,
                110,
                target_map_id="highwatch_base_stair",
                target_x=96,
                target_y=360,
                required_flag="mq12_complete",
                locked_dialogue_id="priory_east_locked",
                arrow_label="HIGHWATCH ->",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="priory_chapel_interior",
        name="Priory Chapel",
        act=3,
        width=640,
        height=360,
        ambient_light=(185, 175, 180),
        ambient_particles="dust",
        paths=((260, 40, 120, 290), (140, 140, 360, 100)),
        collisions=(
            ("chapel_nw", 0, 0, 250, 48),
            ("chapel_ne", 390, 0, 250, 48),
            ("chapel_w", 0, 0, 32, 360),
            ("chapel_e", 608, 0, 32, 360),
            ("chapel_sw", 0, 324, 260, 36),
            ("chapel_se", 380, 324, 260, 36),
        ),
        props=(
            PropSpec("chapel_altar", "sunwarden_altar_dim.png", "puzzle", 145, 70, 96, 64, "ALTAR", light_rgb=(255, 200, 125)),
            PropSpec("chapel_cots", "infirmary_cots.png", "decor", 430, 150, 64, 48, "INFIRMARY"),
        ),
        triggers=(
            TriggerSpec("exit_chapel_south", "transition", 265, 324, 110, 36, target_map_id="broken_light_priory", target_x=640, target_y=90, arrow_label="v PRIORY"),
            TriggerSpec(
                "enter_oath_catacombs",
                "transition",
                270,
                0,
                100,
                48,
                target_map_id="priory_catacombs_upper",
                target_x=640,
                target_y=630,
                required_flag="priory_catacombs_unlocked",
                locked_dialogue_id="priory_catacombs_locked",
                arrow_label="^ CATACOMBS",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="priory_catacombs_upper",
        name="Oath Catacombs",
        act=3,
        width=1280,
        height=720,
        ambient_light=(110, 105, 145),
        ambient_particles="dust",
        combat_bg_tint=(48, 44, 72),
        paths=((580, 40, 120, 640), (200, 310, 880, 100)),
        collisions=(
            ("cat_nw", 0, 0, 560, 290),
            ("cat_ne", 720, 0, 560, 290),
            ("cat_sw", 0, 430, 560, 290),
            ("cat_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("censer_1", "corrupted_censer_brazier.png", "puzzle", 230, 320, 32, 48, "CENSER W", light_rgb=(190, 110, 255)),
            PropSpec("censer_2", "corrupted_censer_brazier.png", "puzzle", 1015, 320, 32, 48, "CENSER E", light_rgb=(190, 110, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_chapel", "transition", 580, 672, 120, 48, target_map_id="priory_chapel_interior", target_x=320, target_y=90, arrow_label="v CHAPEL"),
            TriggerSpec("dlg_censer_1", "dialogue", 215, 310, 64, 70, dialogue_id="priory_censer_1_dlg", arrow_label="CENSER W"),
            TriggerSpec("dlg_censer_2", "dialogue", 1000, 310, 64, 70, dialogue_id="priory_censer_2_dlg", arrow_label="CENSER E"),
            TriggerSpec(
                "enter_reliquary_sanctum",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="priory_reliquary_sanctum",
                target_x=640,
                target_y=630,
                required_flag="priory_censers_unlocked",
                locked_dialogue_id="priory_reliquary_locked",
                arrow_label="^ RELIQUARY",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="priory_reliquary_sanctum",
        name="Reliquary Sanctum",
        act=3,
        width=1280,
        height=720,
        ambient_light=(130, 120, 165),
        ambient_particles="dust",
        combat_bg_tint=(62, 54, 88),
        paths=((440, 140, 400, 540),),
        collisions=(
            ("rel_w", 0, 0, 420, 720),
            ("rel_e", 860, 0, 420, 720),
            ("rel_n", 420, 0, 440, 120),
        ),
        props=(
            PropSpec("oath_mural", "sunwarden_oath_mural.png", "decor", 576, 130, 128, 80, "OATH MURAL"),
            PropSpec("reliquary_pedestal", "solar_reliquary_pedestal.png", "puzzle", 616, 260, 48, 64, "SOLAR TOME", light_rgb=(255, 220, 130)),
        ),
        triggers=(
            TriggerSpec("exit_back_catacombs", "transition", 580, 672, 120, 48, target_map_id="priory_catacombs_upper", target_x=640, target_y=90, arrow_label="v CATACOMBS"),
            TriggerSpec("talk_gargoyle_boss", "dialogue", 560, 340, 160, 110, dialogue_id="crimson_gargoyle_boss_dlg", arrow_label="BOSS: GARGOYLE"),
            TriggerSpec("claim_solar_tome_dlg", "dialogue", 595, 245, 90, 90, dialogue_id="valora_join_dialogue", arrow_label="SOLAR TOME"),
        ),
    ),
    MapGreyboxSpec(
        map_id="lindenbrook_village",
        name="Lindenbrook Village",
        act=3,
        width=1280,
        height=720,
        ambient_light=(230, 215, 190),
        ambient_particles="leaves",
        paths=((580, 40, 120, 540), (140, 290, 920, 110)),
        collisions=(
            ("hill_nw", 0, 0, 560, 270),
            ("hill_ne", 720, 0, 560, 210),
            ("creek_s", 0, 580, 1280, 140),
        ),
        props=(
            PropSpec("linden_mill", "watermill_wheel_prop.png", "decor", 380, 440, 96, 96, "WATERMILL"),
            PropSpec("mother_grave", "mother_grave_stone.png", "puzzle", 180, 290, 48, 64, "MOTHER GRAVE"),
            PropSpec("marta_npc", "marta_villager.png", "npc", 520, 295, 64, 80, "MARTA", use_existing_npc="npc_06_anciana.png"),
        ),
        triggers=(
            TriggerSpec("talk_marta", "dialogue", 505, 285, 95, 95, dialogue_id="marta_lindenbrook_dlg", arrow_label="OLD MARTA"),
            TriggerSpec("visit_grave_dlg", "dialogue", 165, 280, 80, 85, dialogue_id="rowan_rachel_grave_scene", arrow_label="MOTHER'S GRAVE"),
            TriggerSpec(
                "enter_mother_cottage",
                "transition",
                920,
                210,
                80,
                80,
                target_map_id="rowan_mother_cottage",
                target_x=320,
                target_y=290,
                required_flag="marta_cottage_key",
                locked_dialogue_id="marta_cottage_locked",
                arrow_label="COTTAGE DOOR",
            ),
            TriggerSpec(
                "exit_back_priory_siege",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="broken_light_priory_siege",
                target_x=640,
                target_y=630,
                required_flag="priory_siege_active",
                locked_dialogue_id="lindenbrook_north_locked",
                arrow_label="^ PRIORY SIEGE",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="rowan_mother_cottage",
        name="Mother's Cottage",
        act=3,
        width=640,
        height=360,
        ambient_light=(190, 175, 160),
        ambient_particles="dust",
        paths=((240, 100, 160, 250), (120, 140, 400, 120)),
        collisions=(
            ("cot_n", 0, 0, 640, 48),
            ("cot_w", 0, 0, 32, 360),
            ("cot_e", 608, 0, 32, 360),
            ("cot_sw", 0, 324, 260, 36),
            ("cot_se", 380, 324, 260, 36),
        ),
        props=(
            PropSpec("old_loom", "weaving_loom.png", "decor", 140, 90, 64, 64, "LOOM"),
            PropSpec("heirloom_chest", "wooden_heirloom_chest.png", "puzzle", 440, 120, 48, 48, "HEIRLOOM CHEST"),
        ),
        triggers=(
            TriggerSpec("exit_cottage", "transition", 265, 324, 110, 36, target_map_id="lindenbrook_village", target_x=960, target_y=320, arrow_label="EXIT -> VILLAGE"),
            TriggerSpec("open_heirloom_chest_dlg", "dialogue", 425, 110, 80, 75, dialogue_id="rowan_lineage_revelation", arrow_label="CHEST"),
        ),
    ),
    MapGreyboxSpec(
        map_id="broken_light_priory_siege",
        name="Priory Under Siege",
        act=3,
        width=1280,
        height=720,
        ambient_light=(110, 95, 145),
        ambient_particles="spores",
        combat_bg_tint=(64, 42, 74),
        paths=((40, 310, 1200, 110), (580, 40, 120, 640)),
        collisions=(
            ("siege_nw", 0, 0, 560, 290),
            ("siege_ne", 720, 0, 560, 290),
            ("siege_sw", 0, 430, 560, 290),
            ("siege_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("siege_rubble", "priory_smoke_rubble.png", "decor", 500, 435, 64, 48, "RUBBLE", light_rgb=(255, 125, 60)),
            PropSpec("malcor_npc", "malcor_inquisitor_npc.png", "boss", 680, 300, 80, 96, "MALCOR"),
        ),
        triggers=(
            TriggerSpec("exit_siege_to_linden", "transition", 580, 672, 120, 48, target_map_id="lindenbrook_village", target_x=640, target_y=90, arrow_label="v LINDENBROOK"),
            TriggerSpec("talk_malcor_boss", "dialogue", 660, 285, 120, 125, dialogue_id="malcor_siege_boss_dlg", arrow_label="BOSS: MALCOR"),
            TriggerSpec("talk_siege_wounded", "dialogue", 485, 310, 100, 100, dialogue_id="priory_siege_aftermath", arrow_label="TEND WOUNDED"),
            TriggerSpec(
                "exit_to_highwatch",
                "transition",
                1232,
                310,
                48,
                110,
                target_map_id="highwatch_base_stair",
                target_x=96,
                target_y=360,
                required_flag="mq12_complete",
                locked_dialogue_id="priory_east_locked",
                arrow_label="HIGHWATCH ->",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="highwatch_base_stair",
        name="Highwatch Base Stair",
        act=3,
        width=1280,
        height=720,
        ambient_light=(105, 95, 150),
        ambient_particles="spores",
        combat_bg_tint=(52, 48, 86),
        paths=((40, 310, 1200, 110),),
        collisions=(
            ("cliff_hw_n", 0, 0, 1280, 240),
            ("cliff_hw_s", 0, 470, 1280, 250),
        ),
        props=(
            PropSpec("hw_conduit_1", "void_conduit_spire.png", "decor", 600, 155, 64, 128, "CONDUIT", light_rgb=(180, 95, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_priory_siege", "transition", 0, 310, 48, 110, target_map_id="broken_light_priory_siege", target_x=1180, target_y=360, arrow_label="<- PRIORY"),
            TriggerSpec("exit_to_highwatch_nave", "transition", 1232, 310, 48, 110, target_map_id="highwatch_nave", target_x=96, target_y=540, arrow_label="NAVE ->"),
        ),
    ),
    MapGreyboxSpec(
        map_id="highwatch_nave",
        name="Highwatch Astral Nave",
        act=3,
        width=1280,
        height=1080,
        ambient_light=(95, 85, 145),
        ambient_particles="spores",
        combat_bg_tint=(46, 40, 82),
        paths=((40, 490, 1100, 110), (580, 40, 120, 960)),
        collisions=(
            ("nave_nw", 0, 0, 560, 470),
            ("nave_ne", 720, 0, 560, 470),
            ("nave_sw", 0, 620, 560, 460),
            ("nave_se", 720, 620, 560, 460),
        ),
        props=(
            PropSpec("prism_1", "sun_prism_pedestal.png", "puzzle", 260, 500, 48, 64, "PRISM W", light_rgb=(255, 225, 140)),
            PropSpec("prism_2", "sun_prism_pedestal.png", "puzzle", 960, 500, 48, 64, "PRISM E", light_rgb=(255, 225, 140)),
        ),
        triggers=(
            TriggerSpec("exit_back_hw_stair", "transition", 0, 490, 48, 110, target_map_id="highwatch_base_stair", target_x=1180, target_y=360, arrow_label="<- STAIR"),
            TriggerSpec("dlg_hw_prism_1", "dialogue", 245, 490, 80, 85, dialogue_id="hw_prism_1_dlg", arrow_label="PRISM W"),
            TriggerSpec("dlg_hw_prism_2", "dialogue", 945, 490, 80, 85, dialogue_id="hw_prism_2_dlg", arrow_label="PRISM E"),
            TriggerSpec(
                "exit_to_hw_summit",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="highwatch_spire_summit",
                target_x=640,
                target_y=630,
                required_flag="highwatch_prisms_unlocked",
                locked_dialogue_id="highwatch_summit_locked",
                arrow_label="^ SUMMIT",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="highwatch_spire_summit",
        name="Highwatch Spire Summit",
        act=3,
        width=1280,
        height=720,
        ambient_light=(115, 85, 165),
        ambient_particles="spores",
        combat_bg_tint=(64, 40, 102),
        paths=((440, 140, 400, 540), (640, 300, 600, 120)),
        collisions=(
            ("summit_w", 0, 0, 420, 720),
            ("summit_ne", 860, 0, 420, 280),
            ("summit_se", 860, 440, 420, 280),
            ("summit_n", 420, 0, 440, 120),
        ),
        props=(
            PropSpec("prelate_altar", "prelate_throne_altar.png", "puzzle", 592, 160, 96, 80, "ALTAR"),
            PropSpec("aldric_npc", "aldric_prelate_npc.png", "boss", 600, 260, 80, 96, "ALDRIC", light_rgb=(210, 120, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_hw_nave", "transition", 580, 672, 120, 48, target_map_id="highwatch_nave", target_x=640, target_y=90, arrow_label="v NAVE"),
            TriggerSpec("talk_aldric_boss", "dialogue", 570, 245, 140, 125, dialogue_id="aldric_boss_encounter", arrow_label="BOSS: ALDRIC"),
            TriggerSpec(
                "exit_to_capital",
                "transition",
                1232,
                300,
                48,
                120,
                target_map_id="capital_lower_district",
                target_x=96,
                target_y=360,
                required_flag="capital_route_open",
                locked_dialogue_id="highwatch_capital_locked",
                arrow_label="CAPITAL ->",
            ),
        ),
    ),
)

ACT4_MAP_SPECS: tuple[MapGreyboxSpec, ...] = (
    MapGreyboxSpec(
        map_id="capital_lower_district",
        name="Capital Lower District",
        act=4,
        width=1280,
        height=720,
        ambient_light=(160, 150, 190),
        ambient_particles="dust",
        paths=((40, 310, 1200, 110), (580, 40, 120, 640)),
        collisions=(
            ("cap_nw", 0, 0, 560, 290),
            ("cap_ne", 720, 0, 560, 290),
            ("cap_sw", 0, 430, 560, 290),
            ("cap_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("cap_banner", "mourning_royal_banner.png", "decor", 510, 210, 32, 64, "BANNER"),
            PropSpec("cap_lamp", "capital_street_lamp.png", "decor", 740, 210, 32, 64, "LAMP", light_rgb=(255, 205, 130)),
            PropSpec("cap_herald", "capital_herald_npc.png", "npc", 750, 435, 64, 80, "HERALD", use_existing_npc="noble_03_lord_morado.png"),
            PropSpec("cap_tavern_sign", "regency_proclamation_pillar.png", "gate", 280, 355, 48, 80, "TAVERN"),
            PropSpec("cap_grate", "aqueduct_grate_locked.png", "gate", 608, 610, 64, 48, "AQUEDUCT", solid=False),
        ),
        triggers=(
            TriggerSpec("exit_back_highwatch", "transition", 0, 310, 48, 110, target_map_id="highwatch_spire_summit", target_x=1180, target_y=360, arrow_label="<- HIGHWATCH"),
            TriggerSpec("talk_capital_herald", "dialogue", 735, 425, 95, 95, dialogue_id="capital_herald_dlg", arrow_label="HERALD"),
            TriggerSpec("enter_safehouse_tavern", "transition", 270, 395, 80, 45, target_map_id="capital_safehouse_tavern", target_x=320, target_y=290, arrow_label="TAVERN"),
            TriggerSpec(
                "enter_aqueducts_grate",
                "transition",
                580,
                672,
                120,
                48,
                target_map_id="capital_aqueducts_west",
                target_x=640,
                target_y=90,
                required_flag="garrick_aqueduct_key",
                locked_dialogue_id="capital_aqueduct_locked",
                arrow_label="v AQUEDUCTS",
            ),
            TriggerSpec(
                "enter_veil_tower",
                "transition",
                1232,
                310,
                48,
                110,
                target_map_id="veil_tower_interior",
                target_x=320,
                target_y=990,
                required_flag="veil_tower_unlocked",
                locked_dialogue_id="capital_veil_tower_locked",
                arrow_label="VEIL TOWER ->",
            ),
            TriggerSpec(
                "enter_audience_hall",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="royal_audience_hall",
                target_x=640,
                target_y=630,
                required_flag="audience_hall_unlocked",
                locked_dialogue_id="capital_audience_locked",
                arrow_label="^ AUDIENCE HALL",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="capital_safehouse_tavern",
        name="Broken Crown Tavern",
        act=4,
        width=640,
        height=360,
        ambient_light=(195, 170, 145),
        ambient_particles="dust",
        paths=((240, 100, 160, 250), (120, 140, 400, 120)),
        collisions=(
            ("tav_n", 0, 0, 640, 48),
            ("tav_w", 0, 0, 32, 360),
            ("tav_e", 608, 0, 32, 360),
            ("tav_sw", 0, 324, 260, 36),
            ("tav_se", 380, 324, 260, 36),
        ),
        props=(
            PropSpec("garrick_npc", "garrick_safehouse_npc.png", "npc", 288, 120, 64, 80, "GARRICK", use_existing_npc="guardia_09_capitan_real.png", light_rgb=(255, 190, 110)),
            PropSpec("tav_host_npc", "safehouse_host_npc.png", "npc", 160, 130, 64, 80, "HOST", use_existing_npc="npc_variant_08_mercader_bigote.png"),
        ),
        triggers=(
            TriggerSpec("exit_safehouse_tavern", "transition", 265, 324, 110, 36, target_map_id="capital_lower_district", target_x=310, target_y=360, arrow_label="EXIT -> CAPITAL"),
            TriggerSpec("talk_garrick_safehouse", "dialogue", 270, 110, 100, 100, dialogue_id="garrick_safehouse_briefing", arrow_label="GARRICK"),
        ),
    ),
    MapGreyboxSpec(
        map_id="capital_aqueducts_west",
        name="Capital Aqueducts West",
        act=4,
        width=1280,
        height=720,
        ambient_light=(100, 120, 130),
        ambient_particles="spores",
        combat_bg_tint=(44, 58, 66),
        paths=((580, 40, 120, 640), (200, 310, 1040, 110)),
        collisions=(
            ("aq_nw", 0, 0, 560, 290),
            ("aq_ne", 720, 0, 560, 290),
            ("aq_sw", 0, 430, 560, 290),
            ("aq_se", 720, 430, 560, 290),
        ),
        props=(
            PropSpec("aq_valve_1", "sluice_valve_wheel.png", "puzzle", 230, 320, 32, 48, "VALVE N"),
            PropSpec("aq_valve_2", "sluice_valve_wheel.png", "puzzle", 624, 580, 32, 48, "VALVE S"),
        ),
        triggers=(
            TriggerSpec("exit_back_capital_from_aq", "transition", 580, 0, 120, 48, target_map_id="capital_lower_district", target_x=640, target_y=590, arrow_label="^ CAPITAL"),
            TriggerSpec("dlg_aq_valve_1", "dialogue", 215, 310, 64, 70, dialogue_id="aq_valve_1_dlg", arrow_label="VALVE 1"),
            TriggerSpec("dlg_aq_valve_2", "dialogue", 608, 570, 64, 70, dialogue_id="aq_valve_2_dlg", arrow_label="VALVE 2"),
            TriggerSpec(
                "exit_to_cistern",
                "transition",
                1232,
                310,
                48,
                110,
                target_map_id="capital_aqueducts_cistern",
                target_x=96,
                target_y=360,
                required_flag="aqueduct_valves_unlocked",
                locked_dialogue_id="aqueduct_cistern_locked",
                arrow_label="CISTERN ->",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="capital_aqueducts_cistern",
        name="Blackwater Cistern",
        act=4,
        width=1280,
        height=720,
        ambient_light=(90, 115, 135),
        ambient_particles="spores",
        combat_bg_tint=(38, 54, 68),
        paths=((40, 310, 720, 110), (580, 40, 120, 420)),
        collisions=(
            ("cis_nw", 0, 0, 560, 290),
            ("cis_ne", 720, 0, 560, 720),
            ("cis_sw", 0, 430, 560, 290),
        ),
        props=(
            PropSpec("camp_lantern", "camp_lantern_rest.png", "puzzle", 624, 150, 32, 32, "LANTERN", light_rgb=(255, 210, 135)),
        ),
        triggers=(
            TriggerSpec("exit_back_aq_west", "transition", 0, 310, 48, 110, target_map_id="capital_aqueducts_west", target_x=1180, target_y=360, arrow_label="<- AQUEDUCTS"),
            TriggerSpec("talk_patriarch_boss", "dialogue", 560, 310, 140, 110, dialogue_id="drowned_patriarch_boss_dlg", arrow_label="BOSS: PATRIARCH"),
            TriggerSpec("camp_confession_dlg", "dialogue", 605, 135, 70, 70, dialogue_id="jack_lyra_confession_scene", arrow_label="CAMP LANTERN"),
            TriggerSpec("exit_to_royal_crypts", "transition", 580, 0, 120, 48, target_map_id="royal_crypts_hall", target_x=640, target_y=630, required_flag="mq15_complete", locked_dialogue_id="aqueduct_crypts_locked", arrow_label="^ ROYAL CRYPTS"),
        ),
    ),
    MapGreyboxSpec(
        map_id="royal_crypts_hall",
        name="Hall of Kings",
        act=4,
        width=1280,
        height=720,
        ambient_light=(105, 95, 130),
        ambient_particles="spores",
        combat_bg_tint=(48, 44, 62),
        paths=((520, 40, 240, 640),),
        collisions=(
            ("rc_w", 0, 0, 500, 720),
            ("rc_e", 780, 0, 500, 720),
        ),
        props=(
            PropSpec("king_statue_1", "king_statue_corrupted.png", "decor", 440, 280, 64, 96, "KING STATUE"),
        ),
        triggers=(
            TriggerSpec("exit_back_cistern", "transition", 580, 672, 120, 48, target_map_id="capital_aqueducts_cistern", target_x=640, target_y=90, arrow_label="v CISTERN"),
            TriggerSpec("exit_to_ossuary", "transition", 580, 0, 120, 48, target_map_id="royal_crypts_ossuary", target_x=640, target_y=990, arrow_label="^ OSSUARY"),
        ),
    ),
    MapGreyboxSpec(
        map_id="royal_crypts_ossuary",
        name="Abyssal Ossuary",
        act=4,
        width=1280,
        height=1080,
        ambient_light=(90, 80, 120),
        ambient_particles="spores",
        combat_bg_tint=(42, 36, 58),
        paths=((580, 40, 120, 1000), (200, 490, 880, 110)),
        collisions=(
            ("oss_nw", 0, 0, 560, 470),
            ("oss_ne", 720, 0, 560, 470),
            ("oss_sw", 0, 620, 560, 460),
            ("oss_se", 720, 620, 560, 460),
        ),
        props=(
            PropSpec("crypt_seal_1", "bloodline_seal_gate.png", "puzzle", 220, 495, 64, 96, "SEAL W"),
            PropSpec("crypt_seal_2", "bloodline_seal_gate.png", "puzzle", 996, 495, 64, 96, "SEAL E"),
        ),
        triggers=(
            TriggerSpec("exit_back_crypt_hall", "transition", 580, 1032, 120, 48, target_map_id="royal_crypts_hall", target_x=640, target_y=90, arrow_label="v HALL OF KINGS"),
            TriggerSpec("dlg_crypt_seal_1", "dialogue", 205, 485, 95, 115, dialogue_id="crypt_seal_1_dlg", arrow_label="SEAL W"),
            TriggerSpec("dlg_crypt_seal_2", "dialogue", 980, 485, 95, 115, dialogue_id="crypt_seal_2_dlg", arrow_label="SEAL E"),
            TriggerSpec(
                "exit_to_king_tomb",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="royal_crypts_king_tomb",
                target_x=640,
                target_y=630,
                required_flag="crypt_seals_unlocked",
                locked_dialogue_id="crypt_tomb_locked",
                arrow_label="^ KING'S TOMB",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="royal_crypts_king_tomb",
        name="Tomb of the Fallen King",
        act=4,
        width=1280,
        height=720,
        ambient_light=(115, 110, 150),
        ambient_particles="dust",
        combat_bg_tint=(50, 46, 74),
        paths=((440, 140, 400, 540),),
        collisions=(
            ("tomb_w", 0, 0, 420, 720),
            ("tomb_e", 860, 0, 420, 720),
            ("tomb_n", 420, 0, 440, 120),
        ),
        props=(
            PropSpec("king_sarcophagus", "royal_sarcophagus_king.png", "puzzle", 592, 165, 96, 80, "KING TOMB", light_rgb=(135, 185, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_ossuary", "transition", 580, 672, 120, 48, target_map_id="royal_crypts_ossuary", target_x=640, target_y=90, arrow_label="v OSSUARY"),
            TriggerSpec("talk_behemoth_boss", "dialogue", 560, 320, 160, 120, dialogue_id="carrion_behemoth_boss_dlg", arrow_label="BOSS: BEHEMOTH"),
            TriggerSpec("inspect_king_tomb", "dialogue", 575, 150, 130, 110, dialogue_id="kings_tomb_proof_dialogue", arrow_label="ROYAL PROOF"),
        ),
    ),
    MapGreyboxSpec(
        map_id="veil_tower_interior",
        name="Tower of the Veil",
        act=4,
        width=640,
        height=1080,
        ambient_light=(140, 105, 145),
        ambient_particles="dust",
        combat_bg_tint=(74, 48, 84),
        paths=((240, 40, 160, 1000),),
        collisions=(
            ("vt_w", 0, 0, 220, 1080),
            ("vt_e", 420, 0, 220, 1080),
        ),
        props=(
            PropSpec("void_mirror_prop", "ornate_void_mirror_prop.png", "decor", 180, 500, 48, 80, "MIRROR"),
        ),
        triggers=(
            TriggerSpec("exit_back_capital_vt", "transition", 260, 1032, 120, 48, target_map_id="capital_lower_district", target_x=1180, target_y=360, arrow_label="v CAPITAL"),
            TriggerSpec("exit_to_veil_chamber", "transition", 260, 0, 120, 48, target_map_id="veil_tower_chamber", target_x=640, target_y=630, arrow_label="^ PRISM CHAMBER"),
        ),
    ),
    MapGreyboxSpec(
        map_id="veil_tower_chamber",
        name="Veil Prism Chamber",
        act=4,
        width=1280,
        height=720,
        ambient_light=(145, 110, 165),
        ambient_particles="spores",
        combat_bg_tint=(78, 46, 98),
        paths=((440, 140, 400, 540),),
        collisions=(
            ("vc_w", 0, 0, 420, 720),
            ("vc_e", 860, 0, 420, 720),
            ("vc_n", 420, 0, 440, 120),
        ),
        props=(
            PropSpec("veil_prism", "veil_illusion_prism.png", "puzzle", 608, 160, 64, 112, "VEIL PRISM", light_rgb=(210, 130, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_vt_interior", "transition", 580, 672, 120, 48, target_map_id="veil_tower_interior", target_x=320, target_y=90, arrow_label="v TOWER"),
            TriggerSpec("talk_vespera_boss", "dialogue", 560, 330, 160, 120, dialogue_id="vespera_boss_encounter", arrow_label="BOSS: VESPERA"),
            TriggerSpec("shatter_veil_prism_dlg", "dialogue", 590, 150, 100, 135, dialogue_id="shatter_veil_prism_dialogue", arrow_label="SHATTER PRISM"),
        ),
    ),
    MapGreyboxSpec(
        map_id="royal_audience_hall",
        name="Grand Audience Hall",
        act=4,
        width=1280,
        height=720,
        ambient_light=(185, 165, 195),
        ambient_particles="dust",
        combat_bg_tint=(86, 68, 104),
        paths=((440, 40, 400, 640),),
        collisions=(
            ("rah_w", 0, 0, 420, 720),
            ("rah_e", 860, 0, 420, 720),
        ),
        props=(
            PropSpec("throne_dais", "golden_throne_dais.png", "decor", 576, 120, 128, 96, "ROYAL THRONE"),
            PropSpec("vaelor_dais_npc", "vaelor_throne_npc.png", "boss", 600, 235, 80, 96, "VAELOR"),
            PropSpec("garrick_hall_npc", "garrick_hall_npc.png", "npc", 480, 450, 64, 80, "GARRICK", use_existing_npc="guardia_09_capitan_real.png"),
        ),
        triggers=(
            TriggerSpec("exit_back_capital_rah", "transition", 580, 672, 120, 48, target_map_id="capital_lower_district", target_x=640, target_y=90, arrow_label="v CAPITAL"),
            TriggerSpec("talk_vaelor_trial", "dialogue", 560, 220, 160, 130, dialogue_id="trial_of_the_regent_dialogue", arrow_label="TRIAL: VAELOR"),
            TriggerSpec("talk_garrick_trial", "dialogue", 465, 435, 100, 100, dialogue_id="trial_aftermath_dialogue", arrow_label="GARRICK RALLY"),
            TriggerSpec(
                "exit_to_blighted_avenue",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="capital_avenue_blighted",
                target_x=640,
                target_y=630,
                required_flag="act5_palace_open",
                locked_dialogue_id="audience_north_locked",
                arrow_label="^ PALACE AVENUE",
            ),
        ),
    ),
)

ACT5_MAP_SPECS: tuple[MapGreyboxSpec, ...] = (
    MapGreyboxSpec(
        map_id="capital_avenue_blighted",
        name="Terraformed Royal Avenue",
        act=5,
        width=1280,
        height=720,
        ambient_light=(120, 95, 165),
        ambient_particles="spores",
        combat_bg_tint=(60, 44, 92),
        paths=((500, 40, 280, 640),),
        collisions=(
            ("av_w", 0, 0, 480, 720),
            ("av_e", 800, 0, 480, 720),
        ),
        props=(
            PropSpec("av_spire", "terraform_root_spire.png", "decor", 385, 220, 96, 128, "ROOT SPIRE", light_rgb=(195, 105, 255)),
            PropSpec("av_statue", "fallen_royal_statue.png", "decor", 805, 340, 80, 64, "STATUE"),
        ),
        triggers=(
            TriggerSpec("exit_back_audience", "transition", 580, 672, 120, 48, target_map_id="royal_audience_hall", target_x=640, target_y=90, arrow_label="v AUDIENCE"),
            TriggerSpec("exit_to_outer_court", "transition", 580, 0, 120, 48, target_map_id="palace_outer_courtyard", target_x=640, target_y=630, arrow_label="^ COURTYARD"),
        ),
    ),
    MapGreyboxSpec(
        map_id="palace_outer_courtyard",
        name="Palace Outer Courtyard",
        act=5,
        width=1280,
        height=720,
        ambient_light=(115, 90, 160),
        ambient_particles="spores",
        combat_bg_tint=(56, 42, 88),
        paths=((440, 40, 400, 640),),
        collisions=(
            ("poc_w", 0, 0, 420, 720),
            ("poc_e", 860, 0, 420, 720),
        ),
        props=(
            PropSpec("palace_gates", "palace_gates_breached.png", "gate", 576, 55, 128, 96, "PALACE GATES", solid=False),
            PropSpec("garrick_court_npc", "garrick_courtyard_npc.png", "npc", 500, 320, 64, 80, "GARRICK", use_existing_npc="guardia_09_capitan_real.png"),
        ),
        triggers=(
            TriggerSpec("exit_back_avenue", "transition", 580, 672, 120, 48, target_map_id="capital_avenue_blighted", target_x=640, target_y=90, arrow_label="v AVENUE"),
            TriggerSpec("talk_garrick_court", "dialogue", 485, 305, 100, 100, dialogue_id="palace_courtyard_push", arrow_label="GARRICK"),
            TriggerSpec(
                "enter_grand_gallery",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="palace_grand_gallery",
                target_x=640,
                target_y=630,
                required_flag="palace_inner_unlocked",
                locked_dialogue_id="palace_inner_locked",
                arrow_label="^ GALLERY",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="palace_grand_gallery",
        name="Corrupted Grand Gallery",
        act=5,
        width=1280,
        height=720,
        ambient_light=(110, 90, 155),
        ambient_particles="spores",
        combat_bg_tint=(54, 42, 84),
        paths=((520, 40, 240, 640),),
        collisions=(
            ("pgg_w", 0, 0, 500, 720),
            ("pgg_e", 780, 0, 500, 720),
        ),
        props=(
            PropSpec("gallery_pillar", "floating_palace_pillar.png", "decor", 445, 250, 48, 96, "PILLAR"),
            PropSpec("gallery_tapestry", "royal_tapestry_torn.png", "decor", 785, 250, 48, 80, "TAPESTRY"),
        ),
        triggers=(
            TriggerSpec("exit_back_outer_court", "transition", 580, 672, 120, 48, target_map_id="palace_outer_courtyard", target_x=640, target_y=90, arrow_label="v COURTYARD"),
            TriggerSpec("exit_to_sunwarden_sanctum", "transition", 580, 0, 120, 48, target_map_id="palace_sunwarden_sanctum", target_x=640, target_y=990, arrow_label="^ SANCTUM"),
        ),
    ),
    MapGreyboxSpec(
        map_id="palace_sunwarden_sanctum",
        name="Sanctum of Ancient Kings",
        act=5,
        width=1280,
        height=1080,
        ambient_light=(125, 110, 165),
        ambient_particles="dust",
        combat_bg_tint=(62, 52, 92),
        paths=((580, 40, 120, 1000), (200, 490, 880, 110)),
        collisions=(
            ("pss_nw", 0, 0, 560, 470),
            ("pss_ne", 720, 0, 560, 470),
            ("pss_sw", 0, 620, 560, 460),
            ("pss_se", 720, 620, 560, 460),
        ),
        props=(
            PropSpec("king_brazier_1", "ancient_king_brazier.png", "puzzle", 220, 500, 48, 64, "BRAZIER W", light_rgb=(255, 210, 120)),
            PropSpec("king_brazier_2", "ancient_king_brazier.png", "puzzle", 616, 490, 48, 64, "BRAZIER C", light_rgb=(255, 210, 120)),
            PropSpec("king_brazier_3", "ancient_king_brazier.png", "puzzle", 1012, 500, 48, 64, "BRAZIER E", light_rgb=(255, 210, 120)),
        ),
        triggers=(
            TriggerSpec("exit_back_gallery", "transition", 580, 1032, 120, 48, target_map_id="palace_grand_gallery", target_x=640, target_y=90, arrow_label="v GALLERY"),
            TriggerSpec("dlg_king_brazier_1", "dialogue", 205, 490, 80, 85, dialogue_id="king_brazier_1_dlg", arrow_label="BRAZIER 1"),
            TriggerSpec("dlg_king_brazier_2", "dialogue", 600, 480, 80, 85, dialogue_id="king_brazier_2_dlg", arrow_label="BRAZIER 2"),
            TriggerSpec("dlg_king_brazier_3", "dialogue", 995, 490, 80, 85, dialogue_id="king_brazier_3_dlg", arrow_label="BRAZIER 3"),
            TriggerSpec(
                "exit_to_threshold",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="sanctum_threshold_arena",
                target_x=640,
                target_y=630,
                required_flag="sanctum_braziers_unlocked",
                locked_dialogue_id="sanctum_threshold_locked",
                arrow_label="^ THRESHOLD",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="sanctum_threshold_arena",
        name="Sanctum Threshold",
        act=5,
        width=1280,
        height=720,
        ambient_light=(105, 85, 155),
        ambient_particles="spores",
        combat_bg_tint=(48, 36, 78),
        paths=((480, 40, 320, 640),),
        collisions=(
            ("sta_w", 0, 0, 460, 720),
            ("sta_e", 820, 0, 460, 720),
        ),
        props=(
            PropSpec("overseer_npc", "ashen_overseer_npc.png", "boss", 600, 250, 80, 96, "OVERSEER"),
        ),
        triggers=(
            TriggerSpec("exit_back_sanctum", "transition", 580, 672, 120, 48, target_map_id="palace_sunwarden_sanctum", target_x=640, target_y=90, arrow_label="v SANCTUM"),
            TriggerSpec("talk_overseer_boss", "dialogue", 570, 235, 140, 125, dialogue_id="ashen_overseer_boss_dlg", arrow_label="BOSS: OVERSEER"),
            TriggerSpec(
                "exit_to_void_approach",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="void_nexus_approach",
                target_x=640,
                target_y=990,
                required_flag="overseer_defeated",
                locked_dialogue_id="sanctum_nexus_locked",
                arrow_label="^ VOID NEXUS",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="void_nexus_approach",
        name="Void Nexus Approach",
        act=5,
        width=1280,
        height=1080,
        ambient_light=(95, 75, 155),
        ambient_particles="spores",
        combat_bg_tint=(42, 30, 76),
        paths=((580, 40, 120, 1000), (200, 490, 880, 110)),
        collisions=(
            ("vna_nw", 0, 0, 560, 470),
            ("vna_ne", 720, 0, 560, 470),
            ("vna_sw", 0, 620, 560, 460),
            ("vna_se", 720, 620, 560, 460),
        ),
        props=(
            PropSpec("void_pillar_1", "void_anchor_pillar.png", "puzzle", 210, 480, 64, 128, "ANCHOR W", light_rgb=(205, 100, 255)),
            PropSpec("void_pillar_2", "void_anchor_pillar.png", "puzzle", 608, 460, 64, 128, "ANCHOR C", light_rgb=(205, 100, 255)),
            PropSpec("void_pillar_3", "void_anchor_pillar.png", "puzzle", 1006, 480, 64, 128, "ANCHOR E", light_rgb=(205, 100, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_threshold", "transition", 580, 1032, 120, 48, target_map_id="sanctum_threshold_arena", target_x=640, target_y=90, arrow_label="v THRESHOLD"),
            TriggerSpec("dlg_void_pillar_1", "dialogue", 195, 470, 95, 145, dialogue_id="void_pillar_1_dlg", arrow_label="PILLAR 1"),
            TriggerSpec("dlg_void_pillar_2", "dialogue", 590, 450, 95, 145, dialogue_id="void_pillar_2_dlg", arrow_label="PILLAR 2"),
            TriggerSpec("dlg_void_pillar_3", "dialogue", 990, 470, 95, 145, dialogue_id="void_pillar_3_dlg", arrow_label="PILLAR 3"),
            TriggerSpec(
                "exit_to_core_gate",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="void_nexus_core_gate",
                target_x=640,
                target_y=630,
                required_flag="void_pillars_destroyed",
                locked_dialogue_id="void_core_locked",
                arrow_label="^ CORE GATE",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="void_nexus_core_gate",
        name="Singularity Core Gate",
        act=5,
        width=1280,
        height=720,
        ambient_light=(100, 80, 160),
        ambient_particles="spores",
        combat_bg_tint=(46, 32, 82),
        paths=((440, 40, 400, 640),),
        collisions=(
            ("vcg_w", 0, 0, 420, 720),
            ("vcg_e", 860, 0, 420, 720),
        ),
        props=(
            PropSpec("dawn_crystal", "dawn_ember_save_crystal.png", "puzzle", 475, 480, 48, 64, "DAWN CRYSTAL", light_rgb=(255, 220, 130)),
            PropSpec("singularity_npc", "null_singularity_npc.png", "boss", 600, 230, 80, 96, "SINGULARITY", light_rgb=(190, 90, 255)),
        ),
        triggers=(
            TriggerSpec("exit_back_approach", "transition", 580, 672, 120, 48, target_map_id="void_nexus_approach", target_x=640, target_y=90, arrow_label="v APPROACH"),
            TriggerSpec("use_dawn_crystal", "dialogue", 460, 465, 80, 95, dialogue_id="dawn_crystal_rest", arrow_label="REST CRYSTAL"),
            TriggerSpec("talk_singularity_boss", "dialogue", 570, 215, 140, 125, dialogue_id="null_singularity_boss_dlg", arrow_label="BOSS: SINGULARITY"),
            TriggerSpec(
                "exit_to_throne",
                "transition",
                580,
                0,
                120,
                48,
                target_map_id="primal_wellspring_throne",
                target_x=640,
                target_y=630,
                required_flag="singularity_defeated",
                locked_dialogue_id="void_throne_locked",
                arrow_label="^ FINAL THRONE",
            ),
        ),
    ),
    MapGreyboxSpec(
        map_id="primal_wellspring_throne",
        name="The Terraformed Throne",
        act=5,
        width=1280,
        height=720,
        ambient_light=(120, 90, 175),
        ambient_particles="spores",
        combat_bg_tint=(66, 36, 102),
        paths=((400, 140, 480, 540),),
        collisions=(
            ("pwt_w", 0, 0, 380, 720),
            ("pwt_e", 900, 0, 380, 720),
            ("pwt_n", 380, 0, 520, 120),
        ),
        props=(
            PropSpec("wellspring_halo", "primal_wellspring_halo.png", "decor", 544, 240, 192, 96, "PRIMAL HALO", solid=False, light_rgb=(210, 120, 255)),
            PropSpec("throne_nexus", "terraform_throne_nexus.png", "boss", 560, 130, 160, 128, "VAELOR THRONE"),
        ),
        triggers=(
            TriggerSpec("exit_back_core_gate", "transition", 580, 672, 120, 48, target_map_id="void_nexus_core_gate", target_x=640, target_y=90, arrow_label="v CORE GATE"),
            TriggerSpec("talk_vaelor_final", "dialogue", 540, 190, 200, 140, dialogue_id="vaelor_phase1_encounter", arrow_label="FINAL BOSS: VAELOR"),
        ),
    ),
    MapGreyboxSpec(
        map_id="aethelgard_coronation_hall",
        name="Aethelgard Coronation Hall",
        act=5,
        width=1280,
        height=720,
        ambient_light=(245, 230, 200),
        ambient_particles="dust",
        paths=((440, 80, 400, 600),),
        collisions=(
            ("ach_w", 0, 0, 420, 720),
            ("ach_e", 860, 0, 420, 720),
            ("ach_n", 420, 0, 440, 80),
        ),
        props=(
            PropSpec("epi_throne", "golden_throne_dais.png", "puzzle", 576, 120, 128, 96, "CROWN DAIS", light_rgb=(255, 225, 145)),
            PropSpec("epi_tomas", "epilogue_tomas_npc.png", "npc", 460, 420, 64, 80, "TOMAS", use_existing_npc="ciudadano_05_anciano_pipa.png"),
            PropSpec("epi_melissa_valora", "epilogue_melissa_npc.png", "npc", 740, 360, 64, 80, "MELISSA & VALORA", use_existing_npc="mago_05_maga_sacerdotisa.png"),
            PropSpec("epi_jack_lyra", "epilogue_jack_npc.png", "npc", 460, 290, 64, 80, "JACK & LYRA", use_existing_npc="guardia_08_explorador_del_bosque.png"),
        ),
        triggers=(
            TriggerSpec("exit_epilogue_to_capital", "transition", 580, 672, 120, 48, target_map_id="capital_lower_district", target_x=640, target_y=90, arrow_label="v CAPITAL"),
            TriggerSpec("dlg_epi_tomas", "dialogue", 445, 405, 95, 100, dialogue_id="epilogue_tomas_dlg", arrow_label="ELDER TOMAS"),
            TriggerSpec("dlg_epi_melissa", "dialogue", 725, 345, 95, 100, dialogue_id="epilogue_melissa_valora_dlg", arrow_label="MELISSA & VALORA"),
            TriggerSpec("dlg_epi_jack", "dialogue", 445, 275, 95, 100, dialogue_id="epilogue_jack_lyra_dlg", arrow_label="JACK & LYRA"),
            TriggerSpec("dlg_coronation_crown", "dialogue", 560, 140, 160, 120, dialogue_id="coronation_epilogue_ceremony", arrow_label="ACCEPT CROWN"),
        ),
    ),
)


def generate_act(act_number: int, force: bool = False) -> list[str]:
    generated_maps: list[str] = []
    if act_number == 1:
        specs = ACT1_MAP_SPECS
        normalize_bck_enemy_sprite("rotting_woodwose.png", "rotting_woodwose.png", (80, 80), force=force)
        normalize_bck_enemy_sprite("verdant_abomination.png", "verdant_abomination.png", (112, 112), force=force)
        promote_npc_as_enemy("guardia_01_guardia_vigilante.png", ENEMIES_DIR / "council_halberdier.png", (80, 80), force=force)
        promote_npc_as_enemy("guardia_05_explorador_encapuchado.png", ENEMIES_DIR / "council_crossbowman.png", (80, 80), force=force)
        promote_npc_as_enemy("guardia_09_capitan_real.png", ENEMIES_DIR / "council_captain_varrick.png", (80, 80), force=force)
        create_character_or_enemy_placeholder(SPRITES_DIR / "valora.png", (64, 80), "VALORA", (210, 195, 140, 245), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "valora.png", (128, 128), "VALORA", (210, 195, 140, 255), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "corin.png", (128, 128), "CORIN", (120, 130, 145, 255), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "varrick.png", (128, 128), "VARRICK", (165, 65, 65, 255), force=force)
    elif act_number == 2:
        specs = ACT2_MAP_SPECS
        for src_name, size in (
            ("mire_ghoul.png", (80, 80)),
            ("leech_husk.png", (80, 80)),
            ("possessed_grimoire.png", (80, 80)),
            ("cinder_sprite.png", (80, 80)),
            ("clockwork_flayer.png", (80, 80)),
            ("inquisitor_automaton.png", (128, 144)),
            ("penitent_zealot.png", (80, 80)),
            ("candelabra_fiend.png", (80, 80)),
            ("stareater_wisp.png", (80, 80)),
            ("comet_stalker.png", (80, 80)),
            ("void_mirror.png", (80, 80)),
            ("celestial_hermit.png", (112, 112)),
            ("rift_warden.png", (128, 144)),
        ):
            normalize_bck_enemy_sprite(src_name, src_name, size, force=force)
        create_character_or_enemy_placeholder(ENEMIES_DIR / "inquisitor_solarius.png", (128, 144), "SOLARIUS", (185, 85, 45, 245), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "solarius.png", (128, 128), "SOLARIUS", (185, 85, 45, 255), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "rift_warden.png", (128, 128), "RIFT\nWARDEN", (145, 85, 210, 255), force=force)
    elif act_number == 3:
        specs = ACT3_MAP_SPECS
        normalize_bck_enemy_sprite("cathedral_imp.png", "cathedral_imp.png", (80, 80), force=force)
        normalize_bck_enemy_sprite("belltower_gargoyle.png", "belltower_gargoyle.png", (80, 80), force=force)
        normalize_bck_enemy_sprite("crimson_gargoyle.png", "crimson_gargoyle.png", (128, 144), force=force)
        normalize_bck_enemy_sprite("chorus_of_damned.png", "chorus_of_damned.png", (80, 80), force=force)
        normalize_bck_enemy_sprite("blind_archbishop.png", "high_prelate_aldric.png", (128, 144), force=force)
        create_character_or_enemy_placeholder(ENEMIES_DIR / "high_inquisitor_malcor.png", (128, 144), "INQUISITOR\nMALCOR", (175, 60, 70, 245), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "malcor.png", (128, 128), "MALCOR", (175, 60, 70, 255), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "high_prelate.png", (128, 128), "ALDRIC", (195, 175, 220, 255), force=force)
    elif act_number == 4:
        specs = ACT4_MAP_SPECS
        for src_name, size in (
            ("drowned_skulls.png", (80, 80)),
            ("tide_gravekeeper.png", (80, 80)),
            ("retching_alchemist.png", (80, 80)),
            ("drowned_patriarch.png", (128, 144)),
            ("crypt_lurker.png", (80, 80)),
            ("amalgam_of_veins.png", (80, 80)),
            ("scylla_bone_weaver.png", (112, 112)),
            ("carrion_behemoth.png", (128, 144)),
            ("hemomancer_acolyte.png", (80, 80)),
            ("sanguine_thrall.png", (80, 80)),
            ("baroness_vespera.png", (128, 144)),
        ):
            normalize_bck_enemy_sprite(src_name, src_name, size, force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "garrick.png", (128, 128), "GARRICK", (135, 145, 170, 255), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "vaelor_human.png", (128, 128), "VAELOR", (145, 85, 175, 255), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "vespera.png", (128, 128), "VESPERA", (155, 65, 95, 255), force=force)
    elif act_number == 5:
        specs = ACT5_MAP_SPECS
        normalize_bck_enemy_sprite("ashen_overseer.png", "ashen_overseer.png", (128, 144), force=force)
        normalize_bck_enemy_sprite("null_singularity.png", "null_singularity.png", (128, 144), force=force)
        normalize_bck_enemy_sprite("chronomancer_praetor.png", "vaelor_astral_regent.png", (128, 144), force=force)
        normalize_bck_enemy_sprite("devouring_constellation.png", "devouring_constellation.png", (128, 144), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "ashen_overseer.png", (128, 128), "ASHEN\nOVERSEER", (130, 85, 95, 255), force=force)
        create_character_or_enemy_placeholder(PORTRAITS_DIR / "vaelor_astral.png", (128, 128), "VAELOR\nASTRAL", (115, 65, 195, 255), force=force)
    else:
        specs = ()

    for spec in specs:
        map_dir = MAPS_DIR / spec.map_id
        map_dir.mkdir(parents=True, exist_ok=True)
        _draw_greybox_map_background(spec, map_dir / "background.png", force=force)
        _draw_collision_overlay(spec, map_dir / "collision_overlay.png", force=force)
        _write_map_json(spec, map_dir / "map.json", force=force)
        _draw_combat_bg_placeholder(spec, force=force)
        generated_maps.append(spec.map_id)
    return generated_maps


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate non-destructive greybox maps and placeholder assets.")
    parser.add_argument("--act", type=int, default=1, help="Act number to generate (currently 1).")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files (disabled by default).")
    args = parser.parse_args()
    maps = generate_act(args.act, force=args.force)
    print(f"Generated Act {args.act} greybox assets for maps: {', '.join(maps)}")


if __name__ == "__main__":
    main()
