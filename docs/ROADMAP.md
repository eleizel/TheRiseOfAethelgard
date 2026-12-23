# The Rise of Aethelgard — Roadmap Maestro Unificado

> **Última actualización:** 2026-12-21 (sobre `main` `20971fe` + auditoría E2E v2.0 integrada)  
> **Alcance:** Documento único que consolida el estado de la codebase, las mejoras prioritarias de gameplay/UX, el plan técnico de refactorización, la campaña principal (`MQ1–MQ22`), el contenido opcional (`SQ1–SQ11` + Acto I), el checklist de producción de arte final y la planificación técnica `v2.0` (`Parte VII`, Fases `V2-1` a `V2-5`).

## Índice
- [Parte I — Estado Actual de la Codebase](#parte-i--estado-actual-de-la-codebase)
- [Parte II — Mejoras de Gameplay, UX y Producción (Top 5)](#parte-ii--mejoras-de-gameplay-ux-y-producción-top-5)
- [Parte III — Roadmap Técnico de Refactorización (Fases 0–5)](#parte-iii--roadmap-técnico-de-refactorización-fases-05)
- [Parte IV — Campaña Principal: Lore, Elenco y Actos I–V (`MQ1–MQ22`)](#parte-iv--campaña-principal-lore-elenco-y-actos-iv-mq1mq22)
- [Parte V — Contenido Opcional: Sidequests (`SQ1–SQ11` + Acto I) y Epílogo](#parte-v--contenido-opcional-sidequests-sq1sq11--acto-i-y-epílogo)
- [Parte VI — Checklist Consolidado de Producción de Arte Final](#parte-vi--checklist-consolidado-de-producción-de-arte-final)
- [Parte VII — Roadmap v2.0: Identidad Propia, Combate, Narrativa y Lanzamiento Comercial](#parte-vii--roadmap-v20-identidad-propia-combate-narrativa-y-lanzamiento-comercial)

---

## Parte I — Estado Actual de la Codebase
## Estado actual de la codebase
- **Volumen:** `88+` módulos Python en `src/`, `63` mapas en `assets/maps/`, `71+` archivos de test (**`414` tests** en verde con `v2.0` 100 % jugable E2E).
- **Catálogos:** `160` ítems (`ITEM_REGISTRY`), `65` enemigos (`ENEMY_TEMPLATES`), `69` habilidades (`ABILITY_REGISTRY`), `36` misiones (`22` principales Actos I–V + `14` secundarias incluyendo `bramble_hound_cull` y `SQ1–SQ11`).
- **Sistemas integrados recientemente:**
  - Tiendas y armerías en 4 ciudades (`ShopSystem`, `ShopView`, 6 tramos Lv 1–30, `ItemType.MATERIAL`, *Sell All Junk*).
  - Tabernero de la Capital (`capital_safehouse_tavern`), auto-scroll con teclado en todas las listas y rediseño 2D del árbol de habilidades.
  - Diálogos de lore en Oakhaven (`oakhaven_lore_data.py`), VFX/poses completas para los 10 personajes jugables (`skill_vfx.py` + `build_vfx_debugger.py`).
  - Arte HD-2D final en **12/63 mapas** en `main` (Acto I completo + `amberfell_town` + `amberfell_inn_interior`) + **2 actualizados en curso** (`greywood_mire_west`, `greywood_spore_hollow`); el resto permanecen en greybox/placeholder.


---

## Parte II — Mejoras de Gameplay, UX y Producción (Top 5)

#### 1. Profundidad táctica en combate (Debilidades, orden de turno, IA de jefes y tooltips) — ✅ Completada (`a683e7f`)
- **Qué resuelve:** Visibilidad de afinidades elementales, iniciativa del turno, patrones tácticos en jefes y tooltips de habilidades/consumibles.
- **Implementación actual:**
  - `src/entities/party.py`: persistencia de `discovered_weaknesses` y `discovered_resistances`.
  - `src/systems/combat/round_combat.py` y `action.py`: `get_turn_order_preview()`, Fase 2 en jefes (`<50% HP`), `telegraphed_actions` con interrupción por `STUN`.
  - `src/frontends/pygame_ce/views/combat_view.py`: barra de orden de turno, badges de debilidad/resistencia, avisos de ataque telegrafiado y tooltips inferiores.
  - `tests/test_combat_tactics.py`.

#### 2. Viaje Rápido (Fast Travel) entre hubs + Minimapa en exploración — ✅ Completada
- **Qué resuelve:** Navegación ágil entre los **63 mapas** del juego sin tener que recorrer rutas completas en Actos III–V.
- **Implementación actual:**
  - `src/systems/exploration/fast_travel.py`: registro de los 6 hubs principales (`FAST_TRAVEL_HUBS`), filtrado por mapas descubiertos (`get_unlocked_hubs`) y clasificación de marcadores (`classify_minimap_marker`).
  - `src/frontends/pygame_ce/views/exploration_view.py`: modal de Fast Travel (`[T]`) con selección y teletransporte a hubs descubiertos, y minimapa en esquina superior derecha (`[Tab]` para mostrar/ocultar) con obstáculos, portales, tiendas, posadas, NPCs y posición del jugador.
  - `tests/test_fast_travel_and_minimap.py`.

#### 3. Efectos especiales en equipo + Progresión y gestión de la Reserva — ✅ Completada
- **Qué resuelve:** Equipo anteriormente limitado a estadísticas planas y personajes en reserva que se quedaban atrás en nivel/gestión.
- **Implementación actual:**
  - `src/entities/item_models.py`, `src/data/items_catalog/equipment.py`, `src/data/items_catalog/armory.py`: añadidos `on_hit_status`, `status_immunities`, `passive_statuses`, `on_hit_received_status` y `format_item_special_effects()`.
  - `src/systems/combat/round_combat.py`: aplicación de pasivas al inicio del combate, inmunidades en `_apply_status()`, procs `on_hit` / `on_hit_received` en `_execute_action()`, y **60% de EXP compartida** (`RESERVE_EXP_SHARE_RATIO = 0.60`) para `party.reserve_members`.
  - `src/systems/menu/menu_controller.py`, `menu_view.py`, `shop_view.py`, `combat_view.py`: gestión de equipo y árboles de habilidades para miembros en reserva (`get_manageable_members()`), tooltips de efectos especiales y resumen de EXP de reserva en victoria.
  - `tests/test_equipment_passives_and_reserve.py`.

#### 4. Pulido de UI y unificación de `effective_stats` — ✅ Completada
- **Qué resuelve:** Inconsistencias visuales y de iniciativa donde los bonos de equipo (`+HP`, `+MP`, `+SPD`) no se reflejaban en barras de menú ni en el orden de turno.
- **Implementación actual:**
  - Unificado `effective_stats` en `menu_view.py`, `party_view.py`, `combat_view.py`, `exploration_view.py` y `RoundCombat._effective_speed()`, con clamping de `current_hp`/`current_mp` al desequipar en `CampMenuController.equip_slot_item()`.
  - Comparativa de deltas de stats en vivo en el *Equipment Picker* del Camp Journal (`compute_equipment_stat_deltas`).
  - Indicador de SP sin gastar en la pestaña `Skill Trees (N)` y marcador `*` en compañeros con nodos desbloqueables (`tests/test_ui_polish_and_effective_stats.py`).

#### 5. Sustitución progresiva de mapas placeholder (Actos II–V) y pulido visual — 🔄 En progreso
- **Estado actual:** Los **10 personajes jugables** ya tienen sprites, portraits, poses de ataque/hechizo y VFX propios (`assets/sprites/characters/*/attack/`, `skill_vfx.py`). **12/63 mapas** cuentan con arte HD-2D final (Acto I completo + `amberfell_town` + `amberfell_inn_interior`).
- **Siguiente foco:** Priorizar los **51/63 mapas placeholder** empezando por los hubs principales (`broken_light_priory`, `lindenbrook_village`, `capital_lower_district`, `capital_safehouse_tavern`, `lyceum_courtyard`) y plantillas artísticas para interiores de armería/tienda.

---

### Prioridad recomendada
#### P1 — Alta prioridad
1. **Mejora 5 (Track paralelo de Arte HD-2D)**: Sustitución progresiva de mapas greybox (priorizando hubs `lyceum_courtyard`, `broken_light_priory`, `lindenbrook_village`, `capital_lower_district`, `capital_safehouse_tavern`) + sprites de enemigos/props pendientes de Parte VI.
2. **Evaluación opcional `V2-3.6`**: Decidir si se añade Alquimia/Cocina (`V2-18`) ahora que `v2.0` está 100 % jugable.

---

### Siguiente paso sugerido
- Abordar **Mejora 5** (arte HD-2D para los hubs principales de Actos II–V y sprites/props de Parte VI).

---

## Parte III — Roadmap Técnico de Refactorización (Fases 0–5)

### Objetivo
Definir un plan de refactorización por fases para reducir deuda técnica, mejorar la mantenibilidad y preparar la base del proyecto para iteraciones seguras y rápidas.

### Principios
- Mantener el juego funcional en todo momento.
- Refactorizar por etapas pequeñas y verificables.
- No mezclar refactor de arquitectura con cambios de gameplay no relacionados.
- Priorizar módulos con mayor complejidad, acoplamiento e impacto en el desarrollo.

### Diagnóstico resumido
#### Hallazgos principales
1. **Vistas monolíticas (✅ Resuelto en Fase 1):** `menu_view.py`, `combat_view.py` y `dialogue_view.py` ya delegan reglas a `MenuController`, `CombatService`/`VictoryHooks` y `DialogueController`. Queda `exploration_view.py` como candidato ligero al abordar Fast Travel/Minimapa.
2. **Estado global concentrado (✅ Resuelto en Fase 3):** `session.py` ahora orquesta `WorldNavigationState`, `ProgressionService` y `SessionPersistenceService`.
3. **Modelo de datos frágil (✅ Resuelto en Fase 2):** `items.py` fue modularizado en `src/entities/{item_models,ability_models,class_models}.py` y `src/data/items_catalog/{armory,consumables,equipment,materials}.py`.
4. **Riesgo de ciclos de importación (✅ Resuelto en Fase 2):** eliminado el ciclo en tiempo de ejecución de `items.py` ↔ `sidequests_*_data.py`.
5. **Falta de fronteras claras (✅ Resuelto en Fase 4):** `test_architecture_boundary.py` blinda dominio vs frontend, y `src/core/contracts.py` + `docs/SERVICE_CONTRACTS.md` normalizan los contratos tipados entre servicios y UI.

### Metas técnicas
- Reducir acoplamiento entre UI y lógica de dominio.
- Eliminar importaciones circulares.
- Reorganizar el estado de juego en componentes más cohesionados.
- Introducir contratos claros entre módulos.
- Mejorar la testabilidad de combate, inventario, quests y progresión.
- Preparar el código para crecer sin convertir cada cambio en una excavación arqueológica.

---

### Fase 0 — Preparación y control de riesgo — ✅ Completada (`151904a`)
#### Entregables realizados
- [REFACTOR_PHASE0_BASELINE.md](REFACTOR_PHASE0_BASELINE.md) con inventario técnico, mapa de dependencias y contratos congelados.
- [tests/test_refactor_phase0_smoke.py](../tests/test_refactor_phase0_smoke.py) con suite mínima de regresión.

---

### Fase 1 — Desacoplar vistas de lógica de dominio — ✅ Completada
#### Entregables realizados
- `src/systems/menu/menu_controller.py`
- `src/systems/combat/combat_service.py` y `src/systems/combat/victory_hooks.py`
- `src/systems/dialogue/dialogue_controller.py`
- [tests/test_refactor_phase1_controllers.py](../tests/test_refactor_phase1_controllers.py)
- *Nota:* `exploration_view.py` queda como candidato ligero opcional al implementar Fast Travel / Minimapa (Mejora 2).

---

### Fase 2 — Sanear el modelo de datos y romper ciclos de importación — ✅ Completada (`8f4e227`)
#### Entregables realizados
- Modelos puros extraídos a `src/entities/{item_models,ability_models,class_models}.py`.
- Catálogo de ítems modularizado en `src/data/items_catalog/{armory,consumables,equipment,materials}.py`.
- Ciclo de importación de `items.py` eliminado y verificado en [tests/test_data_integrity.py](../tests/test_data_integrity.py).

---

### Fase 3 — Reorganizar el estado global y la sesión — ✅ Completada
#### Entregables realizados
- `src/systems/exploration/navigation_state.py` (`WorldNavigationState` con `discovered_maps`).
- `src/systems/progression/progression_service.py` (`ProgressionService`).
- `src/core/session_persistence.py` (`SessionPersistenceService`).
- `src/core/session.py` reducido a orquestación pura manteniendo contratos públicos congelados.
- [tests/test_refactor_phase3_session.py](../tests/test_refactor_phase3_session.py).

---

### Fase 4 — Normalización de contratos y tipos — ✅ Completada
#### Entregables realizados
- `src/core/contracts.py`: protocolos (`CombatantProtocol`, `SerializableProtocol`, `ViewProtocol`) y contratos tipados (`VictoryRewards`, `EquipmentStatDeltas`, `TrackedQuestSummary`, `ShopTransactionResult`, `SellJunkResult`) con compatibilidad retroactiva.
- Servicios actualizados: `RoundCombat`, `CampMenuController`, `QuestManager` y `ShopSystem` (`buy_item`, `sell_item`, `sell_all_junk`).
- [docs/SERVICE_CONTRACTS.md](SERVICE_CONTRACTS.md) con el catálogo de contratos de entrada/salida de todos los servicios de dominio.
- [tests/test_refactor_phase4_contracts.py](../tests/test_refactor_phase4_contracts.py).

---

### Fase 5 — Consolidación de tests y validación continua — ✅ Completada
#### Entregables realizados
- [tests/test_refactor_phase5_regression.py](../tests/test_refactor_phase5_regression.py): suite consolidada de regresión e integración (arranque y `ViewProtocol`, ciclo completo de combate y recompensas, guardado/carga completo, navegación/Fast Travel y servicios desacoplados).
- `src/tools/validate_project.py`: runner de validación continua (`ruff check src tests`, fronteras/contratos y suite completa `pytest -q`).


---

### Riesgos
- Refactor demasiado amplio sin test de regresión.
- Cambios simultáneos en UI y lógica.
- Introducir nuevas abstracciones antes de haber estabilizado el dominio.
- Romper serialización o carga de partidas por cambios de estructura.

### Mitigaciones
- Trabajar por PR o lotes pequeños.
- Validar después de cada fase.
- Mantener compatibilidad temporal cuando sea necesario.
- Evitar limpiar “por estética” si no reduce complejidad real.

---

### Definición de hecho
Un refactor queda completado cuando:
- el comportamiento observable sigue igual o mejora,
- los módulos han reducido acoplamiento,
- la intención del código es más clara,
- los tests pasan,
- y no hace falta invocar a los dioses antiguos cada vez que se toca un archivo.

---

---

## Parte IV — Campaña Principal: Lore, Elenco y Actos I–V (`MQ1–MQ22`)

### 1. Pilares de Lore (Canon Oficial)

1. **La Amenaza Real — El *Astral Void* y la Terraformación:**
   - Las criaturas del **Astral Void** (un plano celestial oscuro y hostil) son incorpóreas en el mundo material de Aethelgard.
   - La **Root Blight** (*Plaga de las Raíces*) no es una simple enfermedad natural: es un proceso de **terraformación** diseñado para saturar el éter del reino a través de los **Manantiales Antiguos (*Ancient Wellsprings*)**, permitiendo que las entidades del *Astral Void* adquieran **forma física**.
2. **La Conspiración — Consejero Real y Alto Prelado:**
   - El **Consejero Real — Lord Canciller Vaelor Thorne** — es un infiltrado supremo del *Astral Void* que asesinó al Rey (quien **no dejó hijos legítimos**) y pretende asumir la **Regencia** absoluta aprovechando que no existe un primogénito reconocido.
   - El **Alto Prelado Aldric** es un **humano** fanático que está siendo **manipulado** por Vaelor Thorne: cree estar ejecutando una purificación sagrada para salvar el reino cuando en realidad está abriendo los manantiales para la invasión astral.
3. **El Linaje de Rowan, las Criptas Reales y su Vínculo con Rachel:**
   - **Rowan** es el **hijo bastardo y primogénito** del Rey recientemente fallecido (su madre era una simple sirvienta de palacio). De saberse su identidad, sería el primero en la línea sucesoria, bloqueando la regencia de Vaelor Thorne.
   - Meses antes del inicio del juego, Rowan descubrió un primer brote abisal en las **Criptas Reales**; Vaelor lo encubrió enviando a Rowan a una incursión fronteriza suicida de tres estaciones, aprovechando su ausencia para asesinar al Rey en esas mismas criptas.
   - Durante esa incursión, **Rachel** le salvó la vida y Rowan le juró amor eterno; juntos regresan a **Oakhaven** al comienzo del Acto I.
4. **El Clímax y el Desenlace (*The Rise of Aethelgard*):**
   - Tras descubrir su linaje real y conseguir pruebas del magnicidio en las Criptas Reales, Rowan irrumpe en la ceremonia de regencia y **desenmascara a Lord Canciller Vaelor Thorne** como un infiltrado del *Astral Void*.
   - Tras derrotar a Vaelor en sus dos formas astrales y cerrar la brecha del Manantial Primordial, **Rowan acepta el trono junto a Rachel**, inaugurando la nueva era del Alto Reino antes de los eventos futuros de *Quest for Aethelgard*.

---

### 2. Elenco de Compañeros y Notas de Implementación

#### A. Grupo de Historia Principal (6 personajes)
| Personaje | Clase | Rol narrativo | Cómo se une | Notas técnicas pendientes |
| :--- | :--- | :--- | :--- | :--- |
| **Rowan** | Sunwarden Vanguard | Protagonista, primogénito bastardo | Inicial (Oakhaven) | Listo (sprite, portrait, poses y VFX) |
| **Rachel** | Orchid Witch | Amada de Rowan, ancla emocional | Inicial (Oakhaven) | Listo (sprite, portrait, poses y VFX) |
| **Lyra** | Grove Botanist | Herborista de Oakhaven | Acto I (*Find Lyra*) | Listo (sprite, portrait, poses y VFX) |
| **Melissa** | Weave Scholar | Erudita del Lyceum | Acto I (*The Foul Monolith*) | Listo (sprite, portrait, poses y VFX) |
| **Jack** | Wilderness Hunter | Cazador; interés romántico mutuo (tímido) con Lyra | **Acto II (MQ5)** | Listo (sprite, portrait, poses y VFX) |
| **Sister Valora** | Sunwarden Cleric (`cleric`) | **Healer / Buffer clásica** (fe pura del reino) | **Acto III (MQ10)** | Listo (clase `cleric` refactorizada; sprite, portrait, poses y VFX) |

#### B. Compañeros Opcionales (4 Sidequests propias — Wave 2)
| Personaje | Clase | Ventana de Sidequest |
| :--- | :--- | :--- |
| **Caelen** | Frontier Scout | Acto I / II (Rutas de contrabando en Paso de Amberfell) |
| **Goran** | Ironclad Berserker | Acto II (Minas del Norte / Forja Profunda) |
| **Thaddeus** | Blight Artificer | Acto III (Taller experimental / Ruinas Ley) |
| **Zephyr** | Steppe Minstrel | Acto III / IV (Posadas de las Tierras Altas) |

---

### 3. Convenciones Técnicas de Assets (Referencia Rápida)

Todas las fichas siguientes cumplen estrictamente con `.agents/skills/aethelgard-asset-guide/SKILL.md`:
- **Pantallas:** Lienzo interno **`640×360`** (1×1 pantalla).
  - Interior pequeño / tramo pasillo: **`640×360`** (1×1) o **`1280×360`** (2×1).
  - Mapa / sala estándar HD-2D: **`1280×720`** (2×2 pantallas).
  - Zona mediana / vertical: **`640×1080`** (1×3) o **`1280×1080`** (2×3).
  - Zona amplia / ciudad grande: **`1920×1080`** (3×3 pantallas).
- **Sprites (32-bit RGBA PNG, alpha transparente):**
  - Niño NPC: **`64×64`**
  - Adulto NPC / Jugable (idle combate `←` / walk sheet `4 dir`): **`64×80`**
  - NPC Grande / Comandante / Acorazado: **`80×96`**
  - Enemigo `MINION`: **`80×80`** (mirando derecha `→`)
  - Enemigo `ELITE`: **`112×112`** (mirando derecha `→`)
  - Enemigo `BOSS`: **`128×144`** (mirando derecha `→`)
  - Portrait: **`128×128`** (o `64×64`)
  - Fondo de combate (`assets/backgrounds/combat/<map_id>/combat_background_XX.png`): **`1280×720`**
  - Props (`assets/sprites/props/<id>.png`): tamaño nativo exacto (se estampan 1:1 en `map_editor.py`).
- **Conexiones obligatorias en `map.json` (`map transition zones`):**
  - Todo `map.json` **DEBE** declarar explícitamente todas sus conexiones hacia otros mapas mediante zonas de tipo `transition` (`"trigger_type": "transition"`, con `"target_map_id"`, `"target_x"`, `"target_y"`, y opcionalmente `"required_flag"` / `"locked_dialogue_id"`), del mismo modo que se definen las colisiones (`collisions`) y los diálogos (`dialogue` triggers).
  - Toda transición entre mapas debe ser **bidireccional** (con su zona de retorno en el mapa destino), apuntar a un punto `(target_x, target_y)` **libre de colisiones**, y respetar la **coherencia cardinal** (salir por el Oeste entra por el Este; salir por el Norte entra por el Sur, etc.).

---

### 4. Mapa Maestro de la Campaña (~10 Horas "a piñón")

| Acto | Misiones Principales | Tiempo est. | Bioma / Región | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **Acto I** | MQ1–MQ3 | ~50 min | Oakhaven, Briarwood, Rooted Hollows, Paso de Amberfell | **Greybox implementado y verificado** |
| **Acto II** | MQ4–MQ8 | ~2h 15m | Amberfell, Espesura Gris, Lyceum, Piedra Blanca, 2º Manantial | **Greybox implementado y verificado** |
| **Acto III** | MQ9–MQ13 | ~2h 15m | Priorato de la Luz Rota, Lindenbrook, Aguja de Highwatch | **Greybox implementado y verificado** |
| **Acto IV** | MQ14–MQ18 | ~2h 10m | Suburbios de la Capital, Acueductos, Criptas Reales, Corte | **Greybox implementado y verificado** |
| **Acto V** | MQ19–MQ22 | ~2h 05m | Capital Terraformada, Santuario Real, Nexo del Astral Void | **Greybox implementado y verificado** |
| **Total Main** | **22 Main Quests** | **~9h 35m** *(~10h con gestión)* | **5 Regiones + 5 Hubs (63 mapas totales)** | **12/63 mapas con arte HD-2D final; 51/63 en greybox** |
| **Sidequests** | Caelen, Goran, Thaddeus, Zephyr | +2h–3h | 4 Cadenas Opcionales (Wave 2) | **Detallado abajo** |

---

### 5. ACTO I — Cenizas en la Frontera (~50 min)

#### Estado actual (Ya implementado)
- **MQ1 — *Shadows in Briarwood*** (`shadow_in_briarwood`): `oakhaven_village` (`1280×720`), `oakhaven_village_main` (`1280×720`), `briarwood_verge` (`640×1080`). Jefe: `corrupted_treant`.
- **MQ2 — *Whispers in the Roots*** (`whispers_in_the_roots`): `rooted_hollows` (`1280×720`). Jefe: `root_goliath`.
- **Ajustes de continuidad requeridos antes de MQ3:**
  1. Convertir `find_lyra` y `briarwood_monolith` en pasos obligatorios previos a salir de Oakhaven hacia el Paso de Amberfell.
  2. Reubicar/integrar la revelación de `PROLOGUE_VICTORY_NODES` al sellar la *Blight Font* de `rooted_hollows`: allí encuentran el **Sello del Alto Prelado** incrustado en la raíz madre.
  3. Habilitar la puerta del Ayuntamiento (`trigger_enter_townhall_oakhaven` en `oakhaven_village_main`) para iniciar **MQ3**.

---

#### MQ3 — *El Sello en la Ceniza* (~25 min)
**Objetivo narrativo:** Informar a Elder Tomas sobre el Sello del Alto Prelado, recibir la noticia de la muerte del Rey y el cierre de fronteras por el Consejero Real, y romper el bloqueo militar en el Paso de Amberfell.

##### Mapa 1.1: `townhall_interior_oakhaven` (*Ayuntamiento de Oakhaven*)
- **Tipo:** Interior / Safe Zone (sin combates).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Sala de consejo rural en madera de roble oscura y piedra cálida; mesa central con mapas extendidos de Aethelgard, chimenea encendida al norte, estandarte antiguo y raído de los Sunwardens.
- **Atmósfera:** `ambient_light: [195, 175, 150]`, `ambient_particles: "dust"`, luces cálidas `(255, 190, 110)` (radio `90`, `flicker: true`).
- **Conexiones:** Puerta sur ↔ `oakhaven_village_main` (`trigger_enter_townhall_oakhaven`).
- **NPCs:**
  - **Elder Tomas:** `64×80` (reutilizable o sprite dedicado de anciano consejero) + portrait `elder.png` (`128×128`).
  - **Corin, Mensajero Real Herido:** `64×80` (explorador/guardia vendado, basado en `guardia_05_explorador_encapuchado.png` o nuevo) + portrait `corin.png` (`128×128`). Trae el edicto de la muerte del Rey y del bloqueo fronterizo.
- **Props (`assets/sprites/props/`):**
  - `council_map_table.png` (**`96×64`**): Mesa de roble con mapas y brújula.
  - `sunwarden_banner_torn.png` (**`32×64`**): Estandarte antiguo desgastado.
  - `hearth_fireplace.png` (**`64×64`**): Chimenea con brasas animadas/iluminadas.

##### Mapa 1.2: `amberfell_pass_south` (*Desfiladero Sur de Amberfell*)
- **Tipo:** Zona de tránsito / Combates aleatorios + Jefe de Acto I.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Garganta montañosa empedrada que asciende de suroeste a noreste; en el sur aún asoman raíces secas de Briarwood, y en el noreste un puesto fortificado de madera y hierro con braseros encendidos bloquea el puente/verja norte.
- **Atmósfera:** `ambient_light: [165, 170, 195]` (atardecer frío), `ambient_particles: "leaves"`, braseros con luz `(255, 180, 95)`.
- **Conexiones:**
  - Suroeste ↔ Salida norte nueva de `oakhaven_village` (`exit_amberfell_pass`).
  - Noreste (desbloqueado al vencer al jefe) → `amberfell_pass_north`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/amberfell_pass_south/combat_background_01.png` (camino empedrado entre riscos).
  - `assets/backgrounds/combat/amberfell_pass_south/combat_background_02.png` (puente frente a barricada del Consejo).
- **NPCs:**
  - **Refugiado del Valle:** `64×80` (`ciudadano_08_hombre_viajero.png` existente). Advierte del bloqueo antes de entrar en combate.
  - **Guardias del Bloqueo (x2):** `64×80` (`guardia_02_soldado_lancero.png` y `guardia_04_veterano_espada.png` existentes).
  - **Capitán Varrick (Overworld Prop antes del combate):** **`80×96`** (armadura limpia de oficial del Consejo con capa carmesí/dorada).
- **Props (`assets/sprites/props/`):**
  - `council_barricade.png` (**`96×48`**): Barricada de madera y puntas de hierro con emblema del Consejo.
  - `royal_decree_notice.png` (**`32×48`**): Poste con bando real de cuarentena (trigger legible).
  - `camp_brazier.png` (**`32×48`**): Brasero de hierro encendido.
- **Enemigos (mirando derecha `→`):**
  - `rotting_woodwose` (`MINION`, **`80×80`**) — Inspiración: `bck/rotting_woodwose.png`.
  - `council_halberdier` (`MINION`, **`80×80`**) — Soldado humano del Consejo con alabarda (armadura plateada/gris limpia).
  - `council_crossbowman` (`MINION`, **`80×80`**) — Ballestero humano del Consejo.
  - `verdant_abomination` (`ELITE`, **`112×112`**) — Inspiración: `bck/verdant_abomination.png` (encuentro raro en zona sur).
  - **Jefe — Capitán Varrick, Ejecutor del Consejo** (`council_captain_varrick`, `BOSS`, **`128×144`** o `112×112` humanoide imponente; **100 % humano**, armadura del Consejo + espadón, postura inspirada en `bck/flayed_duelist.png` sin gore/corrupción). Combate escoltado por 2 `council_halberdier`.

##### Mapa 1.3: `amberfell_pass_north` (*Mirador del Valle*)
- **Tipo:** Zona panorámica de transición / Safe Zone narrativa.
- **Dimensiones y Pantallas:** **`1280×360`** (**2×1 pantallas**).
- **Dirección de Arte:** Sendero elevado junto al acantilado con vista panorámica del reino interior de Aethelgard, un antiguo santuario Sunwarden derruido en el centro y un poste indicador hacia Amberfell al este.
- **Atmósfera:** `ambient_light: [215, 190, 175]` (amanecer dorado), `ambient_particles: "dust"`.
- **Escena:** Rachel atiende a Rowan tras el combate contra Varrick; dialogan sobre su juramento en la incursión y la muerte del Rey. Melissa señala un destello violeta apenas perceptible en el cielo lejano.
- **Props (`assets/sprites/props/`):**
  - `broken_sunwarden_shrine.png` (**`64×80`**): Estatua/monolito solar agrietado (cura HP/MP al interactuar).
  - `milepost_amberfell.png` (**`32×48`**): Poste de madera con flechas direccionales.

---

### 6. ACTO II — La Terraformación Oculta (~2h 15m)

> **Arco del Acto:** El grupo descubre que la Plaga no es un brote aislado ni una enfermedad natural: está dirigida contra los **Manantiales Antiguos** para **terraformar** Aethelgard y permitir que entidades incorpóreas del **Astral Void** tomen forma física. Se une **Jack** (y empieza su dinámica romántica tímida con **Lyra**).

---

#### MQ4 — *Las Puertas de Amberfell* (~20 min)
**Sinopsis:** El grupo llega a la próspera ciudad comercial de **Amberfell**. Aunque la fachada parece intacta, hay patrullas nerviosas del Consejo y cazadores desaparecidos en la cercana **Espesura Gris**. Conocen a **Jack**, quien planea colarse en el bosque para rescatar a sus compañeros; **Lyra** insiste en acompañarle con antídotos.

##### Mapa 2.1: `amberfell_town` (*Ciudad Fronteriza de Amberfell*)
- **Tipo:** Hub de Ciudad / Safe Zone.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Ciudad amurallada en piedra caliza cálida y tejados pizarra/terracota; plaza de mercado en el centro, cuartel de la Guardia del Consejo al norte, posada *El Ciervo Dorado* al oeste y portón este (cerrado por decreto) hacia la Espesura Gris. Puestos al aire libre para comerciante y armero.
- **Atmósfera:** `ambient_light: [220, 210, 200]` (mañana clara), `ambient_particles: "dust"`, faroles de hierro.
- **Conexiones:**
  - Oeste ← `amberfell_pass_north`.
  - Puerta Posada → `amberfell_inn_interior`.
  - Norte (carretera del reino, desbloqueada tras MQ5) → `lyceum_courtyard` (vía transición directa o ruta).
  - Este (desbloqueado al hablar con Jack) → `greywood_mire_west`.
- **NPCs:**
  - **Jack (en overworld antes de unirse):** `64×80` (usar/adaptar `assets/sprites/jack.png` o walk sheet `characters/jack/walk/`) + `assets/portraits/jack.png` (ya existente). Está junto al portón este revisando su arco.
  - **Capitán Alaric de Amberfell:** `64×80` (`guardia_09_capitan_real.png` existente). Impide el paso oficial al bosque por orden de cuarentena.
  - **Guardias de Muralla (x2):** `64×80` (`guardia_01_guardia_vigilante.png`, `guardia_03_caballero_real.png` existentes).
  - **Mercader de Pieles / Provisiones:** `64×80` (`npc_10_mercader.png` existente).
  - **Herrero de Amberfell:** `64×80` (`npc_01_herrero.png` existente) o `npc_variant_03_trabajador_barbudo.png`.
  - **Población (x4):** `64×80` y `64×64` (`ciudadano_02_mujer_cesta.png`, `ciudadano_06_joven_sentado.png`, `ciudadano_09_joven_caminando.png`, `nino_07_tirachinas.png` existentes).
- **Props (`assets/sprites/props/`):**
  - `amberfell_notice_board.png` (**`48×64`**): Tablón municipal con avisos de desaparecidos y decretos de Regencia.
  - `hunter_supply_cart.png` (**`80×64`**): Carreta de cazadores con pieles, carcajes y cajas.
  - `market_stall_cloth.png` (**`96×64`**): Puesto de mercado con toldo azul/ocre.
  - `iron_gate_east.png` (**`64×96`**): Verja de hierro cerrada (o brecha lateral por donde Jack guía al grupo).

##### Mapa 2.2: `amberfell_inn_interior` (*Posada El Ciervo Dorado*)
- **Tipo:** Interior / Safe Zone (descanso + gestión de party + rumores).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Taberna acogedora con trofeos de caza en las paredes, barra de madera noble, hogar encendido y escalera al piso superior.
- **Atmósfera:** `ambient_light: [205, 175, 140]`, `ambient_particles: "dust"`, luces de velas y chimenea `(255, 195, 115)`.
- **NPCs:**
  - **Posadera Greta:** `64×80` (`npc_02_posadera.png` existente).
  - **Cazador Herido (Toren):** `64×80` (`guardia_08_explorador_del_bosque.png` existente). Cuenta que unas raíces grises y figuras encapuchadas levantaron una torre orgánica en mitad del pantano.
- **Props (`assets/sprites/props/`):**
  - `tavern_bar_counter.png` (**`128×48`**): Barra con barriles y jarras.
  - `mounted_antlers_wall.png` (**`48×32`**): Trofeo de caza sobre la chimenea.

---

#### MQ5 — *Rastros en la Espesura Gris* (~25 min)
**Sinopsis:** Jack guía al grupo por un paso oculto hacia la **Espesura Gris**, un bosque pantanoso donde la savia ha tornado gris-violeta. Encuentran un emplazamiento de **Geomantes Corruptos** cultivando esporas de terraformación y rescatan a los cazadores atrapados. **Jack se une oficialmente al grupo.**

##### Mapa 2.3: `greywood_mire_west` (*Linde de la Espesura Gris*)
- **Tipo:** Zona de exploración y combate (Sala 1 de 2).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Bosque húmedo y pantanoso con pasarelas de tablones podridos sobre aguas verdosas/violáceas, árboles retorcidos con hongos bioluminiscentes pálidos y pequeñas trampas de caza abandonadas.
- **Atmósfera:** `ambient_light: [115, 130, 145]` (niebla fría verde-azulada), `ambient_particles: "spores"`. Luces tenues cyan/violeta `(120, 220, 190)` en hongos de pantano.
- **Conexiones:** Oeste ↔ `amberfell_town` | Este → `greywood_spore_hollow`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/greywood_mire_west/combat_background_01.png` y `02.png`: Pasarela de pantano entre árboles muertos y bruma baja.
- **NPCs / Props:**
  - `hunter_snare_prop.png` (**`32×32`**): Trampa de caza rota con rastro de huellas (trigger de inspección de Jack).
  - `mire_lantern_post.png` (**`32×64`**): Poste inclinado con farol apagado/tenue.
  - `bioluminescent_mushroom_cluster.png` (**`48×48`**): Racimo de setas pantanosas brillantes.

##### Mapa 2.4: `greywood_spore_hollow` (*Claro de la Siembra*)
- **Tipo:** Zona de exploración, rescate y Jefe (Sala 2 de 2).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Claro circular inundado con una colosal **Torre de Siembra** orgánica (raíces entrelazadas expulsando humo violeta al cielo) en el centro-este y jaulas/enredaderas donde yacen 2 cazadores capturados.
- **Atmósfera:** `ambient_light: [100, 95, 140]` (crepúsculo violeta), `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/greywood_spore_hollow/combat_background_01.png`: Claro frente a la Torre de Siembra humeante.
- **NPCs:**
  - **Cazadores Rescatados (x2):** `64×80` (`guardia_08_explorador_del_bosque.png`, `ciudadano_01_hombre_gorro.png` existentes).
- **Props (`assets/sprites/props/`):**
  - `seeding_spore_spire.png` (**`96×144`**): Torre orgánica pulsante de esporas (con `LightSource` magenta `(190, 90, 230)`).
  - `vine_cage_prisoners.png` (**`64×64`**): Jaula/capullo de lianas donde están atrapados los cazadores.
- **Enemigos de MQ5 (en ambos mapas, mirando `→`):**
  - `mire_ghoul` (`MINION`, **`80×80`**) — Inspiración: `bck/mire_ghoul.png`.
  - `leech_husk` (`MINION`, **`80×80`**) — Inspiración: `bck/leech_husk.png`.
  - `rotting_woodwose` (`MINION`, **`80×80`**) — Reutilizado de Acto I.
  - `corrupt_geomancer_elite` (`ELITE`, **`112×112`**) — Ya existente en el proyecto (dirigiendo la torre).
  - **Jefe — Abominación de la Espesura** (`verdant_abomination`, `BOSS`, **`128×144`**) — Basado directamente en `bck/verdant_abomination.png`.
- **Recompensa:** Desbloqueo permanente de **Jack** + objeto de misión **Muestra de Savia Astral** (`astral_sap_sample`). Escena de química tímida: Lyra venda el brazo de Jack, ambos se sonrojan y cortan la frase justo cuando Rachel llama a marchar.

---

#### MQ6 — *El Archivo del Lyceum* (~30 min)
**Sinopsis:** Melissa guía al grupo a la ciudad académica del **Lyceum** para analizar la Savia Astral. Encuentran el Ala Subterránea clausurada por el Consejo. Al infiltrarse hasta el Observatorio, descubren la verdad: la *Root Blight* está **terraformando** Aethelgard para que seres del **Astral Void** puedan manifestarse físicamente.

##### Mapa 2.5: `lyceum_courtyard` (*Atrio del Lyceum*)
- **Tipo:** Hub Académico / Safe Zone.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Plaza monumental de mármol blanco y azul celeste, estanques reflectantes simétricos, obeliscos arcanos flotantes, fachada de la Gran Biblioteca al norte con un sello mágico bloqueando la escalinata inferior.
- **Atmósfera:** `ambient_light: [215, 225, 245]` (luz diurna limpia y fría), `ambient_particles: "dust"`.
- **Conexiones:**
  - Sur ← `amberfell_town` (camino real norte).
  - Norte (portal/escalinata sellada) → `lyceum_sealed_wing`.
  - Este (camino hacia la costa/tierras bajas, abierto tras MQ6) → `whitebridge_hamlet`.
- **NPCs:**
  - **Archimaga Vespera / Decana del Lyceum:** `64×80` (`mago_05_maga_sacerdotisa.png` o `mago_01_archimago_azul.png` existente) + portrait `128×128`. Aliada nerviosa de Melissa; les entrega la llave rúnica secundaria para burlar el sello del Consejo.
  - **Eruditos y Aprendices (x4):** `64×80` (`mago_07_hechicero_fuego.png`, `mago_08_hechicera_hielo.png`, `mago_10_sabio_del_orbe.png`, `noble_05_dama_erudita.png` existentes).
  - **Guardias del Sello (x2):** `64×80` (`guardia_10_guardia__ceremonial.png` existente).
- **Props (`assets/sprites/props/`):**
  - `arcane_obelisk.png` (**`48×96`**): Obelisco de mármol con cristal azul (`LightSource` `(110, 185, 255)`).
  - `lyceum_fountain.png` (**`96×80`**): Fuente circular de agua cristalina.
  - `sealed_archive_door.png` (**`64×80`**): Puerta monumental con runa de cierre.

##### Mapa 2.6: `lyceum_sealed_wing` (*Ala Sellada del Archivo*)
- **Tipo:** Mazmorra Sala 1 de 2 (Combates + puzle de 3 atriles rúnicos).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Galerías de biblioteca en penumbra, alfombras rojas raídas, estanterías altas de caoba, libros esparcidos y 3 atriles de cristal que abren la bóveda del Observatorio al oeste/norte.
- **Atmósfera:** `ambient_light: [120, 115, 160]`, `ambient_particles: "dust"`, luces azules/violetas en candelabros arcanos.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/lyceum_sealed_wing/combat_background_01.png` y `02.png`: Pasillo de biblioteca oscura con vidrieras astrales rotas.
- **Props (`assets/sprites/props/`):**
  - `arcane_lectern_off.png` / `arcane_lectern_on.png` (**`32×48`**): Atriles rúnicos interactivos (puzle simple: activar los 3 para desbloquear la puerta norte).
  - `tall_bookshelf.png` (**`64×80`**): Estantería alta de libros antiguos.

##### Mapa 2.7: `lyceum_observatory_vault` (*Bóveda del Observatorio*)
- **Tipo:** Mazmorra Sala 2 de 2 (Cámara del Jefe + Revelación).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Cámara circular abovedada con suelo grabado en constelaciones doradas y un enorme **Astrolabio / Planetario Astral** en el centro proyectando las líneas de los Manantiales Antiguos y un cielo paralelo violeta (*Astral Void*).
- **Atmósfera:** `ambient_light: [95, 90, 145]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/lyceum_observatory_vault/combat_background_01.png`: Cámara circular con el planetario astral brillando al fondo.
- **Props (`assets/sprites/props/`):**
  - `astral_orrery_centerpiece.png` (**`128×128`**): Planetario mecánico-arcano flotante (con `LightSource` `(175, 120, 255)`).
  - `forbidden_scroll_pedestal.png` (**`32×48`**): Pedestal con el códice de terraformación (trigger post-jefe que dispara la revelación de Melissa y Rachel).
- **Enemigos de MQ6 (mirando `→`):**
  - `possessed_grimoire` (`MINION`, **`80×80`**) — Inspiración: `bck/possessed_grimoire.png`.
  - `cinder_sprite` (`MINION`, **`80×80`**) — Inspiración: `bck/cinder_sprite.png`.
  - `clockwork_flayer` (`MINION`, **`80×80`**) — Inspiración: `bck/clockwork_flayer.png`.
  - **Jefe — Centinela Autómata del Archivo** (`inquisitor_automaton`, `BOSS`, **`128×144`**) — Basado directamente en `bck/inquisitor_automaton.png`.

---

#### MQ7 — *La Purga de Piedra Blanca* (~25 min)
**Sinopsis:** Siguiendo la ruta hacia el Segundo Manantial, llegan a **Piedra Blanca**, donde fuerzas fanáticas del **Alto Prelado** están quemando el pueblo alegando que la infección es "castigo divino". Al frenar la purga descubren pruebas de que el Alto Prelado coordina los movimientos militares siguiendo el consejo envenenado del **Consejero Real**.

##### Mapa 2.8: `whitebridge_hamlet` (*Aldea de Piedra Blanca*)
- **Tipo:** Zona Urbana Hostil (Encuentros activos + Jefe humano fanático).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Aldea de casas de piedra pálida y puente de piedra sobre un lecho fluvial seco cubierto de raíces grises; varias casas arden con humo espeso mientras estandartes solares de la Inquisición han sido clavados en la plaza.
- **Atmósfera:** `ambient_light: [185, 130, 115]` (cielo gris cubierto con resplandor de incendios), `ambient_particles: "dust"` (ceniza). Luces rojas/naranjas en hogueras `(255, 120, 50)`.
- **Conexiones:** Oeste ← `lyceum_courtyard` | Este → `wellspring_sanctum_entry`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/whitebridge_hamlet/combat_background_01.png`: Plaza de piedra con casas humeantes al fondo.
- **NPCs:**
  - **Aldeanos Supervivientes (x3):** `64×80` (`ciudadano_03_hombre_delantal.png`, `ciudadano_10_anciana_lectora.png`, `nina_04_flores.png` `64×64` existentes), refugiados en el extremo oeste tras salvarlos.
  - **Comandante Inquisidor Solarius (overworld antes del combate):** **`80×96`** (armadura dorada y túnica blanca/carmesí del clero).
- **Props (`assets/sprites/props/`):**
  - `burning_barricade.png` (**`64×48`**): Restos en llamas.
  - `prelate_inquisition_banner.png` (**`32×64`**): Estandarte clerical del Sol Negro/Dorado.
- **Enemigos (mirando `→`):**
  - `penitent_zealot` (`MINION`, **`80×80`**) — Inspiración: `bck/penitent_zealot.png`.
  - `candelabra_fiend` (`MINION`, **`80×80`**) — Inspiración: `bck/candelabra_fiend.png` (reliquia animada que acompaña a los inquisidores).
  - `council_halberdier` (`MINION`, **`80×80`**) — Reutilizado.
  - **Jefe — Inquisidor Solarius** (`inquisitor_solarius`, `BOSS`, **`128×144`** o `112×112`, humano fanático con gran maza incensario de fuego sagrado; pelea con 2 `penitent_zealot`). Al caer, deja caer las **Órdenes Selladas del Consejo y del Alto Prelado**.

---

#### MQ8 — *El Segundo Manantial* (~35 min — Clímax del Acto II)
**Sinopsis:** Con la clave de las órdenes, el grupo corre hacia el **Manantial Antiguo del Este** para impedir que sea corrompido. Llegan justo cuando el ritual concluye: el cielo subterráneo se desgarra y el primer **Heraldo del Astral Void** se materializa físicamente ante ellos.

##### Mapa 2.9: `wellspring_sanctum_entry` (*Vestíbulo del Manantial del Este*)
- **Tipo:** Mazmorra Sala 1 de 3 (Puzle de 2 pedestales + combates).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Templo Sunwarden semienterrado en roca viva; columnas solares doradas partidas por vetas cristalinas púrpuras que descienden desde el techo.
- **Atmósfera:** `ambient_light: [130, 120, 165]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/wellspring_sanctum_entry/combat_background_01.png`: Columnata antigua con cristales violetas emergiendo del suelo.
- **Props (`assets/sprites/props/`):**
  - `sun_seal_pedestal.png` (**`32×48`**): Pedestal Sunwarden (alinear 2 para abrir la compuerta norte/este).
  - `astral_crystal_pillar.png` (**`48×80`**): Pilar cristalino irradiando luz púrpura `(180, 90, 255)`.

##### Mapa 2.10: `wellspring_catacombs` (*Galerías del Éter*)
- **Tipo:** Mazmorra Sala 2 de 3 (Recorrido largo con élites y primeros seres del Astral Void).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Pasadizos abisales donde el agua subterránea refleja estrellas y constelaciones en lugar de techo de roca; puentes estrechos sobre pozos brillantes de savia astral.
- **Atmósfera:** `ambient_light: [85, 75, 135]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/wellspring_catacombs/combat_background_01.png` y `02.png`: Puente de piedra sobre un abismo estrellado de éter violeta.
- **Props (`assets/sprites/props/`):**
  - `starlight_puddle.png` (**`64×48`**): Charco de éter que refleja constelaciones.
  - `blighted_root_arch.png` (**`96×96`**): Arco natural de raíces oscuras luminosas.

##### Mapa 2.11: `east_wellspring_altar` (*Altar del Segundo Manantial*)
- **Tipo:** Mazmorra Sala 3 de 3 (Cámara del Clímax de Acto II).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Gran santuario circular con un lago/pozo central convertido en remolino violeta; sobre el centro flota un **desgarro vertical en el aire** que muestra el cielo hostil del *Astral Void*.
- **Atmósfera:** `ambient_light: [105, 80, 155]`, `ambient_particles: "spores"`. Luz intensa del pozo `(200, 110, 255)`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/east_wellspring_altar/combat_background_01.png`: Altar circular bajo una grieta dimensional violeta en el aire.
- **Props (`assets/sprites/props/`):**
  - `corrupted_wellspring_basin.png` (**`160×112`**): Pozo sagrado corrompido echando vapor astral.
  - `astral_rift_tear.png` (**`64×128`**): Grieta flotante en el centro del altar.
- **Enemigos de MQ8 (mirando `→`):**
  - `stareater_wisp` (`MINION`, **`80×80`**) — Inspiración: `bck/stareater_wisp.png`.
  - `comet_stalker` (`MINION`, **`80×80`**) — Inspiración: `bck/comet_stalker.png`.
  - `void_mirror` (`MINION`, **`80×80`**) — Inspiración: `bck/void_mirror.png`.
  - `celestial_hermit` (`ELITE`, **`112×112`**) — Inspiración: `bck/celestial_hermit.png` (en `wellspring_catacombs`).
  - **Jefe Final de Acto II — Guardián de la Grieta** (`rift_warden`, `BOSS`, **`128×144`**) — Basado directamente en `bck/rift_warden.png`. Primer Heraldo del *Astral Void* encarnado físicamente.
- **Cierre de Acto II:** Aunque lo derrotan y frenan el desbordamiento del Manantial del Este, al salir al exterior el cielo nocturno del horizonte ya muestra la **primera aurora violeta permanente del Astral Void** sobre el reino. Melissa confirma que el siguiente foco —y la única pista para saber cómo sellar estas brechas— está en el **Priorato de la Luz Rota** (Acto III).

---

### 7. ACTO III — El Linaje y la Fe Rota (~2h 15m)

> **Arco del Acto:** El grupo busca respuestas sobre los Sunwardens en el **Priorato de la Luz Rota**, recluta a **Sister Valora**, descubre la verdad sobre el nacimiento de **Rowan** (primogénito bastardo del Rey), sobrevive a un asedio inquisitorial y derrota al **Alto Prelado**, un humano manipulado que antes de morir revela la traición suprema del **Consejero Real**.

---

#### MQ9 — *El Priorato de la Luz Rota* (~20 min)
**Sinopsis:** Guiados por las referencias del Lyceum, llegan a un antiguo Priorato de los Sunwardens en las tierras altas donde hoy se refugian supervivientes de las purgas. Allí conocen a **Sister Valora**, una sacerdotisa (*healer/buffer*) que desobedece al clero para sanar a los heridos y sospecha que la cúpula eclesiástica ha perdido el juicio. Para demostrar cómo desterrar al *Astral Void*, necesitan entrar en las catacumbas selladas bajo la capilla.

##### Mapa 3.1: `broken_light_priory` (*Priorato de la Luz Rota*)
- **Tipo:** Hub Monástico / Safe Zone.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Claustro de piedra caliza dorada desgastada por el viento, jardín interior con hierbas medicinales, carpas improvisadas de refugiados al sur, estatua solar agrietada en el centro y fachada de capilla al norte. En el cielo lejano se distingue una tenue aurora violeta.
- **Atmósfera:** `ambient_light: [200, 190, 210]` (luz de montaña fría y melancólica), `ambient_particles: "dust"`. Antorchas cálidas junto a las tiendas.
- **Conexiones:**
  - Sur ← Ruta desde Manantial del Este.
  - Puerta Capilla (norte) → `priory_chapel_interior`.
  - Oeste (desbloqueado tras MQ10) → `lindenbrook_village`.
  - Norte/Este (desbloqueado en MQ13) → `highwatch_base_stair`.
- **NPCs:**
  - **Sister Valora (en overworld antes de unirse):** `64×80` (hábito blanco/azul-dorado de sacerdotisa con báculo solar; **nuevo sprite de personaje + `walk/` + portrait `valora.png` `128×128`**).
  - **Clérigas / Novicias (x2):** `64×80` (`mago_05_maga_sacerdotisa.png`, `ciudadano_04_mujer_azul.png` existentes).
  - **Refugiados (x3):** `64×80` / `64×64` (`ciudadano_05_anciano_pipa.png`, `ciudadano_07_mujer_vestido_morado.png`, `nino_05_lector.png` existentes).
- **Props (`assets/sprites/props/`):**
  - `priory_sundial_statue.png` (**`64×96`**): Estatua solar agrietada en el centro del claustro.
  - `refugee_supply_tent.png` (**`96×80`**): Carpa de refugiados con cajas de hierbas.
  - `herb_planter_bed.png` (**`64×32`**): Bancal de hierbas medicinales del claustro.

##### Mapa 3.2: `priory_chapel_interior` (*Capilla de la Luz Rota*)
- **Tipo:** Interior / Safe Zone (enfermería, descanso/lore y acceso a catacumbas).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Capilla austera convertida en enfermería; bancos apartados, camastros con heridos, altar de mármol con un emblema Sunwarden apagado y una verja/escalera trasera hacia las catacumbas.
- **Atmósfera:** `ambient_light: [185, 175, 180]`, `ambient_particles: "dust"`, velas cálidas `(255, 200, 125)`.
- **Conexiones:** Salida sur ↔ `broken_light_priory` | Trampilla/arco norte → `priory_catacombs_upper`.
- **Props (`assets/sprites/props/`):**
  - `sunwarden_altar_dim.png` (**`96×64`**): Altar solar apagado.
  - `infirmary_cots.png` (**`64×48`**): Camastros de enfermería.

---

#### MQ10 — *Las Crónicas del Juramento* (~25 min)
**Sinopsis:** Junto a **Sister Valora**, descienden a las **Catacumbas del Juramento** para recuperar el **Tomo de la Vigilia Solar**, el antiguo ritual Sunwarden contra intrusos del plano astral. En el sagrario final descubren murales olvidados: los Sunwardens solo servían a la **sangre directa de la Corona**, y el relicario reacciona levemente al acercarse Rowan. **Sister Valora se une permanentemente al grupo.**

##### Mapa 3.3: `priory_catacombs_upper` (*Catacumbas del Juramento*)
- **Tipo:** Mazmorra Sala 1 de 2 (Combates + puzle de 2 incensarios).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Criptas eclesiásticas de arcos góticos bajos, osarios laterales, musgo oscuro y braseros litúrgicos encendidos con llamas violetas anómalas.
- **Atmósfera:** `ambient_light: [110, 105, 145]`, `ambient_particles: "dust"`, luces violeta/naranja en incensarios.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/priory_catacombs_upper/combat_background_01.png`: Pasillo gótico subterráneo con candelabros y nichos.
- **Props (`assets/sprites/props/`):**
  - `corrupted_censer_brazier.png` (**`32×48`**): Incensario litúrgico interactivo (purificar/encender 2 para abrir la puerta norte).

##### Mapa 3.4: `priory_reliquary_sanctum` (*Sagrario de las Crónicas*)
- **Tipo:** Mazmorra Sala 2 de 2 (Cámara del Jefe + Lore del Linaje).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Sala octogonal presidida por un gran mural tallado del Primer Rey Sunwarden y su guardia; pedestal central dorado con el Tomo sellado.
- **Atmósfera:** `ambient_light: [130, 120, 165]`, `ambient_particles: "dust"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/priory_reliquary_sanctum/combat_background_01.png`: Sagrario antiguo con murales dorados agrietados.
- **Props (`assets/sprites/props/`):**
  - `sunwarden_oath_mural.png` (**`128×80`**): Mural tallado del juramento real.
  - `solar_reliquary_pedestal.png` (**`48×64`**): Pedestal del **Tomo de la Vigilia Solar**.
- **Enemigos de MQ10 (mirando `→`):**
  - `cathedral_imp` (`MINION`, **`80×80`**) — Inspiración: `bck/cathedral_imp.png`.
  - `candelabra_fiend` (`MINION`, **`80×80`**) — Reutilizado de Acto II.
  - `belltower_gargoyle` (`MINION`, **`80×80`**) — Inspiración: `bck/belltower_gargoyle.png`.
  - **Jefe — Gárgola Carmesí del Relicario** (`crimson_gargoyle`, `BOSS`, **`128×144`**) — Basado en `bck/crimson_gargoyle.png`.
- **Recompensa:** Desbloqueo permanente de **Sister Valora** (Clériga) + pista en el registro parroquial sobre la madre de Rowan en **Lindenbrook**.

---

#### MQ11 — *La Carta de la Sirvienta* (~20 min — Revelación Personal)
**Sinopsis:** Siguiendo los registros de protección del Priorato, Rowan y el grupo viajan a la aldea natal de su madre, **Lindenbrook**. En la vieja cabaña familiar descubren un cofre oculto con una carta manuscrita y el **Anillo de Lacre Real**: el difunto Rey amó en secreto a una humilde sirvienta de palacio, y **Rowan es su primogénito bastardo**. Al verse convertido sin querer en el legítimo primero en la sucesión, Rowan duda; **Rachel** reafirma su promesa junto a él frente a la tumba de su madre.

##### Mapa 3.5: `lindenbrook_village` (*Aldea de Lindenbrook*)
- **Tipo:** Aldea Pastoral / Safe Zone (Contraste emocional sereno).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Aldea verde y tranquila junto a un arroyo con molino de agua, campos de flores amarillas, una humilde cabaña de piedra y paja al noreste y una pequeña colina con la lápida de la madre de Rowan al oeste.
- **Atmósfera:** `ambient_light: [230, 215, 190]` (tarde cálida dorada), `ambient_particles: "leaves"`.
- **Conexiones:** Este ↔ `broken_light_priory` | Puerta cabaña → `rowan_mother_cottage`.
- **NPCs:**
  - **Marta, Antigua Vecina:** `64×80` (`npc_06_anciana.png` existente) + portrait `128×128`. Reconoce los rasgos de Rowan y le entrega la llave de la cabaña.
  - **Aldeanos (x3):** `64×80` / `64×64` (`ciudadano_01_hombre_gorro.png`, `ciudadano_02_mujer_cesta.png`, `nina_02_gatito.png` existentes).
- **Props (`assets/sprites/props/`):**
  - `watermill_wheel_prop.png` (**`96×96`**): Rueda de molino sobre el arroyo.
  - `mother_grave_stone.png` (**`48×64`**): Lápida humilde rodeada de flores (trigger de escena íntima Rowan + Rachel).

##### Mapa 3.6: `rowan_mother_cottage` (*Cabaña de la Madre de Rowan*)
- **Tipo:** Interior / Safe Zone (Escena de revelación).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Hogar sencillo y polvoriento preservado en silencio; un telar antiguo, mesa de madera, chimenea fría y un arca familiar cerrada al fondo.
- **Atmósfera:** `ambient_light: [190, 175, 160]`, `ambient_particles: "dust"`, haz de luz entrando por la ventana.
- **Props (`assets/sprites/props/`):**
  - `wooden_heirloom_chest.png` (**`48×48`**): Arca con doble fondo (otorga `maid_testament_letter` y `royal_signet_ring`).
  - `weaving_loom.png` (**`64×64`**): Telar de madera antiguo.

---

#### MQ12 — *Asedio al Priorato* (~25 min)
**Sinopsis:** Al regresar a **Broken Light Priory**, las tropas del **Alto Prelado** han rodeado el santuario para silenciar cualquier registro sobre el heredero. El grupo rompe el cerco defendiendo el claustro. Tras la batalla, mientras atienden heridos, **Jack y Lyra** comparten un momento casi confesional antes de ser interrumpidos por la noticia de dónde se oculta el Alto Prelado: la **Aguja de Highwatch**.

##### Mapa 3.7: `broken_light_priory_siege` (*Priorato Bajo Asedio*)
- **Tipo:** Variante Hostil nocturna del Mapa 3.1 (Combates + Jefe).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas** — reutiliza la geometría base de `broken_light_priory` con paleta nocturna, barricadas y fuego).
- **Atmósfera:** `ambient_light: [110, 95, 145]` (noche bajo aurora astral violeta + resplandor de incendios), `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/broken_light_priory_siege/combat_background_01.png`: Claustro de noche con fuego y cielos violetas al fondo.
- **Props nuevos:**
  - `priory_smoke_rubble.png` (**`64×48`**): Restos humeantes de barricada.
- **Enemigos (mirando `→`):**
  - `penitent_zealot` (`MINION`, **`80×80`**) — Reutilizado.
  - `council_halberdier` (`MINION`, **`80×80`**) — Reutilizado.
  - `chorus_of_damned` (`MINION`, **`80×80`**) — Inspiración: `bck/chorus_of_damned.png` (coro fanático alterado por cánticos astrales).
  - **Jefe — Alto Inquisidor Malcor** (`high_inquisitor_malcor`, `BOSS`, **`128×144`** o `112×112` humano acorazado con estandarte inquisitorial).

---

#### MQ13 — *La Aguja de Highwatch* (~35 min — Clímax del Acto III)
**Sinopsis:** Ascenso a la catedral-observatorio de **Highwatch**, donde el **Alto Prelado Aldric** dirige el ritual del Tercer Manantial para abrir una brecha mayor sobre el reino. Al derrotarlo, el trance astral que nublaba su mente se rompe: el anciano descubre horrorizado que el *Astral Void* no trae salvación sino extinción, y confiesa antes de morir que fue manipulado desde el principio por el **Consejero Real**, quien mató al Rey y está a punto de asumir la **Regencia** en la Alta Capital.

##### Mapa 3.8: `highwatch_base_stair` (*Escalinata de Highwatch*)
- **Tipo:** Mazmorra Sala 1 de 3 (Tramo exterior montañoso con combates).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Larga escalinata de piedra gris-azulada suspendida entre riscos nevados/ventosos, con cristales del *Astral Void* perforando los parapetos y estandartes del Prelado ondeando bajo la aurora violeta.
- **Atmósfera:** `ambient_light: [105, 95, 150]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/highwatch_base_stair/combat_background_01.png`: Escalinata de alta montaña bajo cielo nocturno astral.

##### Mapa 3.9: `highwatch_nave` (*Nave Astral de la Aguja*)
- **Tipo:** Mazmorra Sala 2 de 3 (Puzle de 2 prismas solares + élite).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Catedral monumental con altísimas columnas góticas, alfombra púrpura rasgada y grandes ventanales rotos por donde entra la luz violeta del cielo. En el centro-norte hay dos prismas solares que deben alinearse para disipar la barrera hacia la cima.
- **Atmósfera:** `ambient_light: [95, 85, 145]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/highwatch_nave/combat_background_01.png`: Nave gótica iluminada por haces violetas desde los ventanales.
- **Props (`assets/sprites/props/`):**
  - `sun_prism_pedestal.png` (**`48×64`**): Prisma giratorio de cristal solar (puzle de 2 pedestales).
  - `stained_glass_debris.png` (**`64×48`**): Cristales de colores y escombros.

##### Mapa 3.10: `highwatch_spire_summit` (*Cima de la Aguja*)
- **Tipo:** Mazmorra Sala 3 de 3 (Arena del Jefe Final de Acto III).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Terraza circular de mármol blanco en lo más alto de la torre, sin techo, bajo un remolino estelar violáceo del *Astral Void*. Al norte se alza el altar ritual rodeado de agujas conductoras.
- **Atmósfera:** `ambient_light: [115, 85, 165]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/highwatch_spire_summit/combat_background_01.png`: Plataforma abierta en las nubes bajo una espiral violeta gigante en el cielo.
- **NPC / Boss en Overworld:**
  - **Alto Prelado Aldric:** **`80×96`** (túnicas papales blancas/doradas con estola oscura y vendaje ocular brillante) + portrait `high_prelate.png` (`128×128`).
- **Props (`assets/sprites/props/`):**
  - `void_conduit_spire.png` (**`64×128`**): Obelisco/aguja conductora en los bordes del altar.
  - `prelate_throne_altar.png` (**`96×80`**): Altar ritual de piedra blanca y oro.
- **Enemigos de MQ13 (mirando `→`):**
  - `chorus_of_damned` (`MINION`, **`80×80`**) — Inspiración: `bck/chorus_of_damned.png`.
  - `void_mirror` (`MINION`, **`80×80`**) — Reutilizado.
  - `comet_stalker` (`MINION`, **`80×80`**) — Reutilizado.
  - `celestial_hermit` (`ELITE`, **`112×112`**) — Inspiración: `bck/celestial_hermit.png` (guardián en `highwatch_nave`).
  - **Jefe Final de Acto III — El Alto Prelado Aldric** (`high_prelate_aldric`, `BOSS`, **`128×144`**) — Inspiración directa: **`bck/blind_archbishop.png`** (humano canalizando poder astral que le desborda).

---

### 8. ACTO IV — La Máscara de la Regencia (~2h 10m)

> **Arco del Acto:** El grupo se infiltra en la **Alta Capital**, cruza los **Acueductos**, regresa a las **Criptas Reales** donde comenzó el exilio de Rowan para probar el asesinato del Rey y legitimar su primogenitura, rompe el velo ilusorio sobre la ciudad e irrumpe en el Salón de Audiencias para **desenmascarar a Lord Canciller Vaelor Thorne** como un infiltrado del *Astral Void*.

---

#### MQ14 — *La Ciudad Dorada en Penumbra* (~20 min)
**Sinopsis:** Llegada al Distrito Bajo de la **Alta Capital**. Las calles lucen estandartes de luto real en negro y oro mientras heraldos anuncian la inminente proclamación de **Lord Canciller Vaelor Thorne** como Regente (al haber muerto el Rey sin descendencia legítima). En la taberna *La Corona Quebrada*, el grupo contacta con el **Comandante Garrick** de la vieja Guardia Real, que les facilita el acceso clandestino a los Acueductos.

##### Mapa 4.1: `capital_lower_district` (*Distrito Bajo de la Alta Capital*)
- **Tipo:** Hub de Ciudad Imperial / Safe Zone.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Avenidas empedradas de mármol crema y dorado, arcos imperiales con colgaduras de luto negro/oro, puestos de mercado noble y una gran muralla interior al norte; en el cielo nocturno ya se dibuja una aurora violeta persistente.
- **Atmósfera:** `ambient_light: [160, 150, 190]` (anochecer urbano con tintes astrales), `ambient_particles: "dust"`, farolas doradas `(255, 205, 130)`.
- **Conexiones:**
  - Sur ← Camino Real desde Highwatch.
  - Puerta Taberna → `capital_safehouse_tavern`.
  - Rejilla subterránea (oeste, abierta por Garrick) → `capital_aqueducts_west`.
  - Portón interior (norte, abierto en MQ17–MQ18) → `veil_tower_interior` / `royal_audience_hall`.
- **NPCs:**
  - **Heraldo del Consejo:** `64×80` (`noble_03_lord_morado.png` existente).
  - **Nobles y Ciudadanos (x5):** `64×80` (`noble_01_dama_azul.png`, `noble_02_dama_roja.png`, `noble_10_caballero_copa.png`, `ciudadano_04_mujer_azul.png`, `npc_05_comerciante.png` existentes).
  - **Guardias de Muralla (x2):** `64×80` (`guardia_03_caballero_real.png`, `guardia_10_guardia__ceremonial.png` existentes).
- **Props (`assets/sprites/props/`):**
  - `mourning_royal_banner.png` (**`32×64`**): Estandarte imperial con crespón negro y oro.
  - `capital_street_lamp.png` (**`32×64`**): Farola ornamentada de hierro y oro.
  - `aqueduct_grate_locked.png` (**`64×48`**): Rejilla de acceso subterráneo.
  - `regency_proclamation_pillar.png` (**`48×80`**): Pedestal con el edicto de Regencia de Vaelor Thorne.

##### Mapa 4.2: `capital_safehouse_tavern` (*Taberna La Corona Quebrada*)
- **Tipo:** Interior / Safe Zone (base de operaciones Acto IV: descanso + party + aliados).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Taberna discreta de madera oscura, mapas tácticos de la Capital sobre una mesa trasera y cortinas corridas.
- **Atmósfera:** `ambient_light: [195, 170, 145]`, `ambient_particles: "dust"`, luces cálidas `(255, 190, 110)`.
- **NPCs:**
  - **Comandante Garrick:** `64×80` (`guardia_09_capitan_real.png` existente) + portrait `garrick.png` (`128×128`).
  - **Posadero / Enlace:** `64×80` (`npc_variant_08_mercader_bigote.png` existente).

---

#### MQ15 — *Las Venas Bajo los Muros* (~25 min)
**Sinopsis:** Cruce clandestino por los **Acueductos de la Capital** para llegar al subsuelo de las Criptas Reales. En un rellano seco antes de la ascensión, **Jack y Lyra** comparten su gran momento romántico (se confiesan por fin sus sentimientos antes del asalto final) y **Rowan y Rachel** renuevan su promesa.

##### Mapa 4.3: `capital_aqueducts_west` (*Acueductos — Tramo Oeste*)
- **Tipo:** Mazmorra Sala 1 de 2 (Puzle de 2 válvulas + combates).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Canales subterráneos de piedra verdosa húmeda, arcos de ladrillo antiguo, aguas oscuras con reflejos alquímicos y pasarelas estrechas con compuertas.
- **Atmósfera:** `ambient_light: [100, 120, 130]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/capital_aqueducts_west/combat_background_01.png` y `02.png`: Pasarela de acueducto sobre aguas verdosas iluminadas por antorchas.
- **Props (`assets/sprites/props/`):**
  - `sluice_valve_wheel.png` (**`32×48`**): Rueda de compuerta (activar 2 para drenar el paso este).
  - `sewer_grate_arch.png` (**`64×64`**): Arco enrejado de drenaje.

##### Mapa 4.4: `capital_aqueducts_cistern` (*Cisterna de la Marea Negra*)
- **Tipo:** Mazmorra Sala 2 de 2 (Cámara del Jefe + Escena de campamento).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Gran cisterna circular inundada de agua verdosa turbulenta; al norte se alza una escalinata seca con un farol de campamento que lleva a la entrada oculta de las Criptas Reales.
- **Atmósfera:** `ambient_light: [90, 115, 135]`, `ambient_particles: "spores"`.
- **Props (`assets/sprites/props/`):**
  - `camp_lantern_rest.png` (**`32×32`**): Farol junto al muro donde ocurre la escena de campamento (cura HP/MP).
- **Enemigos de MQ15 (mirando `→`):**
  - `drowned_skulls` (`MINION`, **`80×80`**) — Inspiración: `bck/drowned_skulls.png`.
  - `tide_gravekeeper` (`MINION`, **`80×80`**) — Inspiración: `bck/tide_gravekeeper.png`.
  - `retching_alchemist` (`MINION`, **`80×80`**) — Inspiración: `bck/retching_alchemist.png` (operarios corruptos vertiendo restos de terraformación).
  - **Jefe — Patriarca Ahogado de la Cisterna** (`drowned_patriarch`, `BOSS`, **`128×144`**) — Basado directamente en `bck/drowned_patriarch.png`.

---

#### MQ16 — *Las Criptas Reales* (~30 min)
**Sinopsis:** Regreso al foco donde Rowan descubrió la plaga meses atrás (motivo por el cual Vaelor lo mandó a la incursión fronteriza para matarlo). En el **Sepulcro del Rey**, vencen a la abominación dejada para ocultar el crimen y obtienen dos pruebas decisivas: el rastro del **Veneno Astral** con el que asesinaron al Rey y el **Edicto de Sucesión Real** que reconoce oficialmente a Rowan como su primogénito.

##### Mapa 4.5: `royal_crypts_hall` (*Galería de los Reyes*)
- **Tipo:** Mazmorra Sala 1 de 3.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Pasillos fúnebres de mármol negro y estatuas de antiguos monarcas estranguladas por venas de *Root Blight* roja y violeta.
- **Atmósfera:** `ambient_light: [105, 95, 130]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/royal_crypts_hall/combat_background_01.png`: Galería de estatuas reales cubiertas de raíces negras.

##### Mapa 4.6: `royal_crypts_ossuary` (*Osario Abisal*)
- **Tipo:** Mazmorra Sala 2 de 3 (Puzle de 2 sellos dinásticos que responden al anillo de Rowan).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Cripta profunda con fosas de huesos, raíces pulsantes y dos portones sellados con el escudo Sunwarden de la Corona.
- **Atmósfera:** `ambient_light: [90, 80, 120]`, `ambient_particles: "spores"`.
- **Props (`assets/sprites/props/`):**
  - `bloodline_seal_gate.png` (**`64×96`**): Puerta dinástica sellada.
  - `abysmal_root_veins.png` (**`64×64`**): Racimo de raíces abisales.

##### Mapa 4.7: `royal_crypts_king_tomb` (*Sepulcro del Rey*)
- **Tipo:** Mazmorra Sala 3 de 3 (Arena del Jefe + Pruebas del Magnicidio).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Cámara abovedada majestuosa con el sarcófago del Rey recientemente fallecido en el estrado norte, rodeado de llamas funerarias azul-doradas.
- **Atmósfera:** `ambient_light: [115, 110, 150]`, `ambient_particles: "dust"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/royal_crypts_king_tomb/combat_background_01.png`: Cámara del sarcófago real entre antorchas azules.
- **Props (`assets/sprites/props/`):**
  - `royal_sarcophagus_king.png` (**`96×80`**): Sarcófago del Rey (otorga `royal_succession_decree` y `astral_regicide_proof`).
  - `king_statue_corrupted.png` (**`64×96`**): Estatua real agrietada.
- **Enemigos de MQ16 (mirando `→`):**
  - `crypt_lurker` (`MINION`, **`80×80`**) — Inspiración: `bck/crypt_lurker.png`.
  - `amalgam_of_veins` (`MINION`, **`80×80`**) — Inspiración: `bck/amalgam_of_veins.png`.
  - `scylla_bone_weaver` (`ELITE`, **`112×112`**) — Inspiración: `bck/scylla_bone_weaver.png`.
  - **Jefe — Coloso de las Criptas Reales** (`carrion_behemoth`, `BOSS`, **`128×144`**) — Basado directamente en `bck/carrion_behemoth.png`.

---

#### MQ17 — *La Torre del Velo* (~25 min)
**Sinopsis:** Para que la corte vea la verdad con sus propios ojos, el grupo asalta la **Torre del Velo**, desde donde una noble cómplice de Vaelor mantiene un espejismo dorado que oculta la terraformación de la ciudad. Al romper el Prisma del Velo, toda la Alta Capital descubre el cielo rasgado sobre palacio.

##### Mapa 4.8: `veil_tower_interior` (*Torre del Velo — Ascenso*)
- **Tipo:** Mazmorra Sala 1 de 2 (Ascenso vertical con combates).
- **Dimensiones y Pantallas:** **`640×1080`** (**1×3 pantallas verticales**).
- **Dirección de Arte:** Interior aristocrático en terciopelo carmesí, oro y espejos encantados distorsionando la luz.
- **Atmósfera:** `ambient_light: [140, 105, 145]`, `ambient_particles: "dust"`.

##### Mapa 4.9: `veil_tower_chamber` (*Cámara del Prisma del Velo*)
- **Tipo:** Mazmorra Sala 2 de 2 (Arena del Jefe).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Salón circular acristalado con vistas panorámicas de la capital y un enorme prisma ilusorio central girando sobre un pedestal.
- **Atmósfera:** `ambient_light: [145, 110, 165]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/veil_tower_chamber/combat_background_01.png`: Salón de espejos y cristales con la ciudad bajo el cielo violeta al fondo.
- **Props (`assets/sprites/props/`):**
  - `veil_illusion_prism.png` (**`64×112`**): Prisma gigante del velo ilusorio (`LightSource` `(210, 130, 255)`).
  - `ornate_void_mirror_prop.png` (**`48×80`**): Espejo barroco encantado.
- **Enemigos de MQ17 (mirando `→`):**
  - `void_mirror` (`MINION`, **`80×80`**) — Reutilizado.
  - `hemomancer_acolyte` (`MINION`, **`80×80`**) — Inspiración: `bck/hemomancer_acolyte.png`.
  - `sanguine_thrall` (`MINION`, **`80×80`**) — Inspiración: `bck/sanguine_thrall.png`.
  - **Jefe — Baronesa Vespera, Custodia del Velo** (`baroness_vespera`, `BOSS`, **`128×144`**) — Basada directamente en `bck/baroness_vespera.png`. *(Nota QA: `high_lord_carmilla.png` de `bck/` tiene el borde derecho recortado, por lo que queda descartada en favor de `baroness_vespera.png`).*

---

#### MQ18 — *El Juicio del Regente* (~30 min — Clímax del Acto IV)
**Sinopsis:** En el **Gran Salón de Audiencias**, **Lord Canciller Vaelor Thorne** está a punto de recibir el cetro de Regente ante la nobleza conmocionada por la caída del velo. Rowan irrumpe junto a todo el grupo y el Comandante Garrick, presenta el **Anillo de Lacre**, el **Edicto de Sucesión Real** y las pruebas del magnicidio. **Sister Valora** alza el **Tomo de la Vigilia Solar**: su luz quema el disfraz humano de Vaelor ante toda la corte, **desenmascarándolo como un infiltrado del *Astral Void***. Vaelor arroja la máscara, invoca una vanguardia astral en el salón y abre el paso hacia el **Manantial Primordial** bajo el palacio para completar la terraformación por la fuerza.

##### Mapa 4.10: `royal_audience_hall` (*Gran Salón de Audiencias*)
- **Tipo:** Escenario de Clímax Político + Combate de Acto IV.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Salón imperial solemne de mármol blanco, gran alfombra carmesí hacia el estrado del trono al norte, columnas doradas, altos ventanales rotos mostrando el cielo violáceo.
- **Atmósfera:** `ambient_light: [185, 165, 195]`, `ambient_particles: "dust"` (pasa a `"spores"` tras desenmascarar a Vaelor).
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/royal_audience_hall/combat_background_01.png`: Salón del Trono con grietas astrales rompiendo las vidrieras.
- **NPCs:**
  - **Lord Canciller Vaelor Thorne (Forma Humana Overworld):** **`80×96`** (túnica púrpura y dorada de Canciller Real, inspirado en `noble_03_lord_morado.png` escalado/refinado a figura imponente) + portrait `vaelor_human.png` (`128×128`).
  - **Corte Noble y Guardia Real (x8):** `64×80` (`noble_01`, `noble_02`, `noble_04`, `noble_06`, `noble_07`, `noble_09`, `guardia_03`, `guardia_10` existentes).
- **Props (`assets/sprites/props/`):**
  - `golden_throne_dais.png` (**`128×96`**): Estrado y Trono Real dorado.
  - `regency_scepter_stand.png` (**`32×48`**): Cojín/pedestal con el Cetro de Regencia.
  - `shattered_sun_windows.png` (**`96×80`**): Ventanales astillados por la irrupción astral.
- **Combate Clímax de Acto IV (Vanguardia de Vaelor mientras huye):**
  - **Heraldo de la Corte** (`rift_warden` ascendido, **`128×144`**) + 1 `celestial_hermit` (`112×112`) + 2 `comet_stalker` (`80×80`). *(El enfrentamiento directo contra Vaelor se reserva para el Acto V).*

---

### 9. ACTO V — El Ascenso de Aethelgard (~2h 05m)

> **Arco del Acto:** Con la mascarada rota, Vaelor acelera la terraformación desde el corazón de la capital. El grupo atraviesa las calles invadidas, supera el Santuario de los Antiguos Reyes, derrumba los Pilares del Vacío y derrota a **Lord Canciller Vaelor Thorne** en sus dos formas finales del *Astral Void*, culminando en la coronación de **Rowan y Rachel**.

---

#### MQ19 — *La Capital Terraformada* (~25 min)
**Sinopsis:** Las avenidas de la Alta Capital mutan bajo raíces luminosas y criaturas del *Astral Void* plenamente encarnadas. Garrick y la guardia leal (junto a cameos en retaguardia de los aliados de Wave 2 reclutados) mantienen la línea mientras el grupo se abre camino hacia el Palacio Interior.

##### Mapa 5.1: `capital_avenue_blighted` (*Avenida Real Terraformada*)
- **Tipo:** Zona Urbana Hostil (Tramo 1 de 2).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Gran bulevar real fracturado por raíces negras/violetas colosales, estatuas derribadas y el firmamento dominado por la nebulosa del *Astral Void*.
- **Atmósfera:** `ambient_light: [120, 95, 165]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/capital_avenue_blighted/combat_background_01.png` y `02.png`: Avenida imperial cubierta de raíces bioluminiscentes bajo cielo astral.
- **Props (`assets/sprites/props/`):**
  - `terraform_root_spire.png` (**`96×128`**): Espira masiva de raíces astrales rompiendo el pavimento.
  - `fallen_royal_statue.png` (**`80×64`**): Estatua de caballero Sunwarden derribada.

##### Mapa 5.2: `palace_outer_courtyard` (*Patio del Palacio Interior*)
- **Tipo:** Zona Urbana Hostil (Tramo 2 de 2 + Punto de reagrupamiento con aliados).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Explanada frente a los enormes portones abiertos del Palacio Real; barricadas defensivas de la Guardia Real al sur y un brote masivo de cristales astrales al norte.
- **Atmósfera:** `ambient_light: [115, 90, 160]`, `ambient_particles: "spores"`.
- **Props (`assets/sprites/props/`):**
  - `palace_gates_breached.png` (**`128×96`**): Portones reales forzados por raíces.
- **Enemigos de MQ19 (mirando `→`):**
  - `stareater_wisp` (`80×80`), `comet_stalker` (`80×80`), `void_mirror` (`80×80`), `celestial_hermit` (`112×112`).

---

#### MQ20 — *El Santuario de los Antiguos Reyes* (~30 min)
**Sinopsis:** El Palacio Interior se ha convertido en una catedral astral. Rowan despierta los tres braseros del **Santuario de los Reyes** asumiendo plenamente su sangre y el legado Sunwarden, y derrota al verdugo del vacío que custodia el descenso hacia el Manantial Primordial.

##### Mapa 5.3: `palace_grand_gallery` (*Galería Real Corrompida*)
- **Tipo:** Mazmorra Sala 1 de 3.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Salones palaciegos con tapices desgarrados, columnas flotantes resquebrajadas y vetas doradas/violetas en el suelo.
- **Atmósfera:** `ambient_light: [110, 90, 155]`, `ambient_particles: "spores"`.

##### Mapa 5.4: `palace_sunwarden_sanctum` (*Santuario de los Reyes*)
- **Tipo:** Mazmorra Sala 2 de 3 (Puzle de 3 braseros solares).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Templo interior consagrado a los reyes fundadores de Aethelgard, con tres estatuas monumentales y sus respectivos braseros apagados.
- **Atmósfera:** `ambient_light: [125, 110, 165]`, `ambient_particles: "dust"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/palace_sunwarden_sanctum/combat_background_01.png`: Templo real con estatuas doradas invadidas por niebla violeta.
- **Props (`assets/sprites/props/`):**
  - `ancient_king_brazier.png` (**`48×64`**): Brasero real (encender los 3 para abrir el umbral).
  - `floating_palace_pillar.png` (**`48×96`**): Columna fracturada levitando.
  - `royal_tapestry_torn.png` (**`48×80`**): Tapiz imperial rasgado.

##### Mapa 5.5: `sanctum_threshold_arena` (*Umbral del Trono Profundo*)
- **Tipo:** Mazmorra Sala 3 de 3 (Arena del Jefe).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Puente de mármol suspendido sobre un abismo estrellado que desciende hacia el Nexo.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/sanctum_threshold_arena/combat_background_01.png`: Puente de mármol sobre el abismo estelar.
- **Enemigos de MQ20 (mirando `→`):**
  - `amalgam_of_veins` (`80×80`), `chorus_of_damned` (`80×80`), `scylla_bone_weaver` (`112×112`), `rift_warden` (`112×112`).
  - **Jefe — El Supervisor de Ceniza, Verdugo del Velo** (`ashen_overseer`, `BOSS`, **`128×144`**) — Basado directamente en `bck/ashen_overseer.png`.

---

#### MQ21 — *Los Pilares del Vacío* (~30 min)
**Sinopsis:** En las entrañas del **Manantial Primordial**, tres anclajes astrales sostienen el puente directo hacia el cielo del *Astral Void*. El grupo derriba los tres pilares y destruye la singularidad viviente que sella la entrada al Trono Terraformado.

##### Mapa 5.6: `void_nexus_approach` (*Camino de los Pilares*)
- **Tipo:** Mazmorra Final Sala 1 de 2 (3 objetivos de destrucción + encuentros de alto nivel).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Pasarelas de mármol blanco y raíces negras flotando sobre un océano de nebulosas índigo; tres plataformas laterales albergan sendos Pilares del Vacío.
- **Atmósfera:** `ambient_light: [95, 75, 155]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/void_nexus_approach/combat_background_01.png`: Pasarela flotante sobre constelaciones y raíces oscuras.
- **Props (`assets/sprites/props/`):**
  - `void_anchor_pillar.png` (**`64×128`**): Pilar ancla astral (3 unidades interactivas).

##### Mapa 5.7: `void_nexus_core_gate` (*Antecámara de la Singularidad*)
- **Tipo:** Mazmorra Final Sala 2 de 2 (Mini-Jefe Final + Punto de Descanso/Guardado definitivo).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Plataforma circular frente al portal del Trono Terraformado, con un cristal de brasa solar (curación total + guardado previo al clímax).
- **Props (`assets/sprites/props/`):**
  - `dawn_ember_save_crystal.png` (**`48×64`**): Cristal de descanso y guardado final (`LightSource` `(255, 220, 130)`).
- **Enemigos de MQ21 (mirando `→`):**
  - `stareater_wisp` (`80×80`), `comet_stalker` (`80×80`), `celestial_hermit` (`112×112`).
  - **Jefe — La Singularidad Nula** (`null_singularity`, `BOSS`, **`128×144`**) — Basada directamente en **`bck/null_singularity.png`**.

---

#### MQ22 — *El Trono Terraformado* (~40 min — Jefe Final en 2 Fases + Epílogo Jugable)
**Sinopsis:** En el corazón del Manantial Primordial espera **Lord Canciller Vaelor Thorne** en su verdadera gloria astral. Tras rechazar su oferta de un Aethelgard eterno bajo el vacío, Rowan y su grupo combaten contra Vaelor en **dos fases consecutivas**. Al caer, la brecha celestial se cierra, la *Root Blight* se marchita en todo el reino y la historia culmina en el **Salón de la Coronación**, donde **Rowan acepta el trono junto a Rachel**.

##### Mapa 5.8: `primal_wellspring_throne` (*El Trono Terraformado*)
- **Tipo:** Arena del Jefe Final.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Santuario monumental donde el Trono Real ha quedado fundido con el Manantial Primordial y coronado por una bóveda abierta al cielo ardiente del *Astral Void*.
- **Atmósfera:** `ambient_light: [120, 90, 175]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/primal_wellspring_throne/combat_background_01.png` (Fase 1 — cámara astral con el trono fusionado).
  - `assets/backgrounds/combat/primal_wellspring_throne/combat_background_02.png` (Fase 2 — bóveda despedazada mostrando nebulosas ardientes y estrellas colapsando).
- **Props (`assets/sprites/props/`):**
  - `terraform_throne_nexus.png` (**`160×128`**): Trono envuelto en raíces y luz estelar.
  - `primal_wellspring_halo.png` (**`192×96`**): Halo luminoso del Manantial Primordial en el suelo.
- **Jefe Final — 2 Fases consecutivas (ambos de `bck/`, `128×144` mirando `→`):**
  1. **Fase 1 — Lord Canciller Vaelor, Regente del Vacío** (`vaelor_astral_regent`, `BOSS`, **`128×144`**) — Basado directamente en **`bck/chronomancer_praetor.png`** (ropajes púrpuras y dorados de Canciller mutados en un pretor alado del vacío con orbe cósmico y vórtice astral).
  2. **Fase 2 — Vaelor, la Constelación Devoradora** (`devouring_constellation`, `BOSS`, **`128×144`**) — Basado directamente en **`bck/devouring_constellation.png`** (al caer su forma de regente, absorbe el Manantial Primordial y revela su forma verdadera del *Astral Void*: una deidad cósmica de llamas solares, nebulosas y un agujero negro en el torso).

##### Mapa 5.9: `aethelgard_coronation_hall` (*Salón de la Coronación — Epílogo Jugable*)
- **Tipo:** Epílogo / Safe Zone (variante luminosa y restaurada de `royal_audience_hall`).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas** — reutiliza la estructura de `royal_audience_hall` limpia y bañada en sol dorado).
- **Atmósfera:** `ambient_light: [245, 230, 200]` (amanecer dorado radiante), `ambient_particles: "dust"`.
- **Escena final:** El jugador puede conversar con todos los compañeros (incluido **Elder Tomas**, **Melissa** como nueva Decana del Lyceum, **Sister Valora** reformando el clero, **Jack y Lyra** oficialmente juntos y tomados de la mano, más los compañeros opcionales de Wave 2 que hayan sido reclutados) antes de subir al estrado, donde **Rowan acepta la Corona de Aethelgard junto a Rachel como Reina**, dando inicio a la Edad Dorada que antecede a *Quest for Aethelgard*.

---

## Parte V — Contenido Opcional: Sidequests (`SQ1–SQ11` + Acto I) y Epílogo

### 1. Visión General y Reglas de Diseño

#### Objetivos de esta expansión opcional
1. **Completar el elenco Wave 2 (4 compañeros opcionales):** Dar misiones de reclutamiento completas a **Caelen** (*Frontier Scout*), **Goran** (*Ironclad Berserker*), **Thaddeus** (*Blight Artificer*) y **Zephyr** (*Steppe Minstrel*), rellenando antes los datos mecánicos que faltan en `abilities.py`, `items.py` y `skill_trees.py`.
2. **Dar vida al mundo entre actos ("Mundo Vivo"):** Añadir **3 cacerías de élites** (`SQ5–SQ7`) y **3 misiones de lore y vínculos** (`SQ8–SQ10`) repartidas por hubs y zonas existentes de los Actos II–IV, sin inflar innecesariamente el número de mapas que ilustrar en el futuro.
3. **Culminar con un Superboss opcional en el Acto V (`SQ11`):** *Echo of the First Star* dentro del **Observatorio Sunwarden Hundido** (2 mapas nuevos, nivel recomendado 28–30, equipo *best-in-slot*).
4. **Exprimir al 100% los sprites válidos restantes de `assets/sprites/enemies/bck/`:** Incorporar los **6 sprites intactos sin usar** (`flayed_duelist`, `slag_homunculus`, `furnace_warden`, `ironforge_tyrant`, `molten_sovereign`, `blood_god_avatar`), manteniendo excluido `bck/high_lord_carmilla.png` por recorte lateral en origen.
5. **Recompensa narrativa en el Epílogo:** Los compañeros opcionales reclutados (`caelen`, `goran`, `thaddeus`, `zephyr`) aparecen con diálogos propios en [aethelgard_coronation_hall](../assets/maps/aethelgard_coronation_hall/map.json), y `SQ1` abre un **atajo subterráneo real de 1 salto** entre `oakhaven_village_main` y `amberfell_town`.

#### Reglas Técnicas Obligatorias (idénticas a **Parte IV** de este documento)
- **Idioma in-game:** Todos los títulos de quest, nombres de objetos/enemigos/habilidades y líneas de diálogo en código **deben estar en inglés** para mantener coherencia con el juego existente. Este roadmap se redacta en español.
- **Separación de capas:** Los módulos en `src/data/` y `src/systems/` son de dominio puro y **nunca importan `pygame` ni `src.frontends`** (`tests/test_architecture_boundary.py`).
- **Conexiones bidireccionales obligatorias en `map.json`:** Todo mapa nuevo debe conectarse bidireccionalmente con `trigger_type: "transition"`, spawns libres de colisiones y continuidad cardinal coherente (Oeste ↔ Este, Norte ↔ Sur).
- **Generación greybox no destructiva:** Todo nuevo placeholder pasa por `src/tools/generate_greybox_assets.py` sin sobreescribir PNGs existentes salvo `--force`.
- **Dimensiones estrictas (`aethelgard-asset-guide`):** Jugables/NPC adultos `64×80` (mirando `←`), retratos `128×128`, enemigos `MINION` `80×80` (`→`), `ELITE` `112×112` (`→`), `BOSS` `128×144` (`→`), fondos de combate `1280×720`.

---

### 2. Resumen Maestro de Sidequests (`SQ1–SQ11`)

> Nota: Las 3 sidequests de Acto I (`briarwood_monolith`, `find_lyra` y `bramble_hound_cull`) permanecen activas en `src/data/quests.py`, sumando **14 sidequests totales** junto a `SQ1–SQ11`.

| ID | Quest ID | Título In-Game (EN) | Acto / Ventana | Tipo | Mapas (Nuevos / Reutilizados) | Nv. | Recompensa Clave |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **SQ1** | `sq1_smuggler_tunnels` | *Shadows Under the Pass* | Acto II (desde Amberfell) | Reclutamiento (**Caelen**) | Nuevo: `smuggler_tunnels_pass` / Anclas: `amberfell_town`, `oakhaven_village_main` | 6 | **Caelen** + Atajo Oakhaven↔Amberfell + `shadowweave_cloak` |
| **SQ2** | `sq2_deepforge_vein` | *Fire in the Deep Vein* | Acto II (Posada Amberfell) | Reclutamiento (**Goran**) | Nuevos: `deepforge_mines_entry`, `deepforge_molten_heart` / Anclas: `amberfell_inn_interior`, `amberfell_town` | 9 | **Goran** + `emberforged_greataxe` |
| **SQ3** | `sq3_runaway_experiment` | *The Runaway Experiment* | Acto II/III (tras `mq5_complete`) | Reclutamiento (**Thaddeus**) | Nuevo: `thaddeus_workshop_ruins` / Ancla: `lyceum_courtyard` | 11 | **Thaddeus** + `leyline_capacitor` |
| **SQ4** | `sq4_phantom_regent_ballad` | *The Ballad of the Phantom Regent* | Acto III/IV (tras `mq10_complete`) | Reclutamiento (**Zephyr**) | Nuevo: `highroad_waystation_inn` / Ancla: `lindenbrook_village` | 15 | **Zephyr** + `steppe_songbow` |
| **SQ5** | `sq5_hunt_briarwood_stalker` | *Bounty: The Blightmane Alpha* | Acto II (Tablón Amberfell) | Cacería Élite | Reutilizados: `amberfell_town`, `amberfell_pass_south` | 7 | `frontier_warden_signet` + 400 EXP + 300g |
| **SQ6** | `sq6_hunt_priory_gargoyle` | *Bounty: The Weeping Spire* | Acto III (tras `mq10_complete`) | Cacería Élite | Reutilizados: `broken_light_priory`, `priory_catacombs_upper` | 14 | `sunwarden_aegis_charm` + 950 EXP + 550g |
| **SQ7** | `sq7_hunt_aqueduct_leviathan` | *Bounty: Terror of the Cistern* | Acto IV (tras `mq15_complete`) | Cacería Élite | Reutilizados: `capital_safehouse_tavern`, `capital_aqueducts_cistern` | 20 | `cistern_starlight_blade` + 1500 EXP + 900g |
| **SQ8** | `sq8_oakhaven_letters` | *Letters Across the Blockade* | Acto II (Amberfell ↔ Oakhaven) | Lore / Vínculos | Reutilizados: `amberfell_town`, `oakhaven_village_main` | 6 | `oakhaven_keepsake_locket` + 3× `healing_poultice` |
| **SQ9** | `sq9_torn_psalter` | *Pages of the First Vigil* | Acto III (tras `mq10_complete`) | Lore / Vínculos (Valora y Melissa) | Reutilizados: `broken_light_priory`, `lyceum_courtyard` | 13 | `sunweave_diadem` + 800 EXP + 400g |
| **SQ10** | `sq10_lanterns_of_the_lower_ward` | *Lanterns Before the Dawn* | Acto IV (tras `mq16_complete`) | Lore / Vínculos (Jack/Lyra y Rowan/Rachel) | Reutilizados: `capital_safehouse_tavern`, `capital_lower_district` | 21 | `dawnfire_lantern_charm` + 1200 EXP + 600g |
| **SQ11** | `sq11_echo_of_the_first_star` | *Echo of the First Star* | Acto V (tras `mq21_complete`) | **Superboss Opcional** | Nuevos: `sunken_observatory_entry`, `sunken_observatory_sanctum` / Ancla: `void_nexus_core_gate` | 28–30 | `first_star_blade` + `crown_of_the_first_dawn` + 4000 EXP + 2500g |

**Totales de la expansión:** **11 sidequests** | **7 mapas nuevos** (todos `1280×720`) | **4 compañeros reclutables** | **~3.5–4 horas de contenido**.

---

### 3. Fundación Mecánica Wave 2 (Prerrequisito — Fase S0)

El motor ya soporta reclutamiento escalado al nivel de Rowan (`GameSession.unlock_character(char_id)` en `src/core/session.py`), banquillo ilimitado (`Party.active_members` / `reserve_members` + `PartyView`) y el trigger de diálogo `UNLOCK_CHAR:<char_id>`. Sin embargo, `src/data/characters.py` y `src/data/classes.py` ya referencian IDs para **Goran**, **Zephyr** y **Thaddeus** que todavía no existen en los registros:

#### Inventario exacto a completar en Fase S0

1. **Caelen (`scout`) — Ya operativo en datos:**
   - Habilidades (`twin_daggers`, `venom_strike`, `smoke_bomb`, `shadow_step`, `blade_flurry`) y equipo inicial (`twin_stiletto`, `shadow_leather`) ya existen.
   - `CAELEN_TREE_NODES` ya está registrado en `CHARACTER_TREES`.
   - `assets/sprites/caelen.png` y `assets/portraits/caelen.png` ya existen.
   - *Pendiente de arte futuro:* frames en `assets/sprites/walk/` y `assets/sprites/attack/`.

2. **Goran (`berserker`) — Datos faltantes a crear:**
   - **Habilidades iniciales (`classes.py`):** `skull_cleave` (PHYSICAL, `SINGLE_ENEMY`, alto daño + `WEAKEN`), `blood_rage` (PHYSICAL/SELF, `SELF`, otorga `ATTACK_UP` + `SPEED_UP`).
   - **Habilidades de árbol (`GORAN_TREE_NODES` en `skill_trees.py`, 7 nodos T1–T3):**
     - `earthshatter_blow` (T1, EARTH/PHYSICAL AoE o single pesado + `STUN` chance).
     - `unyielding_roar` (T1, `ALL_ALLIES` otorga `ATTACK_UP` o `SELF` `DEFENSE_UP` + `REGEN`).
     - `molten_rampage` (T2, FIRE `ALL_ENEMIES` + `BURN`).
     - `cataclysm_cleave` (T3 Ultimate, PHYSICAL pesado con alto `crit_bonus` y daño extra vs estados alterados).
   - **Equipo inicial (`items.py`):** `greataxe` (weapon, exclusivo/pesado ATK+), `miner_harness` (armor, DEF+ / HP+).
   - **Greybox placeholders:** `assets/sprites/goran.png` (`64×80`), `assets/portraits/goran.png` (`128×128`).

3. **Zephyr (`bard`) — Datos faltantes a crear:**
   - **Habilidades iniciales (`classes.py`):** `anthem_of_courage` (`ALL_ALLIES`, otorga `ATTACK_UP` + `SPEED_UP`), `dissonant_chord` (DARK/SOUND-flavoured magic/physical, `SINGLE_ENEMY`, aplica `WEAKEN`).
   - **Habilidades de árbol (`ZEPHYR_TREE_NODES` en `skill_trees.py`, 7 nodos T1–T3):**
     - `ballad_of_haste` (T1, `ALL_ALLIES` otorga `SPEED_UP` + ligera curación `HEAL`).
     - `lullaby_arrow` (T1, PHYSICAL `SINGLE_ENEMY`, chance de `STUN`).
     - `encore_crescendo` (T2, HOLY/magic `ALL_ENEMIES` + `DEFENSE_DOWN` / `WEAKEN`).
     - `symphony_of_dawn` (T3 Ultimate, `ALL_ALLIES` curación + `cleanse_status=True` + `ATTACK_UP` y `REGEN`).
   - **Equipo inicial (`items.py`):** `recurve_bow` (weapon, ATK+ / SPD+ / CRIT+), `silk_gambeson` (armor, DEF+ / MDEF+ / SPD+).
   - **Greybox placeholders:** `assets/sprites/zephyr.png` (`64×80`), `assets/portraits/zephyr.png` (`128×128`).

4. **Thaddeus (`artificer`) — Datos faltantes a crear:**
   - **Habilidades iniciales (`classes.py`):** `pyro_flask` (FIRE, `ALL_ENEMIES`, daño ígneo + `BURN`), `clockwork_turret` (PHYSICAL, `SINGLE_ENEMY`, alto poder + `DEFENSE_DOWN`).
   - **Habilidades de árbol (`THADDEUS_TREE_NODES` en `skill_trees.py`, 7 nodos T1–T3):**
     - `frost_grenade` (T1, FROST `ALL_ENEMIES` + `SPEED_DOWN` / `STUN` chance).
     - `aether_overclock` (T1, `SINGLE_ALLY` otorga `MAGIC_UP` + `SPEED_UP`).
     - `shrapnel_barrage` (T2, PHYSICAL `ALL_ENEMIES` + `BLEED`).
     - `leyline_cannon` (T3 Ultimate, alto daño mágico/físico concentrado + `STUN`).
   - **Equipo inicial (`items.py`):** `crystal_blunderbuss` (weapon, ATK+ / MATK+), `tinkerer_coat` (armor, DEF+ / MDEF+ / MP+).
   - **Greybox placeholders:** `assets/sprites/thaddeus.png` (`64×80`), `assets/portraits/thaddeus.png` (`128×128`).

---

### 4. Bloque A — Cadenas de Reclutamiento Wave 2 (`SQ1–SQ4`, 5 Mapas Nuevos)

#### SQ1 — *Shadows Under the Pass* (Reclutamiento de Caelen)
- **Quest ID:** `sq1_smuggler_tunnels`
- **Ventana de disponibilidad:** Acto II, nada más llegar a `amberfell_town` (sin requisito previo de acto avanzado).
- **Sinopsis:** Un enlace herido advierte junto a las murallas de Amberfell que la cuadrilla de **Caelen** (que guiaba a familias desde el bloqueo de Oakhaven por antiguas galerías bajo el paso) ha quedado atrapada por un sicario implacable del Consejo y bestias subterráneas. Limpiar el túnel rescata a Caelen y abre un atajo permanente entre Oakhaven y Amberfell.
- **NPC gancho:** `Injured Smuggler` (`npc_variant_06_viajero_capa.png`) en `amberfell_town` (`x=860, y=355`) → activa `START_QUEST:sq1_smuggler_tunnels` y `SET_FLAG:sq1_started`.

##### Mapa S1.1: `smuggler_tunnels_pass` (*Smuggler's Pass*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Galerías de mampostería antigua y roca caliza húmeda con antorchas de pez, barriles de suministros, carros volcados y dos escotillas ocultas con escalera de mano en los extremos.
- **Atmósfera:** `ambient_light: [125, 115, 138]`, `ambient_particles: "dust"`.
- **Combat Background:** `assets/backgrounds/combat/smuggler_tunnels_pass/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):**
  - `smuggler_crates_stack.png` (`64×48`)
  - `tunnel_support_beams.png` (`48×80`)
  - `secret_hatch_door.png` (`48×48`)
- **Conexiones bidireccionales exactas en `map.json` (Oeste ↔ Este coherente con Amberfell al oeste y Oakhaven al este):**
  1. `amberfell_town` (escotilla/bodega este despejada en `x=920, y=360, 48×48`, `required_flag: "sq1_started"`, `locked_dialogue_id: "sq1_hatch_locked"`) → `smuggler_tunnels_pass` (spawn Oeste `x=96, y=360`).
  2. `smuggler_tunnels_pass` salida Oeste (`x=0, y=310, 48×100`) → `amberfell_town` (spawn `x=860, y=360`).
  3. `smuggler_tunnels_pass` salida Este (`x=1232, y=310, 48×100`, `required_flag: "sq1_complete"`, `locked_dialogue_id: "sq1_oakhaven_exit_locked"`) → `oakhaven_village_main` (spawn plaza sur `x=560, y=520`).
  4. `oakhaven_village_main` escotilla secreta plaza sur (`x=535, y=465, 48×48`, `required_flag: "sq1_complete"`, `locked_dialogue_id: "sq1_oakhaven_hatch_locked"`) → `smuggler_tunnels_pass` (spawn Este `x=1150, y=360`).
- **Enemigos (mirando `→`):**
  - Aleatorios en el túnel: `crypt_lurker` (`80×80`), `council_halberdier` (`80×80`).
  - **Jefe — The Flayed Duelist** (`flayed_duelist`, `BOSS`, **`128×144`**) — Basado directamente en **`assets/sprites/enemies/bck/flayed_duelist.png`** (Nv. 7, débil a `HOLY` / `EARTH`).
- **Flujo y Recompensa:** Al entrar en el túnel, Caelen pide ayuda desde la barricada central; al derrotar a `flayed_duelist` (`SET_FLAG:flayed_duelist_defeated`), hablar con Caelen dispara `UNLOCK_CHAR:caelen`, `SET_FLAG:sq1_complete`, `GIVE_ITEM:shadowweave_cloak` (+350 EXP, +250g) y desbloquea permanentemente la salida este hacia Oakhaven.

---

#### SQ2 — *Fire in the Deep Vein* (Reclutamiento de Goran)
- **Quest ID:** `sq2_deepforge_vein`
- **Ventana de disponibilidad:** Acto II (desde `amberfell_inn_interior`).
- **Sinopsis:** El minero veterano **Goran** advierte en la posada de Amberfell que cuadrillas forzadas por el Consejo perforaron una falla prohibida bajo las **Minas de Hierro Profundo** en busca de cristales Ley para los Geomantes, despertando magma etérico y autómatas fundidos.
- **NPC gancho:** **Goran** en `amberfell_inn_interior` (`x=160, y=145`) → activa `START_QUEST:sq2_deepforge_vein` y `SET_FLAG:sq2_started`.

##### Mapa S1.2: `deepforge_mines_entry` (*Deepforge Mines*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Galería minera con vagonetas volcadas, raíles de hierro, vetas de mineral incandescente en la roca oscura y mineros refugiados junto a la entrada este.
- **Atmósfera:** `ambient_light: [180, 120, 100]`, `ambient_particles: "dust"`, luces cálidas `(255, 130, 50)`.
- **Combat Background:** `assets/backgrounds/combat/deepforge_mines_entry/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `minecart_ore_prop.png` (`64×48`), `glowing_ore_vein.png` (`48×48`).

##### Mapa S1.3: `deepforge_molten_heart` (*Deepforge Molten Heart*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Caverna volcánica abovedada presidida por un yunque colosal rodeado de canales de lava etérica y escoria cristalizada.
- **Atmósfera:** `ambient_light: [195, 110, 90]`, `ambient_particles: "dust"`.
- **Combat Background:** `assets/backgrounds/combat/deepforge_molten_heart/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `molten_anvil_altar.png` (`80×64`), `glowing_ore_vein.png` (`48×48`).
- **Conexiones bidireccionales exactas en `map.json`:**
  1. `amberfell_town` salida Oeste (`x=0, y=310, 48×100`, `required_flag: "sq2_started"`, `locked_dialogue_id: "sq2_mines_locked"`) → `deepforge_mines_entry` (spawn Este `x=1150, y=360`). *(Corredor Oeste `y=290..430` ya libre en `amberfell_town`).*
  2. `deepforge_mines_entry` salida Este (`x=1232, y=310, 48×100`) → `amberfell_town` (spawn `x=96, y=360`).
  3. `deepforge_mines_entry` salida Oeste (`x=0, y=310, 48×100`) → `deepforge_molten_heart` (spawn Este `x=1150, y=360`).
  4. `deepforge_molten_heart` salida Este (`x=1232, y=310, 48×100`) → `deepforge_mines_entry` (spawn `x=96, y=360`).
- **Enemigos (todos de `bck/`, mirando `→`):**
  - Minions aleatorios: `slag_homunculus` (`MINION`, **`80×80`** — `bck/slag_homunculus.png`), `cinder_sprite` (`MINION`, `80×80`).
  - Élites en galería/antecámara: `furnace_warden` (`ELITE`, **`112×112`** — `bck/furnace_warden.png`), `ironforge_tyrant` (`ELITE`, **`112×112`** — `bck/ironforge_tyrant.png`, combate opcional/guarda en la entrada de la cámara fundida).
  - **Jefe — The Molten Sovereign** (`molten_sovereign`, `BOSS`, **`128×144`**) — Basado directamente en **`bck/molten_sovereign.png`** (Nv. 10, débil a `FROST` / `EARTH`, resiste `FIRE`).
- **Flujo y Recompensa:** Al derrotar a `molten_sovereign` (`SET_FLAG:molten_sovereign_defeated`), Goran en la cámara sella la veta y se une permanentemente (`UNLOCK_CHAR:goran`, `SET_FLAG:sq2_complete`, `GIVE_ITEM:emberforged_greataxe`, +600 EXP, +400g).

---

#### SQ3 — *The Runaway Experiment* (Reclutamiento de Thaddeus)
- **Quest ID:** `sq3_runaway_experiment`
- **Ventana de disponibilidad:** Acto II/III (en `lyceum_courtyard`, tras `mq5_complete`).
- **Sinopsis:** El inventor excéntrico **Thaddeus** ha improvisado un taller en una ruina Ley anexa al oeste del Lyceum para destilar contra-sueros de *Root Blight*, pero una bobina de cristal sobrecargada ha enloquecido a su autómata blindado principal.
- **NPC gancho:** **Thaddeus** en `lyceum_courtyard` (`x=140, y=290`, visible/habilitado desde `mq5_complete`) → activa `START_QUEST:sq3_runaway_experiment` y `SET_FLAG:sq3_started`.

##### Mapa S1.4: `thaddeus_workshop_ruins` (*Thaddeus' Ley Workshop*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Ruinas académicas adaptadas con bancos de latón, tuberías de cobre, dos bobinas de cristal Ley chispoteantes y cajas de engranajes destruidos.
- **Atmósfera:** `ambient_light: [140, 155, 185]`, `ambient_particles: "spores"`, luces cyan `(110, 220, 255)`.
- **Combat Background:** `assets/backgrounds/combat/thaddeus_workshop_ruins/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `clockwork_workbench.png` (`96×64`), `unstable_crystal_coil.png` (`48×80`), `scrap_automaton_pile.png` (`64×48`).
- **Conexiones bidireccionales exactas en `map.json`:**
  1. `lyceum_courtyard` salida Oeste (`x=0, y=300, 48×120`, `required_flag: "sq3_started"`, `locked_dialogue_id: "sq3_workshop_locked"`) → `thaddeus_workshop_ruins` (spawn Este `x=1150, y=360`). *(Corredor Oeste `y=280..440` ya libre en `lyceum_courtyard`).*
  2. `thaddeus_workshop_ruins` salida Este (`x=1232, y=310, 48×100`) → `lyceum_courtyard` (spawn `x=96, y=360`).
- **Puzle y Enemigos:**
  - Primero hay que estabilizar las **2 bobinas Ley** (`PUZZLE_NODE:sq3_coil_a` y `PUZZLE_NODE:sq3_coil_b`, prefijo `sq3_coil_` → `SET_FLAG:sq3_coils_stabilized`) para desactivar el escudo del núcleo central.
  - Aleatorios: `clockwork_flayer` (`80×80`), `retching_alchemist` (`80×80`), `possessed_grimoire` (`80×80`).
  - **Jefe — Brass Tyrant Mk. IV** (`brass_tyrant_mk4`, `BOSS`, **`128×144`** — reutiliza sprite de alta gama `bck/ironforge_tyrant.png` o variante latón sobrecargada; Nv. 12, débil a `FROST` / `DARK`).
- **Recompensa:** Tras vencer (`SET_FLAG:brass_tyrant_defeated`), Thaddeus se une (`UNLOCK_CHAR:thaddeus`, `SET_FLAG:sq3_complete`, `GIVE_ITEM:leyline_capacitor`, +750 EXP, +450g).

---

#### SQ4 — *The Ballad of the Phantom Regent* (Reclutamiento de Zephyr)
- **Quest ID:** `sq4_phantom_regent_ballad`
- **Ventana de disponibilidad:** Acto III/IV (desde `lindenbrook_village`, disponible tras `mq10_complete`).
- **Sinopsis:** El bardo errante **Zephyr** compuso una balada satírica que enumera en clave a los nobles sobornados por Lord Vaelor. En represalia, acólitos carmesíes ligados a la corte sitiaron la posada del Camino Real al oeste de Lindenbrook y sustrajeron su laúd, donde oculta el pergamino de nombres.
- **NPC gancho:** `Travelling Stagehand` (`ciudadano_08_hombre_viajero.png`) en `lindenbrook_village` (`x=140, y=310`) → activa `START_QUEST:sq4_phantom_regent_ballad` y `SET_FLAG:sq4_started`.

##### Mapa S1.5: `highroad_waystation_inn` (*Highroad Waystation*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Parador amurallado junto a la calzada imperial, con carruaje detenido, cartel de "Se Busca" contra Zephyr y un soto de cipreses al fondo donde los acólitos levantan un altar carmesí improvisado.
- **Atmósfera:** `ambient_light: [165, 130, 145]` (crepúsculo carmesí), `ambient_particles: "leaves"`.
- **Combat Background:** `assets/backgrounds/combat/highroad_waystation_inn/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `traveler_stagecoach.png` (`128×80`), `wanted_minstrel_poster.png` (`32×48`), `camp_ambush_tent.png` (`80×64`).
- **Conexiones bidireccionales exactas en `map.json`:**
  1. `lindenbrook_village` salida Oeste (`x=0, y=310, 48×100`, `required_flag: "sq4_started"`, `locked_dialogue_id: "sq4_waystation_locked"`) → `highroad_waystation_inn` (spawn Este `x=1150, y=360`). *(Corredor Oeste `y=270..580` ya libre en `lindenbrook_village`).*
  2. `highroad_waystation_inn` salida Este (`x=1232, y=310, 48×100`) → `lindenbrook_village` (spawn `x=96, y=360`).
- **Enemigos (`bck/`):**
  - Aleatorios: `hemomancer_acolyte` (`80×80`), `sanguine_thrall` (`80×80`).
  - **Jefe — Crimson Pact Avatar** (`blood_god_avatar`, `BOSS`, **`128×144`**) — Basado directamente en **`bck/blood_god_avatar.png`** (Nv. 16, débil a `HOLY` / `FROST`).
- **Recompensa:** Al derrotar al Avatar (`SET_FLAG:blood_god_avatar_defeated`), Zephyr recupera su laúd y se une al grupo (`UNLOCK_CHAR:zephyr`, `SET_FLAG:sq4_complete`, `GIVE_ITEM:steppe_songbow`, +1100 EXP, +650g).

---

### 5. Bloque B — Cacerías de Élites en Mapas Existentes (`SQ5–SQ7`, 0 Mapas Nuevos)

Las cacerías aprovechan mapas existentes con **encuentros únicos activados por flag** (`ELITE`, `112×112`), de modo que volver a zonas visitadas ofrece desafíos tácticos nuevos y equipo único.

#### SQ5 — *Bounty: The Blightmane Alpha* (Acto II)
- **Quest ID:** `sq5_hunt_briarwood_stalker`
- **Contrato:** `amberfell_notice_board_dlg` en `amberfell_town` añade una opción de contrato opcional (`SET_FLAG:sq5_started`, `START_QUEST:sq5_hunt_briarwood_stalker`).
- **Ubicación del objetivo:** `amberfell_pass_south` (escena/marcador de rastro bestial al abrigo del risco norte, visible cuando `sq5_started && !sq5_hunt_defeated`).
- **Élite:** `blightmane_alpha` (`ELITE`, **`112×112`**, Nv. 8 — alfa mutado con `BLEED` y velocidad alta, débil a `FIRE` / `HOLY`).
- **Recompensa:** Regresar al tablón o al Capitán Alaric en `amberfell_town` tras derrotarlo entrega **`frontier_warden_signet`** (Accessory: +4 ATK, +4 SPD, +5% Crit), +400 EXP, +300g.

#### SQ6 — *Bounty: The Weeping Spire* (Acto III)
- **Quest ID:** `sq6_hunt_priory_gargoyle`
- **Contrato:** Novicia/Custodia de suministros en `broken_light_priory` tras `mq10_complete` (cuando las catacumbas ya están desbloqueadas) informa de una gárgola animada por el vacío que bloquea los osarios antiguos.
- **Ubicación del objetivo:** `priory_catacombs_upper` (ala lateral de los incensarios).
- **Élite:** `obsidian_reliquary_warden` (`ELITE`, **`112×112`**, Nv. 15 — defensa elevada + `STUN`, débil a `EARTH` / `HOLY`).
- **Recompensa:** Entrega en `broken_light_priory`: **`sunwarden_aegis_charm`** (Accessory: +8 DEF, +8 MDEF, +30 Max HP), +950 EXP, +550g.

#### SQ7 — *Bounty: Terror of the Cistern* (Acto IV)
- **Quest ID:** `sq7_hunt_aqueduct_leviathan`
- **Contrato:** Enlace de la resistencia en `capital_safehouse_tavern` tras `mq15_complete` (después de drenar/cruzar las cisternas reales).
- **Ubicación del objetivo:** `capital_aqueducts_cistern` (borde del estanque profundo).
- **Élite:** `abyssal_cistern_maw` (`ELITE`, **`112×112`**, Nv. 21 — terror abisal con `POISON` / `WEAKEN`, débil a `FIRE` / `HOLY`).
- **Recompensa:** Entrega en `capital_safehouse_tavern`: **`cistern_starlight_blade`** (Weapon: +22 ATK, +8 MATK, +5% Crit), +1500 EXP, +900g.

---

### 6. Bloque C — Lore y Vínculos en Hubs Existentes (`SQ8–SQ10`, 0 Mapas Nuevos)

#### SQ8 — *Letters Across the Blockade* (Acto II)
- **Quest ID:** `sq8_oakhaven_letters`
- **Inicio:** Ciudadano preocupado / Mensajero en `amberfell_town` tras `mq4_complete` entrega un fajo sellado de cartas familiares para **Elder Tomas** en Oakhaven (si ya completaste `SQ1`, el jugador puede cruzar en 1 minuto por el atajo subterráneo de Caelen).
- **Flujo:** `amberfell_town` → entregar cartas a Elder Tomas en `oakhaven_village_main` (`townhall_interior_oakhaven` o plaza) → recibir respuesta y pruebas del aislamiento del Consejo → volver a `amberfell_town`.
- **Recompensa:** **`oakhaven_keepsake_locket`** (Accessory: +25 Max HP, +4 MDEF) + 3× `healing_poultice`, +350 EXP, +250g.

#### SQ9 — *Pages of the First Vigil* (Acto III)
- **Quest ID:** `sq9_torn_psalter`
- **Inicio:** **Sister Valora** y una clériga en `broken_light_priory` (tras `mq10_complete`) descubren que al *Tomo de la Vigilia Solar* le faltan tres folios arrancados siglos atrás y guardados en el archivo abierto del Lyceum.
- **Flujo:** Hablar con la archivera/erudito en `lyceum_courtyard` → cotejar el estandarte/atril con **Melissa** y Valora (diálogo sobre la reconciliación entre fe solar y Ley) → devolver los folios en `broken_light_priory`.
- **Recompensa:** **`sunweave_diadem`** (Accessory: +8 MATK, +15 Max MP, +6 MDEF — ideal para Valora, Lyra, Melissa o Rachel), +800 EXP, +400g.

#### SQ10 — *Lanterns Before the Dawn* (Acto IV)
- **Quest ID:** `sq10_lanterns_of_the_lower_ward`
- **Inicio:** En `capital_safehouse_tavern` tras `mq16_complete`, un superviviente del distrito bajo pide restaurar los **3 faroles solares de ronda** (`PUZZLE_NODE:sq10_lantern_1/2/3`) en `capital_lower_district` antes del asalto al palacio para guiar a los civiles hacia los refugios.
- **Flujo:** Encender los 3 faroles en `capital_lower_district` → escena breve de respiro donde **Jack y Lyra** prometen cuidarse pase lo que pase en palacio y **Rowan y Rachel** recuerdan su primera misión en la frontera → regresar a `capital_safehouse_tavern`.
- **Recompensa:** **`dawnfire_lantern_charm`** (Accessory: +15 Max HP, +15 Max MP, +6 DEF, +6 MDEF), +1200 EXP, +600g.

---

### 7. Bloque D — Superboss Opcional del Acto V (`SQ11`, 2 Mapas Nuevos)

#### SQ11 — *Echo of the First Star* (Nv. 28–30)
- **Quest ID:** `sq11_echo_of_the_first_star`
- **Ventana de disponibilidad:** Acto V, justo en la antecámara final (`void_nexus_core_gate`), tras derrotar a `null_singularity` (`mq21_complete`) y antes de cruzar hacia el Trono Terraformado.
- **Sinopsis:** Junto al cristal solar de descanso de `void_nexus_core_gate`, un **Astrolabio Estelar Quebrado** reacciona ante el linaje de Rowan y revela una cámara sellada por los Primeros Sunwardens: el **Observatorio Hundido**, donde encerraron el primer fragmento consciente del *Astral Void* que intentó caer sobre Aethelgard mil años atrás. Derrotarlo despoja a la corrupción astral de su ancla más antigua y otorga reliquias legendarias para el combate final contra Vaelor.
- **NPC / Prop gancho:** `broken_starlight_astrolabe.png` (`48×64`) en el flanco este de `void_nexus_core_gate` (`x=790, y=460`) → activa `START_QUEST:sq11_echo_of_the_first_star` y `SET_FLAG:sq11_observatory_unlocked`.

##### Mapa S2.1: `sunken_observatory_entry` (*Sunken Observatory Gallery*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Planetario antiguo tallado en mármol estelar flotando sobre el vacío; pasarelas doradas partidas por esferas celestes detenidas en el tiempo.
- **Atmósfera:** `ambient_light: [95, 85, 165]`, `ambient_particles: "spores"`, luces azul/dorado estelar `(140, 210, 255)`.
- **Combat Background:** `assets/backgrounds/combat/sunken_observatory_entry/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `celestial_orrery_pedestal.png` (`48×80` × 3 nodos de puzle: `PUZZLE_NODE:sq11_orrery_1/2/3` → `SET_FLAG:sq11_orrery_aligned`).
- **Encuentros:** `stareater_wisp`, `comet_stalker`, `celestial_hermit` (versión Acto V de alto nivel).

##### Mapa S2.2: `sunken_observatory_sanctum` (*First Star Sanctum*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Cúpula celeste agrietada abierta a una nebulosa blanca-violácea; espejo solar roto en el suelo bajo el **Eco de la Primera Estrella**.
- **Atmósfera:** `ambient_light: [110, 95, 180]`, `ambient_particles: "spores"`.
- **Combat Background:** `assets/backgrounds/combat/sunken_observatory_sanctum/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `first_star_mirror_altar.png` (`128×80`).
- **Conexiones bidireccionales exactas en `map.json`:**
  1. `void_nexus_core_gate`: En Fase S2 se abre el corredor Este (`x=860..1280, y=290..430` dividiendo `vcg_e`) con transición Este (`x=1232, y=310, 48×100`, `required_flag: "sq11_observatory_unlocked"`, `locked_dialogue_id: "sq11_observatory_locked"`) → `sunken_observatory_entry` (spawn Oeste `x=96, y=360`).
  2. `sunken_observatory_entry` salida Oeste (`x=0, y=310, 48×100`) → `void_nexus_core_gate` (spawn `x=1140, y=360`).
  3. `sunken_observatory_entry` salida Norte (`x=580, y=0, 120×48`, `required_flag: "sq11_orrery_aligned"`, `locked_dialogue_id: "sq11_sanctum_sealed"`) → `sunken_observatory_sanctum` (spawn Sur `x=640, y=620`).
  4. `sunken_observatory_sanctum` salida Sur (`x=580, y=672, 120×48`) → `sunken_observatory_entry` (spawn Norte `x=640, y=96`).
- **Superboss — Echo of the First Star** (`echo_of_the_first_star`, `BOSS`, **`128×144`**, Nv. 30):
  - Stats de endgame exigente (HP ~2600+, múltiples golpes mágicos/físicos astrales y debuffs de `WEAKEN`/`STUN`, débil a `HOLY` y `PHYSICAL`, resiste `DARK`).
- **Recompensas (*Best-in-Slot*):**
  - **`first_star_blade`** (Weapon: +34 ATK, +16 MATK, +12% Crit)
  - **`crown_of_the_first_dawn`** (Accessory: +45 Max HP, +25 Max MP, +12 DEF, +12 MDEF, +5 SPD)
  - +4000 EXP, +2500g, `SET_FLAG:echo_first_star_defeated`, `SET_FLAG:sq11_complete`.

---

### 8. Bloque E — Integración en el Epílogo (`aethelgard_coronation_hall`)

Cuando el jugador derrota a Vaelor en `MQ22` y camina por el Salón de la Coronación:
- **Cameos condicionales Wave 2:** Añadimos 4 NPCs/zonas de diálogo condicionales (o un punto de diálogo por compañero cuyas líneas responden solo si está reclutado en `session.has_character(...)` / `sqX_complete`, ocultándose o mostrando un guardia genérico si no fue reclutado):
  - **Caelen** (`sq1_complete`): celebra mantener limpia la vieja ruta fronteriza y bromea con las patrullas reales.
  - **Goran** (`sq2_complete`): promete forjar nuevas armas de paz en Hierro Profundo para la guardia de Rowan.
  - **Thaddeus** (`sq3_complete`): muestra un faro Ley estabilizado sin esporas que iluminará las provincias.
  - **Zephyr** (`sq4_complete`): recita los primeros versos de *"The Ballad of the Sunwarden King and the Orchid Queen"*.
- **Reconocimiento de `sq11_complete`:** Melissa y Elder Tomas añaden un comentario opcional admirando cómo el grupo silenció hasta el *Echo of the First Star*.

---

### 9. Planificación de Implementación por Fases (`S0`, `S1`, `S2`)

#### Estado Actual de Fases

| Fase | Nombre | Estado | Mapas Nuevos | Objetivo Clave |
| :--- | :--- | :---: | :---: | :--- |
| **Fase S0** | Fundación Mecánica Wave 2 y Placeholders | `Completada` | 0 | Completar habilidades, equipo, skill trees y placeholders de Goran, Zephyr y Thaddeus |
| **Fase S1** | Reclutamientos Wave 2 (`SQ1–SQ4`) | `Completada` | 5 | Implementar 4 cadenas de reclutamiento, 6 sprites `bck/`, atajo SQ1 y tests E2E |
| **Fase S2** | Mundo Vivo (`SQ5–SQ10`), Superboss (`SQ11`), Epílogo y Guías | `Completada` | 2 | Implementar cacerías, misiones de lore, Observatorio Hundido, cameos de Epílogo y sync de guías |

---

#### Fase S0 — Fundación Mecánica Wave 2 y Placeholders
- **Objetivo:** Dejar a **Caelen, Goran, Zephyr y Thaddeus** 100% válidos para instanciar, subir de nivel, desbloquear nodos en Skill Tree, renderizar sprite/portrait en combate/party UI y guardar/cargar partida sin `KeyError`.
- **Archivos a modificar/crear:**
  1. `src/data/abilities.py`: Añadir las 6 habilidades iniciales faltantes (`skull_cleave`, `blood_rage`, `anthem_of_courage`, `dissonant_chord`, `pyro_flask`, `clockwork_turret`) + las 12 habilidades desbloqueables de sus árboles (4 por personaje).
  2. `src/data/items.py`: Añadir los 6 equipos iniciales faltantes (`greataxe`, `miner_harness`, `recurve_bow`, `silk_gambeson`, `crystal_blunderbuss`, `tinkerer_coat`).
  3. `src/data/skill_trees.py`: Añadir `GORAN_TREE_NODES`, `ZEPHYR_TREE_NODES`, `THADDEUS_TREE_NODES` y registrarlos en `CHARACTER_TREES`.
  4. `src/tools/generate_greybox_assets.py`: Generar placeholders (`64×80` sprites y `128×128` portraits) para `goran`, `zephyr` y `thaddeus`.
  5. `tests/test_wave2_characters.py`: Verificar creación (`create_character`), `unlock_character`, validez de todas las `starting_abilities`, equipamiento inicial en `ITEM_REGISTRY`, `CHARACTER_TREES`, subida de nivel y serialización `Party.to_dict()`/`from_dict()`.
- **Criterios de verificación:**
  - `.venv\Scripts\python.exe -m pytest -q` (todos los tests existentes + `test_wave2_characters.py` en verde).
  - `.venv\Scripts\python.exe -m ruff check src tests` sin errores.

#### Fase S1 — Reclutamientos Wave 2 (`SQ1–SQ4`, 5 Mapas Greybox y 6 Sprites `bck/`)
- **Objetivo:** Hacer jugables de principio a fin las 4 sidequests de reclutamiento Wave 2, con atajo real Oakhaven↔Amberfell y aprovechamiento completo de los 6 sprites restantes de `bck/`.
- **Archivos a modificar/crear:**
  1. `src/data/story/sidequests_wave2_data.py` (nuevo módulo puro): `SIDEQUEST_W2_QUESTS`, `SIDEQUEST_W2_DIALOGUES`, `SIDEQUEST_W2_ENEMIES`, `SIDEQUEST_W2_ITEMS`, `SIDEQUEST_W2_ENCOUNTERS`.
  2. Wiring en registros: `src/data/quests.py`, `src/data/dialogues.py`, `src/data/enemies.py`, `src/data/items.py`, `src/systems/exploration/encounter_system.py`.
  3. Hooks de combate/diálogo: `src/frontends/pygame_ce/views/combat_view.py` (flags post-victoria para `flayed_duelist`, `molten_sovereign`, `brass_tyrant_mk4`, `blood_god_avatar`) y `src/frontends/pygame_ce/views/dialogue_view.py` (arranque de combates scripted `SQ1–SQ4` y estados post-derrota).
  4. `src/tools/generate_greybox_assets.py`:
     - Promocionar/normalizar `flayed_duelist`, `slag_homunculus`, `furnace_warden`, `ironforge_tyrant`, `molten_sovereign`, `blood_god_avatar` desde `assets/sprites/enemies/bck/`.
     - Generar 5 mapas greybox (`smuggler_tunnels_pass`, `deepforge_mines_entry`, `deepforge_molten_heart`, `thaddeus_workshop_ruins`, `highroad_waystation_inn`) + combat BGs + props + añadir triggers de inicio y **transiciones bidireccionales** en las anclas (`amberfell_town`, `oakhaven_village_main`, `amberfell_inn_interior`, `lyceum_courtyard`, `lindenbrook_village`).
  5. `tests/test_sidequests_wave2_flow.py`: Validación E2E del flujo completo de `SQ1–SQ4`, desbloqueo de los 4 compañeros, atajo bidireccional Oakhaven↔Amberfell y test de conectividad cardinal sin colisiones bloqueantes.
- **Criterios de verificación:**
  - `.venv\Scripts\python.exe -m pytest -q` y `.venv\Scripts\python.exe -m ruff check src tests` en verde.

#### Fase S2 — Mundo Vivo (`SQ5–SQ10`), Superboss (`SQ11`), Epílogo y Sincronización
- **Objetivo:** Completar las 3 cacerías de élites, las 3 misiones de lore, el Superboss del Acto V en los 2 mapas del Observatorio Hundido, los cameos del Epílogo y la documentación para desarrolladores.
- **Archivos a modificar/crear:**
  1. `src/data/story/sidequests_world_data.py` (nuevo módulo puro): `SIDEQUEST_WORLD_QUESTS`, `SIDEQUEST_WORLD_DIALOGUES`, `SIDEQUEST_WORLD_ENEMIES`, `SIDEQUEST_WORLD_ITEMS`, `SIDEQUEST_WORLD_ENCOUNTERS`.
  2. Wiring en `quests.py`, `dialogues.py`, `enemies.py`, `items.py`, `encounter_system.py`.
  3. Hooks de combate/diálogo en `combat_view.py` (`blightmane_alpha`, `obsidian_reliquary_warden`, `abyssal_cistern_maw`, `echo_of_the_first_star`) y `dialogue_view.py` (incluyendo comprobación dinámica de compañeros Wave 2 reclutados para el Epílogo o triggers condicionales por flag `sqX_complete`).
  4. `src/tools/generate_greybox_assets.py`:
     - Generar `sunken_observatory_entry` y `sunken_observatory_sanctum` (`1280×720`) + abrir el pasillo Este en `void_nexus_core_gate` (`vcg_e` → `vcg_e_n` + `vcg_e_s`) + props y triggers de `SQ5–SQ11` y cameos en `aethelgard_coronation_hall`.
     - Generar placeholders de los 3 élites nuevos (`112×112`) y del superboss `echo_of_the_first_star` (`128×144` + portrait `128×128`).
  5. `tests/test_sidequests_world_and_superboss.py`: Verificar progresión completa `SQ5–SQ11`, transiciones bidireccionales hacia el Observatorio Hundido, recompensas BiS y diálogos condicionales en `aethelgard_coronation_hall`.
  6. Sincronización de guías: `docs/DEVELOPER_GUIDE.md` y `.agents/skills/aethelgard-dev-guide/SKILL.md` (documentar módulos `sidequests_wave2_data.py`, `sidequests_world_data.py`, triggers y nuevos registries).
- **Criterios de verificación:**
  - `.venv\Scripts\python.exe -m pytest -q` (suite completa: campaña principal + sidequests + arquitectura) y `.venv\Scripts\python.exe -m ruff check src tests` en verde.

---

## Parte VI — Checklist Consolidado de Producción de Arte Final

### A. Mapas (63 totales: 12 con arte HD-2D final / 51 en greybox)

- **Completados con arte HD-2D final (`12×`):**
  - **Acto I completo (`10×`):** `oakhaven_village`, `oakhaven_village_main`, `inn_interior_oakhaven`, `shop_interior_oakhaven`, `armory_interior_oakhaven`, `townhall_interior_oakhaven`, `briarwood_verge`, `rooted_hollows`, `amberfell_pass_south`, `amberfell_pass_north`.
  - **Acto II inicio (`2×`):** `amberfell_town`, `amberfell_inn_interior`.
- **Pendientes de sustituir greybox (`51×`):**
  - **Acto II (MQ5–MQ8):** `greywood_mire_west`, `greywood_spore_hollow`, `lyceum_courtyard`, `lyceum_sealed_wing`, `lyceum_observatory_vault`, `whitebridge_hamlet`, `wellspring_sanctum_entry`, `wellspring_catacombs`, `east_wellspring_altar`.
  - **Acto III (MQ9–MQ13):** `broken_light_priory`, `priory_chapel_interior`, `priory_catacombs_upper`, `priory_reliquary_sanctum`, `lindenbrook_village`, `rowan_mother_cottage`, `broken_light_priory_siege`, `highwatch_base_stair`, `highwatch_nave`, `highwatch_spire_summit`.
  - **Acto IV (MQ14–MQ18):** `capital_lower_district`, `capital_safehouse_tavern`, `capital_aqueducts_west`, `capital_aqueducts_cistern`, `royal_crypts_hall`, `royal_crypts_ossuary`, `royal_crypts_king_tomb`, `veil_tower_interior`, `veil_tower_chamber`, `royal_audience_hall`.
  - **Acto V (MQ19–MQ22):** `capital_avenue_blighted`, `palace_outer_courtyard`, `palace_grand_gallery`, `palace_sunwarden_sanctum`, `sanctum_threshold_arena`, `void_nexus_approach`, `void_nexus_core_gate`, `primal_wellspring_throne`, `aethelgard_coronation_hall`.
  - **Sidequests (`7×`, todos `1280×720`):** `smuggler_tunnels_pass`, `deepforge_mines_entry`, `deepforge_molten_heart`, `thaddeus_workshop_ruins`, `highroad_waystation_inn`, `sunken_observatory_entry`, `sunken_observatory_sanctum` (+ sus 7 combat backgrounds `1280×720`).
  - **Interiores placeholder de Armerías y Tiendas (`6×`, `640×360`):** `armory_interior_amberfell`, `shop_interior_amberfell`, `armory_interior_priory`, `shop_interior_priory`, `armory_interior_capital`, `shop_interior_capital`.

### B. Personajes Jugables (`10/10` completos)
- **Completados:** **Rowan, Rachel, Lyra, Melissa, Jack, Sister Valora, Caelen, Goran, Thaddeus y Zephyr** ya cuentan con sprite de combate, portrait `128×128`, 2 poses de ataque/hechizo en `assets/sprites/characters/<id>/attack/` y VFX propios en `skill_vfx.py`.
- *Opcional futuro:* `walk/` sheets dedicadas si se amplía la animación direccional en overworld.

### C. Enemigos y Props Clave
- **Jefes principales desde `assets/sprites/enemies/bck/` (`12×`):** `verdant_abomination`, `inquisitor_automaton`, `rift_warden`, `crimson_gargoyle`, `blind_archbishop` (`high_prelate_aldric`), `drowned_patriarch`, `carrion_behemoth`, `baroness_vespera`, `ashen_overseer`, `null_singularity`, `chronomancer_praetor` (`vaelor_astral_regent`), `devouring_constellation`.
- **Enemigos/Jefes de Sidequests desde `bck/` (`6×`):** `flayed_duelist`, `slag_homunculus`, `furnace_warden`, `ironforge_tyrant`, `molten_sovereign`, `blood_god_avatar` (`high_lord_carmilla.png` descartado por recorte lateral en origen).
- **Enemigos humanos/nuevos por ilustrar o pulir:** `council_halberdier`, `council_crossbowman`, `council_captain_varrick`, `inquisitor_solarius`, `high_inquisitor_malcor`, `blightmane_alpha` (`112×112`), `obsidian_reliquary_warden` (`112×112`), `abyssal_cistern_maw` (`112×112`), `echo_of_the_first_star` (`128×144` + portrait `128×128`).
- **Props clave de Sidequests (`15×`):** `smuggler_crates_stack`, `tunnel_support_beams`, `secret_hatch_door`, `minecart_ore_prop`, `glowing_ore_vein`, `molten_anvil_altar`, `clockwork_workbench`, `unstable_crystal_coil`, `scrap_automaton_pile`, `traveler_stagecoach`, `wanted_minstrel_poster`, `camp_ambush_tent`, `broken_starlight_astrolabe`, `celestial_orrery_pedestal`, `first_star_mirror_altar`.


---

## Parte VII — Roadmap v2.0: Identidad Propia, Combate, Narrativa y Lanzamiento Comercial

### 1. Visión, Filosofía e Identidad Propia (`v2.0`)

- **Filosofía ("Cartucho de SNES"):** Juego completo y cerrado de salida; cero DLCs, cero microtransacciones, cero parches interminables ni relleno artificial. Historia que enganche y merezca pararse a leer, respaldada por el canon oficial (terraformación oculta del *Astral Void*, conspiración política de **Vaelor Thorne** vs. fe manipulada de **Aldric**, linaje bastardo de **Rowan** y su vínculo con **Rachel**, y un elenco coral de **10 personajes jugables**).
- **Anti-metas explícitas:**
  - No copiar barras ajenas (*Overdrive*, *Break & Boost*).
  - Sin QTEs / *Timed Hits* de reflejos en combate.
  - Sin sistemas de relleno que dispersen el foco (minijuegos desconectados, ciclo día/noche, reconstrucción de base o *reward boards* genéricos).
  - Sin fricción gratuita de los 90 (perder 30 minutos al morir, grindeo forzado o peleas eternas contra enemigos débiles).

#### Resumen de las 8 Decisiones Técnicas Cerradas (`/grill-me`)
1. **Fórmula de Fusión *Astral Weaving*:** Motor procedural balanceado (`Base` aporta elemento, potencia escalada `×0.80` de 1 objetivo a AoE / `×1.20` de AoE a 1 objetivo, y prefijo; `Donante` aporta `TargetScope`, estado secundario y sufijo; soporte↔ataque con reglas cruzadas Opción A; `mp_cost = round(max(base, donor) * 1.25)`; VFX compone pose de la Base + efecto de impacto de la Donante).
2. **Elegibilidad, Vínculo 1-a-1 y *Respec*:** Todas las habilidades de clase (inicial + árbol Tiers 1–3, excluyendo `basic_attack`) son elegibles. Se gestiona en una sub-vista `"Astral Weaving"` dentro de *Skill Trees* cuando ambos personajes completaron su árbol base (`~Lv 12–13`), disparando un diálogo breve al sellar el vínculo exclusivo 1-a-1 por partida. Coste `5 SP` por fusión. El *Respec* de SP (`V2-20`) solo reinicia el árbol base **antes** de sellar el vínculo.
3. **Calibración de *Astral Resonance*:** Medidor persistente `0–100` por personaje (`CURRENT_SAVE_VERSION = 2`), umbral `60`, ritmo ágil `2:1` (`+8` por habilidad fusionada / `-4` por versión normal, en constantes centralizadas). Posadas/santuarios NO limpian Resonancia. Persiste tras caer KO. Contra `EnemyTribe.ASTRAL_VOID`: multiplicador `1.5x` infligido y `1.5x` recibido (reemplaza multiplicador `<= 1.0x`, o apila hasta tope `2.0x` si además se golpea debilidad elemental).
4. **Reglas de *Tag-Swap* (`V2-04`):** Relevo instantáneo durante `CombatPhase.COMMAND_INPUT`, máx. **1 cambio por ronda** para todo el grupo; el aliado entrante actúa esa misma ronda; solo personajes **vivos** (slot 0 protegido en exploración / slots 1–3 o restauración del líder tras combate).
5. **Arquitectura de Forja y Runas (`V2-17`):** Mejoras `+1..+3` por ID en `party.equipment_upgrades: dict[str, int]` usando `ItemType.MATERIAL` + oro; Runas como ítems apilables `ItemType.RUNE` en `party.inventory` engarzados en `Equipment.weapon_rune` y `Equipment.armor_rune`. Cero ruptura en `party.inventory: dict[str, int]`.
6. **Auto-Victoria (`V2-09` Opción A) e Inyección `ASTRAL_VOID`:** Enemigos `ASTRAL_VOID` inyectados en zonas no seguras cuando hay `>= 1` miembro activo con `astral_resonance >= 60` escalan siempre a `party.average_active_level` y **NUNCA** disparan Auto-Victoria. Enemigos locales normales `>= 6` niveles por debajo se resuelven automáticamente con toast HUD (100% EXP/oro/loot, sin abrir `CombatView`), con interruptor en Ajustes (`auto_victory_enabled`).
7. **Diseño de *New Game+* (`V2-30`):** Hereda Códice/Bestiario, equipo + `equipment_upgrades` + Runas, oro y árboles base desbloqueados; reinicia vínculos 1-a-1 devolviendo los SP invertidos en fusiones y reinicia `astral_resonance` a `0`; enemigos escalan dinámicamente al nivel del grupo con `+25%` HP/stats (*Astral Mastery*); reclutamientos siguen el avance de la trama conservando sus árboles base.
8. **Estrategia `i18n` en 2 pasos (`V2-34`):** Paso A en `V2-1.1` (motor `t(key)` + `assets/locales/{en,es}.json` desde el día 1 para todo lo nuevo de `v2.0`) y Paso B en `V2-4.1` (migración del texto legado `v1.x`).

---

### 2. Tabla Maestra de Fases `v2.0` (`V2-1` a `V2-5`)

| Fase | Nombre | Estado | Tareas Incluidas | Dependencias | Entregable Clave |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **V2-1** | Fundaciones (`i18n` Paso A + Save v2), Estándar Moderno y *Game Feel* | `✅ Completada (100% Jugable E2E)` | `V2-1.1` a `V2-1.7` + `V2-5.7`..`5.8` | Ninguna | Base `i18n`, Save v2, Ajustes, Dificultad, Retry, 2x/Auto, Heal All, Respec, Mando Deck, Juice + SFX |
| **V2-2** | Identidad Propia (*Astral Weaving* & *Resonance*), Combate y Exploración | `✅ Completada (100% Jugable E2E)` | `V2-2.1` a `V2-2.6` + `V2-5.1`..`5.4` | `V2-1.1` | Tribus, *Astral Weaving*, *Astral Resonance*, Tag-Swap, Química, Intención/Aggro, Peligro/Auto-Victoria, Cofres, Forja/Runas |
| **V2-3** | Profundidad Narrativa y *Endgame* de Cartucho Completo | `✅ Completada (100% Jugable E2E)` | `V2-3.1` a `V2-3.5` + `V2-5.5`..`5.6` *(+ `V2-3.6` opcional)* | `V2-2` | *Travel Banter*, Códice/Bestiario, Retratos/Tarjetas Jefes, Epílogo Dinámico, Caza/*Boss Rush*, *New Game+* *(+ `V2-18` opcional)* |
| **V2-4** | Pulido Comercial de Lanzamiento | `✅ Completada (100% Jugable E2E)` | `V2-4.1` a `V2-4.3` + `V2-5.9` | `V2-3` | Tablas `i18n` EN/ES, Logros/Steamworks, Demo *Vertical Slice* Acto I |
| **V2-5** | Integración Jugable E2E, Cableado UI/Mapas y Cierre Comercial `v2.0` | `✅ Completada` | `V2-5.1` a `V2-5.9` | `V2-1` a `V2-4` | Juego 100% jugable de principio a fin con *Astral Weaving/Resonance*, *Tag-Swap*, *Forge*, *Boss Rush*, Códice, Epílogo, NG+, Juice/Mando e `i18n` EN/ES real |

---

### 3. Fase `V2-1` — Fundaciones (`i18n` Paso A + Save v2), Estándar Moderno y *Game Feel*

#### `V2-1.1` — Motor `i18n` Ligero (Paso A) + `SaveMemento v2` y `UserSettingsManager` (`V2-34a`, `V2-26`) — ✅ Completada
- **Objetivo:** Establecer la infraestructura de localización para todo texto nuevo de `v2.0`, ampliar el esquema de guardado sin romper partidas `v1` y centralizar las preferencias del jugador.
- **Diseño técnico:**
  - `src/core/i18n.py`: `LocalizationManager` con `t(key, **kwargs)` y fallback seguro a `en` o clave legible; carga `assets/locales/en.json` y `assets/locales/es.json`.
  - `src/core/settings.py`: `UserSettingsData` v2 ampliando `AudioSettingsData` (volúmenes `master`, `music`, `sfx`, `voice`; `language` `en`/`es`; `text_speed`; `skip_seen_dialogue`; `difficulty`; `combat_speed`; `auto_victory_enabled`; `screen_shake_enabled`; `high_contrast_elements`; `input_bindings`).
  - `src/core/persistence.py`: subir `CURRENT_SAVE_VERSION = 2` con migración sin pérdida `v1 → v2` añadiendo valores por defecto (`equipment_upgrades`, `opened_chests`, `codex`, `astral_bonds`, `ng_plus_cycle`, `difficulty`, `achievements`).
- **Archivos a crear/modificar:** `src/core/i18n.py`, `src/core/settings.py`, `assets/locales/en.json`, `assets/locales/es.json`, `src/core/persistence.py`.
- **Tests requeridos:** `tests/test_i18n_and_settings.py`, `tests/test_save_migration_v2.py`.
- **Criterios de verificación:** `ruff check` y `pytest` en verde; guardado `v1` migra limpiamente a `v2`.

#### `V2-1.2` — Menú de Ajustes Completo y Niveles de Dificultad (`V2-26`, `V2-24`) — ✅ Completada
- **Objetivo:** Permitir ajustar audio, texto, accesibilidad y dificultad (`STORY`, `CLASSIC`, `TACTICAL`) desde Título y Camp Journal.
- **Diseño técnico:**
  - `src/systems/combat/difficulty.py`: presets `STORY` (`0.75x` daño recibido, `1.25x` EXP), `CLASSIC` (`1.0x`), `TACTICAL` (`1.25x` HP/daño enemigo) aplicados en `RoundCombat` y `enemies.py`.
  - `src/frontends/pygame_ce/views/settings_view.py`: vista navegable por teclado/mando conectada a `UserSettingsManager` y `DynamicMusicEngine`.
- **Archivos a crear/modificar:** `src/systems/combat/difficulty.py`, `src/frontends/pygame_ce/views/settings_view.py`, `src/frontends/pygame_ce/views/title_view.py`, `src/frontends/pygame_ce/views/menu_view.py`, `src/systems/combat/round_combat.py`.
- **Tests requeridos:** `tests/test_difficulty_and_settings_view.py`.
- **Criterios de verificación:** Cambio de dificultad altera métricas de combate en tiempo real; `ruff` y `pytest` en verde.

#### `V2-1.3` — Reintento Instantáneo en Derrota (*Retry* / *Re-equip & Retry*) (`V2-22`) — ✅ Completada
- **Objetivo:** Eliminar el castigo de volver al título tras perder un combate.
- **Diseño técnico:** Snapshot pre-combate ligero en `GameSession` / `CombatCommandService` guardando HP/MP/inventario/posición antes del encuentro. En `CombatPhase.DEFEAT` (`combat_view.py`): 3 opciones (*Reintentar combate*, *Reorganizar equipo y reintentar* abriendo `MenuView` con retorno a combate, *Cargar último guardado*).
- **Archivos a crear/modificar:** `src/systems/combat/combat_service.py`, `src/core/session.py`, `src/frontends/pygame_ce/views/combat_view.py`, `src/frontends/pygame_ce/views/menu_view.py`.
- **Tests requeridos:** `tests/test_combat_retry_flow.py`.
- **Criterios de verificación:** Reintentar restaura el estado exacto pre-combate sin duplicar ítems ni flags.

#### `V2-1.4` — Velocidad de Combate (`1x`/`2x`), Memoria de Cursor y Auto-Combate (`V2-21`) — ✅ Completada
- **Objetivo:** Agilizar combates rutinarios respetando el tiempo del jugador.
- **Diseño técnico:** Toggle `[R]` / `R2` en `CombatView` escalando `dt` de `SkillVFXConfig`, banners y `execution_delay`; memoria de última acción por personaje y botón `Auto-Battle` (táctico básico o repetir última ronda) en `CombatCommandService`.
- **Archivos a crear/modificar:** `src/systems/combat/combat_service.py`, `src/frontends/pygame_ce/views/combat_view.py`.
- **Tests requeridos:** `tests/test_combat_speed_and_auto.py`.
- **Criterios de verificación:** Auto-combate genera acciones válidas para todo el grupo vivo; `ruff` y `pytest` en verde.

#### `V2-1.5` — Curación Rápida de Grupo (*Heal All*) y *Respec* de Árbol Base (`V2-23`, `V2-20`) — ✅ Completada
- **Objetivo:** Reducir microgestión de curas fuera de combate y permitir experimentar *builds* antes de sellar vínculos.
- **Diseño técnico:**
  - `CampMenuController.heal_all_party()`: prioriza magia curativa eficiente de miembros con MP y luego pociones básicas.
  - `CharacterSkillTree.reset_base_tree()`: disponible en posadas; bloqueado si el personaje ya selló vínculo 1-a-1 de *Astral Weaving*; devuelve 100% de SP invertidos y recalcula `base_stats` y `learned_abilities`.
- **Archivos a crear/modificar:** `src/systems/menu/menu_controller.py`, `src/systems/progression/skill_tree.py`, `src/frontends/pygame_ce/views/menu_view.py`.
- **Tests requeridos:** `tests/test_heal_all_and_respec.py`.
- **Criterios de verificación:** *Respec* restaura stats base exactos y bloquea correctamente si existe vínculo activo.

#### `V2-1.6` — Mando Profesional, Glifos Dinámicos y Optimización Steam Deck (`V2-25`) — ✅ Completada
- **Objetivo:** Experiencia fluida en mando y portátil.
- **Diseño técnico:** Evolucionar `GamepadManager` (`src/frontends/pygame_ce/input_handler.py`) con detección del último dispositivo (`KEYBOARD`, `XBOX`, `PLAYSTATION`, `SWITCH`), `get_prompt(action)` para HUD, remapeo persistente en `UserSettingsManager`, *wrap-around* en listas y *key repeat* suave.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/input_handler.py`, `src/frontends/pygame_ce/views/*.py`.
- **Tests requeridos:** `tests/test_gamepad_glyphs_and_remap.py`.
- **Criterios de verificación:** Cambio dinámico de prompts al alternar teclado/mando; `ruff` y `pytest` en verde.

#### `V2-1.7` — *Game Feel* Cinético (*Juice*) y Capa de SFX Táctiles (`V2-31`, `V2-33`) — ✅ Completada
- **Objetivo:** Elevar el impacto audiovisual en combate y UI.
- **Diseño técnico:**
  - `src/frontends/pygame_ce/sfx_engine.py`: `SfxEngine` conectado a `EventBus` y `UserSettingsManager` (UI, impactos por elemento, crítico, debilidad, ruptura, subida de nivel, tonos de diálogo).
  - En `combat_view.py` y `combat_animator.py`: *hitstop* (40–70 ms), *screen shake* (desactivable en accesibilidad), *white hit-flash* (1–2 frames), números flotantes parabólicos con badges (`WEAK!`/`RESIST`/`ASTRAL!`) y zoom/paneo sutil en Fase 2.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/sfx_engine.py`, `src/frontends/pygame_ce/views/combat_view.py`, `src/frontends/pygame_ce/combat_animator.py`.
- **Tests requeridos:** `tests/test_sfx_engine_and_juice.py`.
- **Criterios de verificación:** `SfxEngine` respeta mute/volúmenes y `screen_shake_enabled=False`; `ruff` y `pytest` en verde.

---

### 4. Fase `V2-2` — Identidad Propia (*Astral Weaving* & *Resonance*), Combate y Exploración

#### `V2-2.1` — Tribus de Enemigos (`EnemyTribe`) (`V2-CORE-1`) — ✅ Completada
- **Objetivo:** Clasificar a todos los enemigos por tribu para habilitar *Astral Resonance* y el Bestiario.
- **Diseño técnico:** Añadir `EnemyTribe(Enum)` (`ASTRAL_VOID`, `BLIGHT`, `HUMAN`, `BEAST`, `CONSTRUCT`) en `src/entities/enemy.py` y etiquetar los 65 enemigos en `src/data/enemies.py`, `src/data/story/act*_data.py` y `sidequests_*_data.py`. Mostrar badge discreto en `combat_view.py`.
- **Archivos a crear/modificar:** `src/entities/enemy.py`, `src/data/enemies.py`, `src/data/story/*.py`, `src/frontends/pygame_ce/views/combat_view.py`.
- **Tests requeridos:** `tests/test_enemy_tribes.py` (verifica que los 65 enemigos tengan tribu explícita válida).
- **Criterios de verificación:** `ruff` y `pytest` en verde.

#### `V2-2.2` — Motor *Astral Weaving* (Vínculo 1-a-1 + Fusión Libre Opción A + Toggle Combate) (`V2-CORE-2`) — ✅ Completada
- **Objetivo:** Implementar la firma mecánica propia de fusión exclusiva entre parejas de personajes.
- **Diseño técnico:**
  - Nuevo módulo puro `src/systems/progression/astral_weaving.py`: `AstralBond`, `FusedAbilityRecord` (`base_ability_id`, `donor_ability_id`, `partner_id`, `fused_id`, `use_fused: bool`) y `AstralWeavingService` (árboles completos, vínculo exclusivo 1-a-1, coste `5 SP`, síntesis determinista bajo las 3 reglas de Opción A con escalado `×0.80`/`×1.20` de alcance y `mp_cost = round(max(base, donor) * 1.25)`).
  - Integración en `Character`, `Party`, `RoundCombat`, `skill_vfx.py` (pose Base + impacto Donante), `menu_view.py` (sub-vista `"Astral Weaving"` en *Skill Trees* con diálogo al sellar vínculo) y `combat_view.py` (botón *toggle* normal/fusionada por habilidad).
- **Archivos a crear/modificar:** `src/systems/progression/astral_weaving.py`, `src/entities/character.py`, `src/entities/party.py`, `src/systems/combat/round_combat.py`, `src/frontends/pygame_ce/skill_vfx.py`, `src/frontends/pygame_ce/views/menu_view.py`, `src/frontends/pygame_ce/views/combat_view.py`.
- **Tests requeridos:** `tests/test_astral_weaving.py`.
- **Criterios de verificación:** Reglas 1-a-1, coste 5 SP, 3 fórmulas de Opción A, serialización v2 y toggle en combate verificados.

#### `V2-2.3` — Sistema *Astral Resonance* (Combate ↔ Mundo + Atmósfera `HD2DRenderer`) (`V2-CORE-3`) — ✅ Completada
- **Objetivo:** Conectar el uso de habilidades fusionadas con riesgo-recompensa táctico y alteración del mundo.
- **Diseño técnico:**
  - `Character.astral_resonance: int` (`0..100`), constantes `ASTRAL_RESONANCE_THRESHOLD = 60`, `ASTRAL_RESONANCE_GAIN = 8`, `ASTRAL_RESONANCE_DRAIN = 4`.
  - En `RoundCombat`: `+8` al usar fusionada, `-4` al usar versión normal de una habilidad con fusión; `1.5x` infligido y `1.5x` recibido contra `EnemyTribe.ASTRAL_VOID` (tope `2.0x` con debilidad elemental); persiste tras KO y en posadas.
  - En `enemies.py` (`generate_encounter_for_map`) y `exploration_view.py`: si algún miembro activo tiene `astral_resonance >= 60` y el mapa no está en `SAFE_ZONES`, inyectar enemigos no-élite `ASTRAL_VOID` escalados a `party.average_active_level`.
  - En `hd2d_renderer.py` y `menu_view.py`: barra de *Astral Resonance* en estado de personaje + tinte/partículas astrales sutiles cuando el velo está debilitado.
- **Archivos a crear/modificar:** `src/entities/character.py`, `src/systems/combat/round_combat.py`, `src/data/enemies.py`, `src/frontends/pygame_ce/hd2d_renderer.py`, `src/frontends/pygame_ce/views/menu_view.py`, `src/frontends/pygame_ce/views/exploration_view.py`.
- **Tests requeridos:** `tests/test_astral_resonance.py`.
- **Criterios de verificación:** Multiplicadores, persistencia, inyección en zonas no seguras y exclusión de `SAFE_ZONES` verificados.

#### `V2-2.4` — Relevo Táctico en Combate (*Tag-Swap*), Química Elemental e Intención/Aggro (`V2-04`, `V2-05`, `V2-07`) — ✅ Completada
- **Objetivo:** Amplificar la profundidad táctica alrededor de *Astral Resonance*.
- **Diseño técnico:**
  - *Tag-Swap* (`V2-04`): `RoundCombat.swap_active_member()` durante `COMMAND_INPUT` (máx. 1 cambio/ronda, solo vivos, slots 1..3 o restauración del líder tras combate).
  - *Química Elemental* (`V2-05`): `src/systems/combat/elemental_chemistry.py` (`BURN+EARTH` Detonación, `POISON+BLEED` Plaga Virulenta, `FROST+VULNERABLE` Shatter/Stun, `HOLY` sobre debuff Purga Solar).
  - *Intención y Threat/Aggro* (`V2-07`): `threat_table` en `RoundCombat`, *Taunt/Aggro* para tanques e iconos de intención enemiga en `combat_view.py`.
- **Archivos a crear/modificar:** `src/systems/combat/elemental_chemistry.py`, `src/systems/combat/round_combat.py`, `src/frontends/pygame_ce/views/combat_view.py`.
- **Tests requeridos:** `tests/test_tag_swap_chemistry_and_aggro.py`.
- **Criterios de verificación:** Límite 1 relevo/ronda, reacciones de estado y selección de objetivo por threat verificados.

#### `V2-2.5` — Exploración Clásica Perfeccionada: Peligro, Auto-Victoria y Cofres Persistentes (`V2-09`, `V2-10`) — ✅ Completada
- **Objetivo:** Eliminar la fricción de encuentros triviales y premiar la exploración de los 63 mapas.
- **Diseño técnico:**
  - `EncounterSystem.get_danger_ratio()` (`0.0..1.0`) + widget en `exploration_view.py` (brillo violeta con *Astral Resonance*).
  - *Auto-Victoria* (`V2-09`): si el encuentro contiene `ASTRAL_VOID` inyectado, **nunca** Auto-Victoria; si todos los enemigos locales son `<= party.average_active_level - 6` y `settings.auto_victory_enabled`, resolver EXP/oro/loot/quests en dominio con toast HUD.
  - *Cofres Persistentes* (`V2-10`): `trigger_type: "chest"` en `map_data.py` y `map_editor.py`, `party.opened_chests: set[str]` en `SaveMemento`, props abierto/cerrado en mapas de Actos I–V.
- **Archivos a crear/modificar:** `src/systems/exploration/encounter_system.py`, `src/systems/exploration/map_data.py`, `src/tools/map_editor.py`, `src/entities/party.py`, `src/frontends/pygame_ce/views/exploration_view.py`.
- **Tests requeridos:** `tests/test_danger_auto_victory_and_chests.py`.
- **Criterios de verificación:** `ASTRAL_VOID` bloquea Auto-Victoria; cofres abiertos persisten tras guardar/cargar.

#### `V2-2.6` — Forja de Mejoras (`+1..+3`) y Engarce de Runas (`V2-17`) — ✅ Completada
- **Objetivo:** Dar propósito real a `ItemType.MATERIAL`.
- **Diseño técnico:** `src/systems/shop/forge_system.py` (`FORGE_UPGRADE_RECIPES`, `RUNE_REGISTRY`, `ItemType.RUNE`); `Party.equipment_upgrades: dict[str, int]` y `Equipment.weapon_rune` / `armor_rune` integrados en `Character.effective_stats` y `RoundCombat`; vista `forge_view.py` en los herreros de las 4 ciudades.
- **Archivos a crear/modificar:** `src/systems/shop/forge_system.py`, `src/entities/item_models.py`, `src/entities/character.py`, `src/entities/party.py`, `src/systems/combat/round_combat.py`, `src/frontends/pygame_ce/views/forge_view.py`.
- **Tests requeridos:** `tests/test_forge_and_runes.py`.
- **Criterios de verificación:** Mejoras y runas recalculan stats, aplican procs y serializan sin romper `party.inventory`.

---

### 5. Fase `V2-3` — Profundidad Narrativa y *Endgame* de Cartucho Completo

#### `V2-3.1` — *Travel Banter / Skits* y Escenas de Vínculo de Fusión (`V2-13`) — ✅ Completada
- **Objetivo:** Reforzar la química del elenco y la narrativa entre misiones.
- **Diseño técnico:** `src/data/story/banter_data.py` y `src/systems/dialogue/banter_manager.py` con disparadores opcionales (`[B] Escuchar charla`) en posadas/mapas clave + diálogos dedicados al sellar vínculos 1-a-1.
- **Archivos a crear/modificar:** `src/data/story/banter_data.py`, `src/systems/dialogue/banter_manager.py`, `src/frontends/pygame_ce/views/exploration_view.py`.
- **Tests requeridos:** `tests/test_travel_banter.py`.
- **Criterios de verificación:** Sin repetición de charlas ya vistas; persistencia en `SaveMemento`.

#### `V2-3.2` — Códice del Reino (Bestiario con Tribus + Lore + *"Anteriormente..."*) (`V2-15`) — ✅ Completada
- **Objetivo:** Centralizar el lore, las tribus/debilidades descubiertas y el resumen al retomar partida.
- **Diseño técnico:** `src/systems/codex/codex_service.py` + pestaña **Codex** en `menu_view.py` + overlay breve *"Anteriormente en Aethelgard..."* al cargar slot.
- **Archivos a crear/modificar:** `src/systems/codex/codex_service.py`, `src/entities/party.py`, `src/frontends/pygame_ce/views/menu_view.py`.
- **Tests requeridos:** `tests/test_codex_and_recap.py`.
- **Criterios de verificación:** Bestiario registra vistos/derrotados/tribus/debilidades y persiste en NG+.

#### `V2-3.3` — Retratos Expresivos, Tarjetas de Jefes y Epílogo Dinámico (`V2-32`, `V2-16`) — ✅ Completada
- **Objetivo:** Elevar la presentación dramática y recompensar decisiones y vínculos en el cierre.
- **Diseño técnico:** `portrait_mood` (`neutral`, `angry`, `sad`, `smile`, `surprised`) en `DialogueNode` / `DialogueView` con fallback al retrato base; banda cinematográfica de entrada en `EnemyTier.BOSS` (`combat_view.py`); tarjetas de Epílogo en `aethelgard_coronation_hall` reactivas a `flags` y a las parejas de *Astral Weaving*.
- **Archivos a crear/modificar:** `src/systems/dialogue/dialogue_models.py`, `src/frontends/pygame_ce/views/dialogue_view.py`, `src/frontends/pygame_ce/views/combat_view.py`, `src/data/story/act5_data.py`.
- **Tests requeridos:** `tests/test_boss_cards_and_dynamic_epilogue.py`.
- **Criterios de verificación:** Fallback seguro si falta variante de retrato; Epílogo refleja parejas y decisiones.

#### `V2-3.4` — Contratos de Caza y Arena / *Boss Rush* (`V2-28`) — ✅ Completada
- **Objetivo:** Ofrecer retos *endgame* donde exprimir las habilidades fusionadas.
- **Diseño técnico:** `src/data/story/bounty_and_arena_data.py` + `src/systems/combat/boss_rush.py` (tablón de Contratos en posadas + modo **Eco del Santuario** en Acto V).
- **Archivos a crear/modificar:** `src/data/story/bounty_and_arena_data.py`, `src/systems/combat/boss_rush.py`, `src/frontends/pygame_ce/views/dialogue_view.py`.
- **Tests requeridos:** `tests/test_bounties_and_boss_rush.py`.
- **Criterios de verificación:** Progresión secuencial de *Boss Rush* y recompensas verificadas.

#### `V2-3.5` — *New Game+* (*Astral Mastery*) (`V2-30`) — ✅ Completada
- **Objetivo:** Permitir rejugar la campaña probando otras parejas exclusivas de *Astral Weaving*.
- **Diseño técnico:** `src/core/new_game_plus.py`: desde un guardado completado del Acto V conserva Códice, equipo/`equipment_upgrades`/Runas, oro y árboles base; reinicia vínculos 1-a-1 devolviendo SP de fusiones y pone `astral_resonance = 0`; activa `ng_plus_cycle >= 1` escalando enemigos al nivel del grupo con `+25%` HP/stats.
- **Archivos a crear/modificar:** `src/core/new_game_plus.py`, `src/core/session.py`, `src/data/enemies.py`, `src/frontends/pygame_ce/views/title_view.py`.
- **Tests requeridos:** `tests/test_new_game_plus.py`.
- **Criterios de verificación:** Herencia exacta, devolución de SP, reinicio de vínculos y escalado *Astral Mastery* verificados.

#### `V2-3.6` — *(Opcional — Evaluar al cierre de Ola 3)* Alquimia Herborista y Cocina de Posada (`V2-18`)
- **Objetivo:** Evaluar al finalizar `V2-3.5` si añadir buffs de expedición en posadas con hierbas aporta variedad táctica real sin introducir relleno.

---

### 6. Fase `V2-4` — Pulido Comercial de Lanzamiento

#### `V2-4.1` — Migración Completa `i18n` EN / ES (Paso B) (`V2-34b`) — ✅ Completada
- **Objetivo:** Completar la localización bilingüe de todo el texto legado `v1.x`.
- **Diseño técnico:** Extraer cadenas de `src/data/` (Actos I–V, Sidequests, ítems, habilidades, enemigos, UI) a `assets/locales/en.json` y `assets/locales/es.json`.
- **Tests requeridos:** `tests/test_i18n_parity.py` (0 claves huérfanas o faltantes entre `en` y `es`).

#### `V2-4.2` — Logros Integrados (*Achievements*) y Adaptador Opcional Steamworks (`V2-35`) — ✅ Completada
- **Objetivo:** Reconocer hitos de campaña, *Astral Weaving*, *Astral Resonance*, *Boss Rush*, `echo_of_the_first_star` y NG+.
- **Diseño técnico:** `src/systems/achievements/achievement_manager.py` conectado a `EventBus` con toasts in-game y adaptador opcional Steamworks.
- **Tests requeridos:** `tests/test_achievements.py`.

#### `V2-4.3` — Demo Comercial *"Vertical Slice"* (Acto I) con Transferencia de Guardado (`V2-36`) — ✅ Completada
- **Objetivo:** Empaquetar una demo gratuita del Acto I completo (ya con arte HD-2D final) compatible con la versión completa.
- **Diseño técnico:** Bandera `DEMO_BUILD` en `src/core/config.py` cerrando tras derrotar al Capitán Varrick y visitar `amberfell_pass_north`, con *cliffhanger* de Acto II y compatibilidad 100% de `SaveMemento v2`; job en `.github/workflows/ci.yml` para `TheRiseOfAethelgard_Demo.exe`.
- **Tests requeridos:** `tests/test_demo_build_gate.py`.

---

### 7. Fase `V2-5` — Planificación Técnica de Integración Jugable E2E (Cierre Real `v2.0`)

> **Diagnóstico de partida:** Las fases `V2-1` a `V2-4` completaron los servicios de dominio puro y **395 tests** en verde, pero la auditoría E2E detectó brechas de cableado entre dominio, vistas `pygame-ce` y `map.json` (incluido el bloqueo de *Astral Weaving*, *Tag-Swap*, *Forge*, *Boss Rush*, Códice, Epílogo, NG+ e `i18n` en UI). `V2-5` cierra todas esas brechas para que el 100 % de `v2.0` sea jugable de principio a fin.

#### Orden de Implementación y Dependencias

| Bloque | Tareas | Objetivo |
| :--- | :--- | :--- |
| **Bloque 1 — Desbloqueo Jugable `V2-2`** | `V2-5.1` → `V2-5.2` → `V2-5.3` → `V2-5.4` | Fixes críticos (crash Forge, toasts, spawn), UI completa de *Astral Weaving* + `[TAB]` toggle en combate, *Tag-Swap*, scroll/selector en *ForgeView* y cofres visuales |
| **Bloque 2 — Narrativa y *Endgame* `V2-3`** | `V2-5.5` → `V2-5.6` | Contratos de caza + *Boss Rush* en posadas/Acto V, Códice interactivo, overlay *"Anteriormente..."*, Epílogo Dinámico y opción *New Game+* en Título |
| **Bloque 3 — Pulido Audiovisual, Mando e `i18n`** | `V2-5.7` → `V2-5.8` → `V2-5.9` | *Screen shake*, *boss intro card*, `high_contrast_elements`, `text_speed`/`skip_seen_dialogue`/`portrait_mood`/`voice_volume`, glifos dinámicos + remapeo y cableado `i18n` EN/ES |
| **Track Paralelo — Arte HD-2D y Opcional** | `Mejora 5` / `Parte VI` (+ `V2-3.6` opcional) | Sustitución de mapas greybox (priorizando hubs Actos II–V), 9 sprites de enemigos y 15 props de sidequests; evaluar `V2-18` (Alquimia/Cocina) tras cerrar `V2-5` |

---

#### `V2-5.1` — Fixes Críticos de Estabilidad, Toasts y Navegación — ✅ Completada
- **Objetivo:** Corregir los bugs bloqueantes inmediatos de runtime, feedback silencioso y navegación detectados en la auditoría.
- **Diseño técnico:**
  - `src/frontends/pygame_ce/views/shop_view.py` (`L220`): sustituir el inexistente `self.shop` por `SHOP_REGISTRY.get(self.shop_id)` al comprobar `ShopType.ARMORY` para abrir `GameMode.FORGE`; añadir botón clickable `[F] Forge` y nota en el footer cuando sea armería.
  - `src/frontends/pygame_ce/views/exploration_view.py` (`L437-439`, `L461-463`, `L704-708`): reemplazar `if hasattr(self, "hud_toast_text"):` por llamadas a `self._show_toast(...)` para *Heal All*, apertura de cofres y *Auto-Victoria*; añadir indicador discreto `[B] Banter` en HUD cuando `BanterManager.get_next_banter(self.session)` devuelva una charla disponible.
  - `assets/maps/amberfell_pass_north/map.json`: corregir el punto destino de `exit_back_pass_south` de `(110, 260)` (colisiona en `amberfell_pass_south`) a `(120, 200)` libre de colisión.
  - `src/frontends/pygame_ce/views/menu_view.py` (`L385`): reasignar el acceso rápido de *Astral Weaving* en *Skill Trees* de `K_a` (colisiona con WASD izquierda) a `K_f` + botón clickable en cabecera.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/views/shop_view.py`, `src/frontends/pygame_ce/views/exploration_view.py`, `src/frontends/pygame_ce/views/menu_view.py`, `assets/maps/amberfell_pass_north/map.json`.
- **Tests requeridos:** `tests/test_v2_playable_fixes.py`.
- **Criterios de verificación:** Abrir Forja desde armería sin `AttributeError`, toasts visibles en *Heal All*/cofre/*Auto-Victoria*, transición `amberfell_pass_north → amberfell_pass_south` sin bloqueo y `ruff`/`pytest` en verde.

#### `V2-5.2` — UI Completa de *Astral Weaving* y Toggle `[TAB]` en Combate (`V2-2.2`, `V2-2.3`) — ✅ Completada
- **Objetivo:** Hacer jugable de principio a fin el sistema de vínculos 1-a-1, fusión de habilidades y activación natural de *Astral Resonance*.
- **Diseño técnico:**
  - Crear `src/frontends/pygame_ce/views/astral_weaving_modal.py` y conectarlo en `menu_view.py` reemplazando el stub `astral_weaving_open`:
    - **Modo Vínculo:** listar aliados elegibles sin vínculo y con árbol base completo (`AstralWeavingService.can_seal_bond`), sellar con `AstralWeavingService.seal_bond()` y disparar `build_bond_seal_dialogue()` vía `session.pending_banter_tree` + `GameMode.DIALOGUE`.
    - **Modo Fusión (`5 SP`):** selector Base (`get_eligible_abilities(char)`) × Donante de pareja (`get_eligible_abilities(partner)`), previsualización en vivo mediante `synthesize_fused_ability(base, donor)` (nombre, elemento, potencia, alcance, MP, estados) y confirmación con `AstralWeavingService.forge_fusion()`. Mostrar `astral_resonance/100` y umbral `>= 60`.
  - `src/frontends/pygame_ce/views/combat_view.py`: gestionar `pygame.K_TAB` (y botón/clic derecho) en el submenú de habilidades llamando a `AstralWeavingService.toggle_fused_ability(active_char, ab_id)` y refrescando etiqueta `[FUSED]`/`[NORM]` y tooltip.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/views/astral_weaving_modal.py`, `src/frontends/pygame_ce/views/menu_view.py`, `src/frontends/pygame_ce/views/combat_view.py`.
- **Tests requeridos:** Ampliar `tests/test_astral_weaving.py` y `tests/test_astral_resonance.py` con flujo UI E2E hasta alcanzar `astral_resonance >= 60`.
- **Criterios de verificación:** Sellar vínculo, forjar fusión y alternar `[TAB]` en combate funciona sin errores; `ruff` y `pytest` en verde.

#### `V2-5.3` — UI de *Tag-Swap* en Combate y Pulido de `ForgeView` (`V2-2.4`, `V2-2.6`) — ✅ Completada
- **Objetivo:** Permitir relevos tácticos desde la UI de combate y dar acceso completo a los 10 personajes y selección de runas en la Forja.
- **Diseño técnico:**
  - `src/frontends/pygame_ce/views/combat_view.py`: añadir comando `"Swap"` en `COMMAND_INPUT` (habilitado si hay reserva viva, `swaps_used_this_round < MAX_SWAPS_PER_ROUND` y slot activo `!= 0`) abriendo submenú `SWAP_SELECT`; invocar `combat.swap_active_member(active_idx, reserve_idx)` y sincronizar `party_anim_states`.
  - `src/frontends/pygame_ce/views/forge_view.py`: sustituir el recorte fijo `entries[:9]` por `UIScrollingContainer` + `ensure_row_visible()`; en modo `SOCKET` abrir selector de runas compatibles + `[Unequip Rune]` en lugar de aplicar `avail[0]` automáticamente; mostrar coste de materiales/oro y delta de stats en `UPGRADE`.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/views/combat_view.py`, `src/frontends/pygame_ce/views/forge_view.py`.
- **Tests requeridos:** Ampliar `tests/test_tag_swap_chemistry_and_aggro.py` y `tests/test_forge_and_runes.py`.
- **Criterios de verificación:** Relevo en combate actualiza turno/animaciones y `ForgeView` lista todos los personajes y runas con scroll; `ruff` y `pytest` en verde.

#### `V2-5.4` — Cofres Persistentes Visuales y Despliegue en Actos I–V (`V2-2.5`) — ✅ Completada
- **Objetivo:** Renderizar visualmente los cofres y poblar el mundo de juego con recompensas persistentes.
- **Diseño técnico:**
  - `src/frontends/pygame_ce/hd2d_renderer.py` + `exploration_view.py`: pasar `opened_chests` al renderer y dibujar sprite de cofre cerrado/abierto (`wooden_heirloom_chest.png` / `chest_open.png`) para cada trigger `trigger_type == "chest"`.
  - `assets/maps/*/map.json`: distribuir ~25–35 cofres en zonas no seguras de Actos I–V y sidequests con materiales de forja, runas, consumibles y oro, validando cero colisiones bloqueantes.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/hd2d_renderer.py`, `src/frontends/pygame_ce/views/exploration_view.py`, `assets/maps/*/map.json`.
- **Tests requeridos:** Ampliar `tests/test_danger_auto_victory_and_chests.py`.
- **Criterios de verificación:** Cofres visibles en exploración, cambian a estado abierto al recogerlos y persisten tras guardar/cargar.

#### `V2-5.5` — Contratos de Caza en Posadas y Progresión Completa de *Boss Rush* (`V2-3.4`) — ✅ Completada
- **Objetivo:** Conectar el tablón de contratos en los hubs y la cadena completa del modo Arena / *Boss Rush* en Acto V.
- **Diseño técnico:**
  - `src/data/story/bounty_and_arena_data.py` + `src/systems/dialogue/dialogue_controller.py`: generar diálogos dinámicos de tablón por hub (`oakhaven`, `amberfell`, `priory`, `capital`) soportando `ACCEPT_BOUNTY:<id>` y `CLAIM_BOUNTY:<id>` (`BountyManager.claim_contract`), más diálogo de **Eco del Santuario** con `START_BOSS_RUSH`.
  - Añadir triggers en `inn_interior_oakhaven`, `amberfell_inn_interior`, `broken_light_priory`, `capital_safehouse_tavern` y `void_nexus_core_gate`.
  - `src/systems/combat/victory_hooks.py` + `src/frontends/pygame_ce/views/combat_view.py`: si `session.boss_rush_state["active"]` está activo al ganar, llamar a `BossRushManager.advance_stage(session)` para encadenar las 8 fases preservando `astral_resonance` y otorgar `boss_rush_cleared` / `sanctum_champion`.
- **Archivos a crear/modificar:** `src/data/story/bounty_and_arena_data.py`, `src/systems/dialogue/dialogue_controller.py`, `src/systems/combat/victory_hooks.py`, `src/frontends/pygame_ce/views/combat_view.py`, `assets/maps/*/map.json`.
- **Tests requeridos:** Ampliar `tests/test_bounties_and_boss_rush.py`.
- **Criterios de verificación:** Aceptar/reclamar contratos desde posadas y completar las 8 fases de *Boss Rush* en partida real.

#### `V2-5.6` — Códice Interactivo, Overlay *"Anteriormente..."*, Epílogo Dinámico y New Game+ (`V2-3.2`, `V2-3.3`, `V2-3.5`) — ✅ Completada
- **Objetivo:** Cerrar las interfaces narrativas y de rejugabilidad de `V2-3`.
- **Diseño técnico:**
  - Crear `src/frontends/pygame_ce/views/codex_modal.py` y conectarlo en `menu_view.py` reemplazando el stub `codex_open` (lista con scroll de `CodexService.get_bestiary_entries`, filtro por `EnemyTribe`, vistos/derrotados/debilidades/resistencias/drops/lore + resumen de historia).
  - `src/frontends/pygame_ce/views/exploration_view.py`: consumir `session.pending_load_recap` al entrar tras cargar partida y mostrar un overlay descartable *"Anteriormente en Aethelgard..."*.
  - `src/data/story/act5_data.py` + `src/frontends/pygame_ce/views/dialogue_view.py`: añadir `action_trigger="SHOW_DYNAMIC_EPILOGUE"` en `cec_4` de `coronation_epilogue_ceremony` y encadenar `DialogueView._close_dialogue()` hacia `session.pending_banter_tree` cuando el nodo final lo genere.
  - `src/frontends/pygame_ce/views/title_view.py`: en `on_enter()`, añadir `"New Game+"` a `self.options` cuando `find_completed_save_slot(self.session.save_manager)` no sea `None`.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/views/codex_modal.py`, `src/frontends/pygame_ce/views/menu_view.py`, `src/frontends/pygame_ce/views/exploration_view.py`, `src/data/story/act5_data.py`, `src/frontends/pygame_ce/views/dialogue_view.py`, `src/frontends/pygame_ce/views/title_view.py`.
- **Tests requeridos:** Ampliar `tests/test_codex_and_recap.py`, `tests/test_boss_cards_and_dynamic_epilogue.py`, `tests/test_new_game_plus.py`.
- **Criterios de verificación:** Códice navegable, recap al cargar, epílogo dinámico tras coronación y botón *New Game+* visible con partida completada.

#### `V2-5.7` — Pulido Audiovisual de Combate y Diálogos (`V2-1.2`, `V2-1.7`, `V2-3.3`) — ✅ Completada
- **Objetivo:** Activar en pantalla los efectos y preferencias ya almacenados en estado/ajustes.
- **Diseño técnico:**
  - `src/frontends/pygame_ce/views/combat_view.py`: aplicar desplazamiento de `shake_timer`/`shake_intensity` en `draw()`, renderizar banner cinematográfico `boss_intro_card` mientras `boss_intro_timer > 0.0`, y usar paleta de alto contraste elemental cuando `settings.high_contrast_elements` esté activo.
  - `src/frontends/pygame_ce/views/dialogue_view.py` + `combat_animator.py`: aplicar `settings.text_speed` (`normal`=45, `fast`=95, `instant`=inmediato), `settings.skip_seen_dialogue` (registro de nodos vistos en `codex_data["seen_dialogues"]` + fila en `SettingsView`), y `portrait_mood` (`assets/portraits/<id>_<mood>.png` con fallback seguro al retrato base).
  - `src/core/settings.py` + `src/frontends/pygame_ce/views/act_intro_overlay.py`: añadir `effective_voice_volume()` y aplicarlo al volumen de voz en off.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/views/combat_view.py`, `src/frontends/pygame_ce/views/dialogue_view.py`, `src/frontends/pygame_ce/combat_animator.py`, `src/core/settings.py`, `src/frontends/pygame_ce/views/settings_view.py`, `src/frontends/pygame_ce/views/act_intro_overlay.py`.
- **Tests requeridos:** Ampliar `tests/test_sfx_engine_and_juice.py`, `tests/test_difficulty_and_settings_view.py`, `tests/test_boss_cards_and_dynamic_epilogue.py`.
- **Criterios de verificación:** *Screen shake*, tarjetas de jefe, velocidad de texto, salto de vistos, retratos por emoción y volumen de voz funcionales.

#### `V2-5.8` — Glifos Dinámicos de Mando en Vistas y Remapeo Persistente (`V2-1.6`) — ✅ Completada
- **Objetivo:** Hacer efectivos los glifos dinámicos según dispositivo activo y permitir remapeo persistente.
- **Diseño técnico:**
  - `src/frontends/pygame_ce/app.py`: pasar `gamepad=self.gamepad` al construir todas las vistas (`TitleView`, `CombatView`, `MenuView`, `ShopView`, `ForgeView`, `DialogueView`, `SettingsView`).
  - Sustituir ayudas de teclado estáticas en vistas por `gamepad.get_prompt(action)`.
  - `src/frontends/pygame_ce/input_handler.py` + `settings_view.py`: cargar/guardar `settings.input_bindings` en `GamepadManager` y añadir controles de remapeo + *Reset Defaults* en `SettingsView`.
- **Archivos a crear/modificar:** `src/frontends/pygame_ce/app.py`, `src/frontends/pygame_ce/input_handler.py`, `src/frontends/pygame_ce/views/*.py`.
- **Tests requeridos:** Ampliar `tests/test_gamepad_glyphs_and_remap.py`.
- **Criterios de verificación:** Prompts cambian dinámicamente entre teclado/Xbox/PlayStation/Switch y el remapeo persiste al reiniciar.

#### `V2-5.9` — Cableado Real de Localización `i18n` EN/ES en Vistas y Narrativa (`V2-4.1`) — ✅ Completada
- **Objetivo:** Que cambiar el idioma a Español en `SettingsView` traduzca realmente toda la UI y diálogos.
- **Diseño técnico:**
  - Conectar `t()` y `t_item_name` / `t_ability_name` / `t_enemy_name` / `t_quest_title` / `t_achievement_*` en `title_view.py`, `menu_view.py`, `exploration_view.py`, `combat_view.py`, `shop_view.py`, `forge_view.py`, `party_view.py` y `dialogue_view.py`.
  - Completar claves faltantes en `assets/locales/en.json` y `assets/locales/es.json` y migrar diálogos narrativos en dos tramos (Tramo A: Acto I para Demo bilingüe; Tramo B: Actos II–V + Sidequests).
  - Refrescar etiquetas de vista activa al volver desde `SettingsView` tras cambiar `language`.
- **Archivos a crear/modificar:** `assets/locales/en.json`, `assets/locales/es.json`, `src/frontends/pygame_ce/views/*.py`, `src/data/story/*.py`.
- **Tests requeridos:** Ampliar `tests/test_i18n_parity.py` con aserciones de renderizado UI en `es`.
- **Criterios de verificación:** Paridad 100 % entre `en.json` y `es.json` y UI/diálogos visibles en español al seleccionar `es`.

---

### 8. Criterios Globales de Verificación (`v2.0`)
Por cada tarea implementada en `V2-1` a `V2-4`:
1. Añadir/actualizar tests unitarios y de integración en verde, manteniendo `tests/test_architecture_boundary.py` sin violaciones dominio↔frontend.
2. Ejecutar `.venv\Scripts\python.exe -m ruff check src tests` (0 errores).
3. Ejecutar `.venv\Scripts\python.exe -m pytest -q` (0 fallos).
4. Actualizar el estado en `docs/ROADMAP.md` y sincronizar `docs/DEVELOPER_GUIDE.md` + `.agents/skills/aethelgard-dev-guide/SKILL.md` cuando se añadan registros o contratos nuevos.
