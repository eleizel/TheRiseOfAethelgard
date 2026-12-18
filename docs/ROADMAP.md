# The Rise of Aethelgard — Roadmap Maestro Unificado

> **Última actualización:** 2026-12-18 (sobre `main` `20971fe` + working tree de tácticas de combate)  
> **Alcance:** Documento único que consolida el estado de la codebase, las mejoras prioritarias de gameplay/UX, el plan técnico de refactorización, la campaña principal (`MQ1–MQ22`), el contenido opcional (`SQ1–SQ11` + Acto I) y el checklist de producción de arte final.

## Índice
- [Parte I — Estado Actual de la Codebase](#parte-i--estado-actual-de-la-codebase)
- [Parte II — Mejoras de Gameplay, UX y Producción (Top 5)](#parte-ii--mejoras-de-gameplay-ux-y-producción-top-5)
- [Parte III — Roadmap Técnico de Refactorización (Fases 0–5)](#parte-iii--roadmap-técnico-de-refactorización-fases-05)
- [Parte IV — Campaña Principal: Lore, Elenco y Actos I–V (`MQ1–MQ22`)](#parte-iv--campaña-principal-lore-elenco-y-actos-iv-mq1mq22)
- [Parte V — Contenido Opcional: Sidequests (`SQ1–SQ11` + Acto I) y Epílogo](#parte-v--contenido-opcional-sidequests-sq1sq11--acto-i-y-epílogo)
- [Parte VI — Checklist Consolidado de Producción de Arte Final](#parte-vi--checklist-consolidado-de-producción-de-arte-final)

---

## Parte I — Estado Actual de la Codebase
## Estado actual de la codebase
- **Volumen:** `86` módulos Python en `src/` (`~33,074 LOC`), `63` mapas en `assets/maps/`, `53` archivos de test (`276` tests).
- **Catálogos:** `160` ítems (`ITEM_REGISTRY`), `65` enemigos (`ENEMY_TEMPLATES`), `69` habilidades (`ABILITY_REGISTRY`), `36` misiones (`22` principales Actos I–V + `14` secundarias incluyendo `bramble_hound_cull` y `SQ1–SQ11`).
- **Sistemas integrados recientemente:**
  - Tiendas y armerías en 4 ciudades (`ShopSystem`, `ShopView`, 6 tramos Lv 1–30, `ItemType.MATERIAL`, *Sell All Junk*).
  - Tabernero de la Capital (`capital_safehouse_tavern`), auto-scroll con teclado en todas las listas y rediseño 2D del árbol de habilidades.
  - Diálogos de lore en Oakhaven (`oakhaven_lore_data.py`), VFX/poses completas para los 10 personajes jugables (`skill_vfx.py` + `build_vfx_debugger.py`).
  - Arte HD-2D final en **12/63 mapas** (Acto I completo + `amberfell_town` + `amberfell_inn_interior`); **51/63 mapas** permanecen en greybox/placeholder.


---

## Parte II — Mejoras de Gameplay, UX y Producción (Top 5)

#### 1. Profundidad táctica en combate (Debilidades, orden de turno, IA de jefes y tooltips) — ✅ Implementada (en working tree, pendiente de commit)
- **Qué resuelve:** Visibilidad de afinidades elementales, iniciativa del turno, patrones tácticos en jefes y tooltips de habilidades/consumibles.
- **Implementación actual:**
  - `src/entities/party.py`: persistencia de `discovered_weaknesses` y `discovered_resistances`.
  - `src/systems/combat/round_combat.py` y `action.py`: `get_turn_order_preview()`, Fase 2 en jefes (`<50% HP`), `telegraphed_actions` con interrupción por `STUN`.
  - `src/frontends/pygame_ce/views/combat_view.py`: barra de orden de turno, badges de debilidad/resistencia, avisos de ataque telegrafiado y tooltips inferiores.
  - `tests/test_combat_tactics.py`.

#### 2. Viaje Rápido (Fast Travel) entre hubs + Minimapa en exploración — ⏳ Pendiente
- **Qué resuelve:** Navegación ágil entre los **63 mapas** del juego sin tener que recorrer rutas completas en Actos III–V.
- **Alcance propuesto:**
  - Mapa del Mundo / Fast Travel entre hubs descubiertos (`oakhaven_village_main`, `amberfell_town`, `lyceum_courtyard`, `broken_light_priory`, `lindenbrook_village`, `capital_lower_district`).
  - Minimapa discreto en `src/frontends/pygame_ce/views/exploration_view.py` con salidas, posadas, tiendas y objetivos de misión (coordinable con Fase 3 al extraer navegación de `session.py`).

#### 3. Efectos especiales en equipo + Progresión y gestión de la Reserva — ⏳ Pendiente
- **Qué resuelve:** Equipo actualmente limitado a estadísticas planas y personajes en reserva que se quedan atrás en nivel/gestión.
- **Alcance propuesto:**
  - Añadir `on_hit_status`, `status_immunities`, `passive_statuses` y `on_hit_received_status` en `src/entities/item_models.py`, `src/data/items_catalog/` y `src/systems/combat/round_combat.py`.
  - Otorgar **EXP compartida parcial (50–75%)** a `party.reserve_members` y permitir equipar/invertir SP en la reserva desde `menu_view.py` / `menu_controller.py`.

#### 4. Pulido de UI y unificación de `effective_stats` — ⏳ Pendiente
- **Qué resuelve:** Inconsistencias visuales donde los bonos de `+HP`/`+MP` del equipo no se reflejan en barras de menú.
- **Alcance propuesto:**
  - Unificar las lecturas restantes de `base_stats.max_hp` en `src/frontends/pygame_ce/views/menu_view.py` (2 ocurrencias) y `src/frontends/pygame_ce/views/party_view.py` (2 ocurrencias) para usar `effective_stats`.
  - Añadir comparativa de deltas de stats en el *Equipment Picker* del Camp Journal (igual que en `ShopView`) e indicador visual de SP sin gastar en la pestaña *Skill Trees*.

#### 5. Sustitución progresiva de mapas placeholder (Actos II–V) y pulido visual — 🔄 En progreso
- **Estado actual:** Los **10 personajes jugables** ya tienen sprites, portraits, poses de ataque/hechizo y VFX propios (`assets/sprites/characters/*/attack/`, `skill_vfx.py`). **12/63 mapas** cuentan con arte HD-2D final (Acto I completo + `amberfell_town` + `amberfell_inn_interior`).
- **Siguiente foco:** Priorizar los **51/63 mapas placeholder** empezando por los hubs principales (`broken_light_priory`, `lindenbrook_village`, `capital_lower_district`, `capital_safehouse_tavern`, `lyceum_courtyard`) y plantillas artísticas para interiores de armería/tienda.

---

### Prioridad recomendada
#### P1 — Máxima prioridad
1. Consolidar/commitear **Mejora 1** (tácticas de combate en working tree).
2. **Mejora 4** (*quick win* de `effective_stats` y pulido de UI) + **Fase 3** (dividir `session.py`).

#### P2 — Alta prioridad
3. **Mejora 2** (Fast Travel + Minimapa).
4. **Mejora 3** (Pasivas de equipo + EXP/gestión de Reserva).

#### P3 — Evolutiva y continua
5. **Mejora 5** (Arte HD-2D de hubs Actos II–V).
6. **Fases 4 y 5** (Normalización de contratos y consolidación continua de tests).

---

### Siguiente paso sugerido
- Revisar y commitear los cambios de **Mejora 1** (`party.py`, `round_combat.py`, `action.py`, `combat_view.py`, `test_combat_tactics.py`).
- Ejecutar **Mejora 4** (`effective_stats` en `menu_view.py`/`party_view.py`) y abordar **Fase 3** (`session.py`) como base para **Mejora 2** (Fast Travel + Minimapa).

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
2. **Estado global concentrado (⏳ Pendiente — Fase 3):** `session.py` sigue mezclando progresión, guardado, mapa, quests y transición de estados.
3. **Modelo de datos frágil (✅ Resuelto en Fase 2):** `items.py` fue modularizado en `src/entities/{item_models,ability_models,class_models}.py` y `src/data/items_catalog/{armory,consumables,equipment,materials}.py`.
4. **Riesgo de ciclos de importación (✅ Resuelto en Fase 2):** eliminado el ciclo en tiempo de ejecución de `items.py` ↔ `sidequests_*_data.py`.
5. **Falta de fronteras claras (🔄 Parcial):** `test_architecture_boundary.py` blinda dominio vs frontend; falta normalizar contratos internos entre servicios (Fase 4).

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

### Fase 3 — Reorganizar el estado global y la sesión
#### Objetivo
Reducir el tamaño de `session.py` y convertir el estado en componentes claros.

#### Problema
`session.py` concentra demasiadas responsabilidades:
- progresión
- guardado/carga
- mapa
- quests
- transiciones de modo
- estado global del jugador

#### Estrategia
Dividir por contextos funcionales.

#### Refactors propuestos
- Crear un servicio de progresión.
- Crear un servicio de guardado/carga.
- Separar gestión de mapa y navegación.
- Separar estado de quests.
- Introducir contenedores de estado explícitos.

#### Entregables
- `session.py` reducido a orquestación.
- Servicios especializados por dominio.
- Estado más fácil de testear y serializar.

#### Criterio de salida
- Cada responsabilidad principal tiene una ubicación clara y propia.
- Las funciones de sesión dejan de ser el vertedero oficial del reino.

---

### Fase 4 — Normalización de contratos y tipos
#### Objetivo
Hacer explícitos los acuerdos entre módulos.

#### Tareas
- Definir interfaces o tipos compartidos para entidades principales.
- Unificar estructuras de datos usadas entre combate, inventario, quests y UI.
- Reducir el uso de diccionarios implícitos cuando el dominio ya está claro.
- Documentar contratos de entrada/salida de cada servicio.

#### Entregables
- Tipos más consistentes.
- Menos errores por forma de datos inesperada.
- Mayor facilidad para refactorizar sin romper cosas accidentalmente, lo cual sería un hobby lamentable.

#### Criterio de salida
- Los módulos se comunican mediante contratos claros, no por telepatía.

---

### Fase 5 — Consolidación de tests y validación continua
#### Objetivo
Evitar que el refactor degrade la experiencia de juego.

#### Tareas
- Añadir tests unitarios para servicios desacoplados.
- Añadir tests de integración para flujos principales.
- Ejecutar validación tras cada fase.
- Medir regresiones en arranque, combate, guardado y navegación.

#### Entregables
- Suite de tests más útil.
- Validación automatizada por fases.
- Mayor confianza para seguir refactorizando.

#### Criterio de salida
- Cada cambio estructural importante llega acompañado de pruebas.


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
