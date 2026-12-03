---
name: aethelgard-asset-guide
description: >-
  Complete visual asset creation and technical integration guide for The Rise of
  Aethelgard. Use whenever generating, editing, slicing, or integrating 16-bit
  SNES/HD-2D pixel art sprites, characters, cast/attack poses, NPCs, enemies,
  skill VFX, maps, collision overlays, props, combat backgrounds, portraits, or
  UI/status icons.
---

# The Rise of Aethelgard — Visual Asset & Art Direction Guide

This skill is the authoritative reference for creating, exporting, and wiring **all visual assets** in *The Rise of Aethelgard*. Every pixel dimension, directory convention, and code loader behavior documented below is enforced by the engine.

---

## 1. Art Style & Visual Direction (16-Bit SNES Classic RPG / HD-2D)

- **Aesthetic Era:** Late 16-bit SNES RPG (*Chrono Trigger*, *Final Fantasy VI*, *Tales of Phantasia*) enhanced with modern HD-2D lighting (*Octopath Traveler*): crisp pixel clusters, rich painterly shading, atmospheric contrast, and zero blurry anti-aliased edges.
- **Pixel Discipline:**
  - **Crisp pixel art only:** No soft airbrush gradients, no painterly smear, no pillow shading, no anti-aliased outer halos against white/black.
  - **Outlines:** Deep tinted dark outlines (dark plum/charcoal/mahogany `#18121e`–`#281e2c`, never harsh pure `#000000` unless deep shadow) for readability against dark mossy/cavern backgrounds.
  - **Lighting & Shading:** Consistent top-left directional key light (`~45°`) with 3–4 value ramps per material, rim highlights on armor/crystals/foliage, and subtle purple/teal ambient bounce in corrupted zones (*Rooted Hollows*).
  - **Transparency:** All sprites, portraits (if circular/framed), props, VFX, and icons **MUST** be exported as **32-bit RGBA PNG** with **true alpha transparency** (`alpha = 0` background — never baked white, black, or checkerboard backgrounds).
  - **Color Harmony by Zone:**
    - *Sunvale Village:* Warm golden sunlight, timber browns, mossy stone, terracotta roofs, emerald grass.
    - *Briarwood Verge:* Twilight forest greens, muted teal mist, earthy bark, thorny vines, dappled moonlight.
    - *Rooted Hollows:* Deep subterranean slate/indigo, glowing amethyst/magenta corruption crystals, bioluminescent spores, gnarled dark roots.

---

## 2. Strict Sprite Dimensions & Facing Rules

All character, NPC, and enemy sprites **MUST** match these exact pixel dimensions. `map_editor.py` stamps props at 1:1 native pixel size, and `CombatView` scales combat sprites uniformly with `pixel_scale = 2.0 * min(sx, sy)` (`1280×720` reference).

| Category | Exact Cell / Image Size (`W × H`) | Facing Direction | Examples |
| :--- | :--- | :--- | :--- |
| **Child NPC** | `64×64` | Front / 3-4 overworld | `nino_*.png`, `nina_*.png` |
| **Adult NPC / Playable Character (Battle Idle)** | `64×80` | **Facing Left** (`←`) in combat | `rowan.png`, `rachel.png`, `lyra.png`, `caelen.png`, `melissa.png`, `jack.png` |
| **Walk Sheet Frame (Overworld)** | `64×80` per cell | 4-directional (`down`, `left`, `right`, `up`) | `assets/sprites/characters/<char_id>/walk/*.png` |
| **Cast / Attack Pose Frame (Combat)** | `80×96` (recommended, padded) or `64×80` per cell | **Facing Left** (`←`) | `assets/sprites/characters/<char_id>/attack/` |
| **Large NPC / Large Character** | `80×96` | Front / 3-4 overworld | Bulky armored NPCs or tall figures |
| **Normal Enemy (`MINION`)** | `80×80` | **Facing Right** (`→`) in combat | `thornvein_creeper.png`, `root_crawler.png`, `corrupt_bloom.png`, `crystal_viper.png`, `root_wraith.png`, `shadow_fungus.png` |
| **Elite Enemy (`ELITE`)** | `112×112` | **Facing Right** (`→`) in combat | `mandragora_matron.png`, `malignant_belladonna.png`, `corrupt_geomancer_elite.png`, `root_guardian_elite.png` |
| **Boss Enemy (`BOSS`)** | `128×144` | **Facing Right** (`→`) in combat | `root_goliath.png`, `corpse_treant.png` |
| **Skill VFX / Projectile Frame** | `64×80` (or `48×48`–`96×96`) | **Shooting Left** (`←`) for party skills | `assets/sprites/effects/<effect_id>/` |
| **Character Portrait** | `64×64` or `128×128` (square) | Front / 3-4 bust | `assets/portraits/<char_id>.png` |
| **Status Icon** | `24×24` | Centered badge | `assets/sprites/status/<status>.png` |

> **Combat Facing Rule:** Party members stand on the **right** side of the battle arena and **face left** (`←`). Enemies stand on the **left** side and **face right** (`→`). **ALL directional player-skill VFX** — projectiles, arrows, slashes, cleaves, thrusts, sweeps, waves, cones, and diagonal rains/barrages — **MUST travel or arc right-to-left (`←` / `↙`)**, with slash arcs opening to the left `(` and striking from the party member (right) toward the enemy (left). When an enemy casts a registered VFX, `CombatView` mirrors `flip_x` automatically if `flip_for_enemy=True`.

---

## 3. Directory Layout & How Every Asset Is Loaded in Code

### A. Playable Characters & Walk / Cast / Attack Poses
- **Battle Idle Sprite:** `assets/sprites/<char_id>.png` (`64×80` RGBA, facing left).
  - Loaded by `EnemySpriteManager.get_character_sprite()` in `src/frontends/pygame_ce/combat_animator.py` (uses `CHAR_CLASS_ALIASES` as fallback if `<char_id>.png` is missing).
  - Rendered at `pixel_scale = 2.0 * min(sx, sy)` (`128×160` on a `1280×720` screen) with bottom-center anchoring (`anchor_bottom_center=True`).
- **Portraits:** `assets/portraits/<speaker_id>.png`
  - Loaded by `EnemySpriteManager.get_portrait()` and displayed in `DialogueView`, `MenuView`, `PartyView`, and `SkillTreeView`.
- **Overworld Walk Sheets:** `assets/sprites/characters/<char_id>/walk/` (each frame `64×80` RGBA).
  - Loaded by `HD2DRenderer._init_character_animations()` in `src/frontends/pygame_ce/hd2d_renderer.py`.
- **Combat Cast & Attack Poses:** `assets/sprites/characters/<char_id>/attack/` (`80×96` recommended or `64×80` RGBA per frame, facing left; rendered at the same uniform `pixel_scale` with `anchor_bottom_center=True`).
  - `EnemySpriteManager` automatically discovers sequences in priority order:
    1. **Numbered frames:** `<pose>_00.png`, `<pose>_01.png`, ... (e.g. `cast_00.png..07.png`, `attack_00.png..07.png`, or `<ability_id>_00.png..`).
    2. **Auto-sliced spritesheet:** `<pose>_<cols>x<rows>.png` (e.g. `cast_8x1.png`, `attack_4x2.png`). Sliced row-by-row, left-to-right in memory.
    3. **Single static pose:** `<pose>.png` (e.g. `cast.png` or `attack.png`).
  - Lookup order during combat (`CombatView._trigger_attacker_animation()`):
    - For skills (`caster_anim="spell"` or any skill when `cast` frames exist): looks for `<ability_id>` first, then falls back to `cast`.
    - For basic attacks (`caster_anim="lunge"`): looks for `<ability_id>` / `attack`; if none exist on disk, falls back cleanly to the idle battle sprite with a procedural lunge (`offset_x`).

### B. Enemies
- **Path:** `assets/sprites/enemies/<template_id>.png` (and optional corpse/prop sprites `corpse_<name>.png`).
- **Loader:** `EnemySpriteManager.get_sprite()` in `src/frontends/pygame_ce/combat_animator.py` checks `<sprite_id>.png`, `SPRITE_ALIASES`, and normalized name variants.
- **Scale & Display:** Rendered with `pixel_scale = 2.0 * min(sx, sy)` (`anchor_bottom_center=True`). Above each living enemy, `CombatView` renders `(<level>) <name>` and an HP bar clamped below the top banner (`bar_y >= 86 * sy`).

### C. Skill VFX & Projectiles (`assets/sprites/effects/<effect_id>/`)
- **Supported File Formats** (identical auto-loader to character poses):
  - Numbered PNGs: `<prefix>_00.png`, `<prefix>_01.png`, ... (e.g. `charge_00..07.png`, `projectile_00..07.png`).
  - Auto-sliced grids: `<prefix>_<cols>x<rows>.png` (e.g. `buff_4x2.png`, `impact_8x1.png`).
  - Single frame: `<prefix>.png`.
- **Declarative Wiring (`src/frontends/pygame_ce/skill_vfx.py`):**
  Register `SkillVFXConfig` in `SKILL_VFX_REGISTRY["<ability_id>"]`:
  - `effect_id`: folder name under `assets/sprites/effects/`.
  - `caster_anim`: `"lunge"`, `"spell"`, or `"none"`.
  - `total_duration`: `1.50` seconds (synchronized with the centered action-name banner fade-in `0.20 s` and fade-out `0.30 s`).
  - `impact_time`: timestamp (relative to animation start) when damage/healing/buffs, white hit-flash, hurt recoil, and floating numbers trigger.
  - `phases`: tuple of `VFXPhase` objects:
    - `prefix`: file prefix (`"charge"`, `"projectile"`, `"buff"`, `"impact"`, `"slash"`, `"aura"`).
    - `placement`:
      - `"caster"` — anchored at caster (`offset` applied; mirrored on `X` if enemy casts and `flip_for_enemy=True`).
      - `"projectile_to_target"` — travels from caster `+ offset` to each target `(tx + 24, ty - 54)` with optional `arc_height`.
      - `"target_each"` — spawns one simultaneous instance on **every** target (ideal for party-wide buffs like Rowan's `DEF UP`, AoE heals, or multi-target spells).
      - `"target_group_center"` — spawns one centered instance over the centroid of all targets (ideal for massive AoE explosions).
    - `start_time`, `duration`, `frame_count` (`None` = auto-detected), `offset`, `arc_height`, `scale`, `flip_for_enemy`.

### D. Maps, Collision Overlays & Overworld Props
- **Map Folder:** `assets/maps/<map_id>/`
  - `background.png` (or `<map_id>.png`): Top-down / 3/4 SNES overworld map image. Recommended canvas: **`1280×720`** (or larger multi-screen dimensions; `1280×720` fits `16:9` natively).
  - `foreground.png` (optional): Overhead canopy/arch layer drawn above the player/NPCs.
  - `collision_overlay.png`: Debug overlay generated by `python -m src.tools.generate_collision_overlay`.
  - `map.json`: Authoritative map metadata (`spawn`, `colliders`, `lights`, `triggers`, `props`).
- **Props (`assets/sprites/npcs/*.png` and `assets/sprites/props/*.png`):**
  - Placed via `python -m src.tools.map_editor` (`[5] NPC / Sprite Prop`).
  - Stamped at **exact native image dimensions** (`w × h` in pixels, no automatic downscaling/upscaling).
  - Rendered Y-sorted by `HD2DRenderer.draw_prop()` with a ground drop shadow.

### E. Combat Backgrounds
- **Path:** `assets/backgrounds/combat/<map_id>/combat_background_01.png`, `combat_background_02.png`, ...
- **Recommended Size:** **`1280×720`** (`16:9`, opaque RGB/RGBA PNG).
- **Loader:** `CombatBackgroundManager.get_random_background()` (`src/frontends/pygame_ce/combat_background.py`) scans `assets/backgrounds/combat/<map_id>/` for any `.png` containing `"combat_background"` in the filename, scales to viewport if needed, and picks one at random per encounter.
  - **Composition Tip:** Keep the upper `y = 0..130` band relatively uncluttered (top announcement banner sits at `y=14..62` and action-name banner sits at `y=82..120`) and leave clear ground footing around `y = 330..480` on the left (enemies) and `y = 330..470` on the right (party).

### F. Status Icons & UI Assets
- **Status Icons:** `assets/sprites/status/status_<status_name>.png` (`24×24` RGBA PNG).
  - 15 statuses: `poison`, `bleed`, `burn`, `stun`, `blind`, `vulnerable`, `weaken`, `regeneration`, `attack_up`, `fortify`, `haste`, `thorns`, `shield`, `crit_up`, `magic_defense_up`.
  - Loaded by `get_status_icon()` in `src/frontends/pygame_ce/ui_manager.py`.

---

## 4. PixelLab MCP Workflow & Free-Plan Economy

For `64×80` playable characters, poses, enemies, and icons, **native pixel-by-pixel output** is required so 1 px dark internal separation lines match `rowan.png`, `rachel.png`, `melissa.png`, and `lyra.png`. Avoid downscaling high-resolution AI JPEGs with `HAMMING`/`LANCZOS`, which washes out internal outlines.

- **Economy Priority (Free/Trial Plan):**
  1. **0 generations (free):** Local Python/Pillow scripts (binary alpha `alpha ∈ {0, 255}`, integer pixel translation, tiny 1 px eye/sparkle fixes), `pixelart_workbench`, `get_upload_url`, `wait_for_jobs`, `get_image`.
  2. **1 generation (default):**
     - `image_to_pixelart` — convert a free concept image to exact native sprite size (`output_width`, `output_height`).
     - `create_image_pixen` / `create_image_pixflux` — standalone sprites, icons, props, or `init_image_url` variations.
     - `edit_image_pixen` — derive combat poses (`attack.png`, `cast.png`) or targeted edits from an approved idle sprite.
  3. **> 1 generation (`*_pro_flash` 5–9 gens, `create_image_pro` / `edit_image` 10–25 gens):** Always state the exact cost and remaining `get_balance` quota and obtain **explicit user approval** before queuing the job.
- **Reference Uploads & Native Integrity:**
  - Upload local reference PNGs via `get_upload_url` (`upload:<id>`) instead of large inline base64 payloads.
  - Never resample/resize a native PixelLab sprite; use pure integer pixel shifts for bottom-center grounding (`y = 78–79`) and verify `semi_alpha == 0`.

### Combat Pose Recipe (`attack.png` & `cast.png` — 2 Gens Total)

Editing a tight `64×80` idle sprite directly causes `edit_image_pixen` to shrink the character (~25–30%) to fit lunges or raised weapons. Because `CombatView` renders idle and action poses at the same uniform `pixel_scale` with `anchor_bottom_center=True`, always use this proportion-locked workflow:

1. **Transparent-Pad Idle to `80×96` (0 gens, ZERO rescaling):** Paste `assets/sprites/<char_id>.png` (`64×80`) onto a transparent `80×96` RGBA canvas at `(x=8, y=16)` (`+8 px` left/right, `+16 px` overhead headroom, boots at `y=95`, horizontal center `x=40`).
2. **Upload via `get_upload_url` (0 gens):** Upload the padded `80×96` PNG to get `upload:<id>`.
3. **Generate Sequentially with `edit_image_pixen` (1 gen each = 2 gens total):**
   - Free plan allows **1 concurrent job at a time** — wait (`wait_for_jobs`) for `attack.png` to finish before queueing `cast.png`.
   - Pass `width=80`, `height=96`, `no_background=true`, `image_url="upload:<id>"`, and keep `description` **≤ 500 characters**.
   - Explicitly instruct: *"Keep the EXACT same character height, head size, boot level, and pixel scale (do NOT shrink)"*, facing LEFT (`←`), no ground shadow.
4. **Local Cleanup & Proportion QA (0 gens):**
   - Binarize alpha (`alpha >= 128 -> 255`, else `0` → `semi_alpha == 0`).
   - Ground boots at `y = 95` with **pure integer vertical shift only** (never resample/resize).
   - Save to `assets/sprites/characters/<char_id>/attack/{attack,cast}.png` and verify stature on a `4×`/`8×` comparison sheet with horizontal reference lines at idle hat/head top, eye level, and boot sole (`y = 95`).

### Skill VFX Recipe (`vfx_workbench` — 0 Generations While Free)

As long as PixelLab's `vfx_workbench` remains free (`0` generations) on the active plan, use it as the default pipeline for animated combat skill VFX (`charge`, `projectile`, `buff`, `impact`):

1. **Start Standalone (0 gens):** Call `vfx_workbench(argv=["start"])` **without `--sprite`** so exported frames are pure transparent overlays usable on any combatant. *(If `vfx_workbench` ever stops being free, pause and check cost with the user instead of silently falling back to paid tools.)*
2. **Compose Parts & Palette:** Add tuned parts via `add_part` using only valid ramp names (`arcane`, `blood`, `electric`, `fire`, `frost`, `holy`, `nature`, `poison`, `shadow`, `smoke`, `water`) or explicit `["#rrggbb", ...]` hex lists. Set `opacity` (`0.65–0.85`) on wide domes/columns/clouds so the target sprite stays readable.
3. **Retime to 8 Frames One-Shot & Fit Cell Size Before Export:**
   - Patch via `render`: `{"patch": [{"op": "retime", "frames": 8}, {"op": "set", "path": "loop", "value": false}]}`.
   - Do **not** patch top-level `width`/`height` (rejected by schema); if the rendered span exceeds the target cell (`80×80` standard or `160×160` AoE/ultimate), shrink inside `vfx_workbench` via `{"op": "scale", "factor": ...}` before exporting.
4. **Export & Pack to `4×2` Without Resampling (0 gens):**
   - Export with `vfx_workbench(argv=["<step_id>", "export", "--name", "<skill_id>"])` and download `<slug>.png` from the returned URL.
   - **Check facing direction (`←` / `↙`) before packing:** Many `vfx_workbench` directional parts (`heavy_slash`, `slash_trail`, `dash_slash`, `combo_slash`, `cross_slash`, `spin_slash`, `thrust_streak`, `wave_slash`, `arrow_volley`, `fire_bolt`, `ice_lance`, `magic_orb`, `blaster_bolt`, `breath_cone`, `flame_jet`) default to left-to-right (`→` / `↘`). Whenever a directional part moves/arcs `→` or `↘`, apply lossless `frame.transpose(Image.FLIP_LEFT_RIGHT)` to every frame when packing so it strikes/travels strictly **right-to-left (`←` / `↙`)**. Do **not** flip radially symmetric buffs, auras, or charges.
   - Slice all 8 frames using the exact exported `fw × fh` cell dimensions and center each frame with integer padding/cropping (never resample!) into:
     - **`320×160` (`4×2` of `80×80`)** for standard `charge_4x2.png`, `projectile_4x2.png`, `buff_4x2.png`, `impact_4x2.png`.
     - **`640×320` (`4×2` of `160×160`)** for massive AoE / Ultimate `impact_4x2.png`.
5. **Wire & Verify:** Register `SkillVFXConfig` in `src/frontends/pygame_ce/skill_vfx.py` (`SKILL_VFX_REGISTRY`), assert `EnemySpriteManager().get_effect_frame_count(effect_id, prefix) == 8`, inspect a dark-background QA preview (confirming `←` / `↙` direction on all directional VFX), run `pytest -q` + `ruff check src tests`, and confirm `0` generations spent via `get_balance`.

---

## 5. Quick Checklist Before Committing New Assets

1. **RGBA transparency verified** (no white/black matte boxes or stray alpha fringe pixels).
2. **Exact dimensions** match Section 2 (`64×64`, `64×80`, `80×96`, `80×80`, `112×112`, `128×144`, `1280×720`, `24×24`).
3. **Correct facing direction** (party & **all** directional player-skill VFX — projectiles, slashes, cleaves, thrusts, waves, and diagonal rains — face/travel **left** `←` / `↙`; enemies face **right** `→`).
4. **No `pygame` imports** introduced in `src/data/` or `src/core/` (verified by `tests/test_architecture_boundary.py`).
5. Run `python -m pytest -q` and `python -m ruff check src tests` after adding/wiring assets.
