# Fase 0 — Baseline Técnico, Contratos Congelados y Mapa de Dependencias

> **Referencia:** [ROADMAP_REFACTOR.md](ROADMAP_REFACTOR.md) (Fase 0 — Preparación y control de riesgo)  
> **Baseline de código:** rama `main` (`1e5c6ba`), `73` módulos Python en `src/` (`~32,273 LOC`), `63` mapas JSON, `231` tests existentes antes de la suite de Fase 0.

---

## 1. Inventario técnico de módulos críticos (deuda técnica × frecuencia de cambio)

Ordenado por impacto combinado (**frecuencia de cambio en `git log` × tamaño/complejidad**):

| Módulo | Commits (churn) | LOC | Clases | Funcs | Func más larga (LOC) | Fan-out / Fan-in | Deuda principal | Fase objetivo |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| `src/frontends/pygame_ce/views/combat_view.py` | 9 | 1,529 | 1 | 37 | `_rebuild_ui` (313) | 15 / 1 | Mezcla menús, VFX, animaciones y 20+ flags/diálogos de victoria de jefes en `handle_event()` | Fase 1 |
| `src/frontends/pygame_ce/views/dialogue_view.py` | 12 | 905 | 1 | 18 | `_execute_action_trigger` (166) | 11 / 1 | 52 tablas de guardas/encuentros y ejecución directa de triggers de dominio en la vista | Fase 1 |
| `src/frontends/pygame_ce/views/menu_view.py` | 2 | 1,758 | 1 | 40 | `_rebuild_ui` (141) | 8 / 1 | 7 pestañas completas + uso de ítems + equipamiento + guardado en una sola clase | Fase 1 |
| `src/frontends/pygame_ce/views/exploration_view.py` | 6 | 560 | 1 | 15 | `update` (145) | 13 / 1 | Colisiones, triggers, encuentros aleatorios, HUD y overlays acoplados | Fase 1 |
| `src/frontends/pygame_ce/skill_vfx.py` | 12 | 1,425 | 2 | 1 | — | 0 / 0* | Catálogo declarativo de VFX muy extenso dentro de capa frontend | Fase 2 / 4 |
| `src/data/items.py` | 6 | 1,420 | 2 | 0 | — | 3 / 8 | Define `ItemType`/`ItemDefinition` e importa `sidequests_*_data` al pie (`# noqa: E402`), creando ciclo real | Fase 2 |
| `src/data/dialogues.py` | 11 | 983 | 0 | 1 | — | 9 / 1 | Catálogo extenso que agrega 8 submódulos; falla al importarse aislado por el ciclo de `items.py` | Fase 2 |
| `src/data/enemies.py` | 9 | 600 | 0 | 4 | `generate_encounter_for_map` (119) | 9 / 2 | Agregador + lógica de encuentros/escalado; falla al importarse aislado por el ciclo de `items.py` | Fase 2 |
| `src/data/quests.py` | 6 | 219 | 0 | 0 | — | 8 / 1 | Agregador de quests; afectado por el ciclo de `items.py` en import aislado | Fase 2 |
| `src/systems/combat/round_combat.py` | 5 | 681 | 3 | 18 | `_execute_action` (337) | 9 / 3 | Resolución de ataques, habilidades, ítems, estados y contadores en un método monolítico | Fase 1 / 4 |
| `src/core/session.py` | 6 | 198 | 1 | 11 | `restore_from_memento` (48) | 10 / 9 | Mayor grado total (`19`); mezcla party, quests, skill trees, guardado y atributos dinámicos no declarados (`pending_dialogue_id`, `pending_map_transition`) | Fase 3 |
| `src/tools/generate_greybox_assets.py` | 2 | 2,552 | 3 | 13 | `generate_sidequest_phase` (389) | 0 / 0 | Script monolítico de generación de mapas, sprites y parcheo de JSON | Fase 2 / 4 |
| `src/tools/map_editor.py` | 6 | 1,542 | 1 | 46 | — (152) | 0 / 0 | Herramienta visual monolítica (baja prioridad frente a runtime) | Post-Fase 4 |

*\*Nota: `skill_vfx.py` se importa desde `combat_view.py` y `build_vfx_debugger.py` (el recuento AST excluye imports relativos o condicionales fuera de `src/`).*

---

## 2. Mapa básico de dependencias

### Arquitectura por capas (estado actual)

```mermaid
flowchart TD
    subgraph Core["src/core (Orquestación y Persistencia)"]
        events["core.events"]
        fsm["core.fsm"]
        persistence["core.persistence"]
        save_mgr["core.save_manager"]
        session["core.session"]
    end

    subgraph Entities["src/entities (Modelos puros)"]
        actor["entities.actor"]
        character["entities.character"]
        enemy["entities.enemy"]
        party["entities.party"]
    end

    subgraph Data["src/data (Catálogos declarativos)"]
        abilities["data.abilities"]
        items["data.items"]
        classes["data.classes"]
        characters["data.characters"]
        enemies["data.enemies"]
        quests["data.quests"]
        dialogues["data.dialogues"]
        story["data.story.*"]
    end

    subgraph Systems["src/systems (Motores de dominio)"]
        combat["systems.combat.round_combat"]
        quest_mgr["systems.quests.quest_manager"]
        map_data["systems.exploration.map_data"]
        encounter["systems.exploration.encounter_system"]
        shop_sys["systems.shop.shop_system"]
        skill_tree["systems.progression.skill_tree"]
    end

    subgraph Frontend["src/frontends/pygame_ce (Presentación + fugas de dominio)"]
        app["app.PygameApp"]
        views["views/* (title, exploration, combat, menu, dialogue, party, shop)"]
        renderer["hd2d_renderer / combat_animator / ui_manager / music_engine"]
    end

    app --> views
    views --> session
    views --> combat
    views --> map_data
    views --> dialogues
    views --> enemies
    views --> items
    views --> renderer

    session --> fsm
    session --> events
    session --> save_mgr
    session --> party
    session --> quest_mgr
    session --> skill_tree
    session --> characters
    fsm -. TYPE_CHECKING .-> session

    combat --> party
    combat --> enemy
    combat --> abilities
    combat --> items
    quest_mgr --> quests
    quest_mgr --> events

    enemies --> story
    quests --> story
    dialogues --> story
    items <==> story
```

### Módulos con mayor acoplamiento

- **Mayor Fan-In (más dependidos — cualquier cambio de contrato tiene alto radio de impacto):**
  1. `src.entities.actor` (`in=16`, `out=0`)
  2. `src.entities.enemy` (`in=12`, `out=1`)
  3. `src.core.fsm` (`in=10`, `out=1`)
  4. `src.systems.dialogue.dialogue_models` (`in=10`, `out=0`)
  5. `src.systems.quests.quest_models` (`in=10`, `out=0`)
  6. `src.core.session` (`in=9`, `out=10`)
  7. `src.data.items` (`in=8`, `out=3`)
  8. `src.frontends.pygame_ce.music_engine` (`in=8`, `out=5`)
  9. `src.frontends.pygame_ce.ui_manager` (`in=8`, `out=1`)
  10. `src.core.events` (`in=7`, `out=0`)

- **Mayor Fan-Out (mayores consumidores de dependencias — principales candidatos a desacoplar):**
  1. `src.frontends.pygame_ce.views.combat_view` (`out=15`)
  2. `src.frontends.pygame_ce.views.exploration_view` (`out=13`)
  3. `src.frontends.pygame_ce.app` (`out=11`)
  4. `src.frontends.pygame_ce.views.dialogue_view` (`out=11`)
  5. `src.core.session` (`out=10`)
  6. `src.data.dialogues` (`out=9`), `src.data.enemies` (`out=9`), `src.systems.combat.round_combat` (`out=9`)

### Ciclos de dependencia registrados (SCCs por algoritmo de Tarjan)

1. **Ciclo REAL en tiempo de ejecución (bloqueante para Fase 2):**
   - `src.data.items` ↔ `src.data.story.sidequests_wave2_data`
   - `src.data.items` ↔ `src.data.story.sidequests_world_data`
   - *Síntoma verificado:* `import src.data.enemies`, `import src.data.quests` o `import src.data.dialogues` en un proceso limpio lanzan `ImportError` si `src.data.items` no se importó primero.
2. **Ciclo únicamente de tipado (sin impacto en runtime):**
   - `src.core.fsm` ↔ `src.core.session` (`fsm.py` importa `GameSession` bajo `if TYPE_CHECKING:`).

### Hallazgos referenciales registrados para resolver en Fase 2
- `ENEMY_TEMPLATES["flayed_duelist"]["abilities"]` referencia `"shadow_step"` (ausente en `ABILITY_REGISTRY`).
- `CLASS_REGISTRY["inquisitor"].starting_abilities` referencia `"penance_strike"` y `"dark_communion"` (ausentes en `ABILITY_REGISTRY`).

---

## 3. Contratos públicos congelados para Fases 1–4

Durante las refactorizaciones siguientes, los siguientes contratos públicos **permanecen congelados** (o deben conservar fachada/adaptador de compatibilidad hasta migrar todos los consumidores y tests):

1. **`GameSession` (`src/core/session.py`):**
   - Métodos públicos: `initialize_new_game()`, `transition_to(target_mode)`, `rest_at_inn(cost=50)`, `has_character(char_id)`, `unlock_character(char_id, skill_points_bonus=0)`, `create_memento(slot_id=1)`, `restore_from_memento(memento)`, `save_game(slot_id=1)`, `load_game(slot_id=1)`.
   - Propiedades/atributos públicos: `current_mode`, `party`, `skill_trees`, `quest_manager`, `event_bus`, `save_manager`, `map_id`, `player_x`, `player_y`, `player_pixel_x`, `player_pixel_y`, `play_time_seconds`, `combat`, `pending_act_intro_id`, `pending_shop_id`.
   - Atributos de coordinación usados por vistas (a formalizar en Fase 3): `pending_dialogue_id`, `pending_map_transition`, `_needs_exploration_sync`.
2. **`StateMachine` y `GameMode` (`src/core/fsm.py`):**
   - Enum `GameMode`: `TITLE`, `EXPLORATION`, `COMBAT`, `DIALOGUE`, `MENU`, `PARTY`, `SHOP`, `GAME_OVER`, `VICTORY`.
   - Matriz de transiciones válidas (p. ej. `COMBAT` → `{EXPLORATION, GAME_OVER, VICTORY}`, `DIALOGUE` → `{EXPLORATION, COMBAT, PARTY, SHOP}`, `MENU` → `{EXPLORATION, TITLE}`, `PARTY` → `{EXPLORATION, DIALOGUE}`, `SHOP` → `{EXPLORATION}`).
3. **Persistencia (`SaveManager`, `SaveMemento`, `StorageBackend`):**
   - Formato JSON serializado de `SaveMemento.to_dict()` / `from_dict()` y métodos `save_game(memento, slot_id)`, `load_game(slot_id)`, `get_slot_summary(slot_id)`, `delete_slot(slot_id)`.
   - Recuperación segura de guardados corruptos (retorna `None`, rellena `last_load_error`).
4. **Combate (`RoundCombat`, `CombatPhase`, `CombatAction`, `ActionType`):**
   - Métodos públicos: `queue_player_action(action)`, `cancel_last_player_action()`, `step_next_action()`, `active_input_character`, `living_party`, `living_enemies`, `phase`.
5. **Misiones (`QuestManager`):**
   - Métodos públicos: `start_quest`, `initialize_auto_quests`, `is_quest_active`, `is_quest_completed`, `is_step_active`, `is_step_completed`, `get_current_step`, `get_tracked_quest`, `set_tracked_quest`, `on_dialogue_started`, `on_dialogue_choice`, `on_dialogue_finished`, `on_player_moved`, `on_enemy_defeated`, `on_inventory_changed`, `on_flag_set`, `to_dict`, `load_dict`.
6. **Frontend (`PygameApp` y ciclo de vida de vistas):**
   - `PygameApp(session=..., music_engine=..., headless=True)` con `views: dict[GameMode, View]`, `handle_events()`, `update(dt)`, `draw()`, `toggle_fullscreen()`.
   - Interfaz común de vistas: `on_enter()`, `on_exit()`, `handle_event(event)`, `update(dt)`, `draw(surface)` (y `on_resize(width, height)` donde aplique).
7. **Registros de datos (`src/data/*`):**
   - `ITEM_REGISTRY`, `ABILITY_REGISTRY`, `CLASS_REGISTRY`, `CHARACTER_TREES`, `ENEMY_TEMPLATES`, `QUEST_REGISTRY`, `DIALOGUE_REGISTRY`, `get_dialogue_tree(tree_id)`, `create_character(...)`, `create_enemy(...)`, `generate_encounter_for_map(...)`.

---

## 4. Suite mínima de regresión de Fase 0

Implementada en [tests/test_refactor_phase0_smoke.py](../tests/test_refactor_phase0_smoke.py), cubriendo los 5 flujos obligatorios del roadmap más la congelación de contratos públicos:

1. **Arranque headless del juego (`PygameApp`):** inicialización en `GameMode.TITLE`, renderizado de frames y validación del ciclo de vida de las 7 vistas.
2. **Menú principal y menú de campamento (`TitleView` + `MenuView`):** inicio de nueva partida vía teclado desde `TitleView`, apertura de `MenuView` con `ESC`, recorrido completo de todas las pestañas (`Roster` → `Return`) y retorno limpio a `EXPLORATION`.
3. **Combate básico completo (`RoundCombat` + `CombatView`):** flujo completo desde entrada en `COMBAT`, introducción de comandos por teclado (`Attack`/`Defend`), ejecución de rondas hasta `VICTORY`, confirmación de victoria y retorno a `EXPLORATION` con EXP/oro otorgados.
4. **Carga y guardado de sesión en disco (`FileStorageBackend` + `SaveManager` + `GameSession`):** persistencia real a disco en directorio temporal (`tmp_path`) preservando mapa, coordenadas en píxeles, oro, inventario, flags, skill points y progreso de misiones, además de manejo de archivo corrupto con backup `.corrupt.json`.
5. **Transiciones entre todas las pantallas (`PygameApp`):** recorrido real `TITLE → EXPLORATION → DIALOGUE → EXPLORATION → MENU → EXPLORATION → PARTY → EXPLORATION → SHOP → EXPLORATION → COMBAT → EXPLORATION → TITLE` con `update()`, `draw()` y `on_resize()` sin fugas ni excepciones.
6. **Congelación de contratos públicos:** verificación automática de la superficie pública de `GameSession`, `StateMachine`, `SaveManager`, `RoundCombat`, `QuestManager`, `PygameApp` y vistas.
