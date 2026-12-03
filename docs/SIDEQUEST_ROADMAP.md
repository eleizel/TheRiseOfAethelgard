# The Rise of Aethelgard — Sidequest Roadmap & Phased Implementation Plan

> **Alcance del documento:** Especificación maestra del contenido opcional (**11 nuevas sidequests: `SQ1–SQ11`**) y su planificación de implementación en código/greybox en **3 fases (`S0`, `S1`, `S2`)**.
>
> **Relación con la historia principal:** Este documento expande la Sección 10 de [QUEST_ROADMAP.md](QUEST_ROADMAP.md) y mantiene total coherencia narrativa, geográfica y de reglas técnicas con los Actos I–V.

---

## 1. Visión General y Reglas de Diseño

### Objetivos de esta expansión opcional
1. **Completar el elenco Wave 2 (4 compañeros opcionales):** Dar misiones de reclutamiento completas a **Caelen** (*Frontier Scout*), **Goran** (*Ironclad Berserker*), **Thaddeus** (*Blight Artificer*) y **Zephyr** (*Steppe Minstrel*), rellenando antes los datos mecánicos que faltan en `abilities.py`, `items.py` y `skill_trees.py`.
2. **Dar vida al mundo entre actos ("Mundo Vivo"):** Añadir **3 cacerías de élites** (`SQ5–SQ7`) y **3 misiones de lore y vínculos** (`SQ8–SQ10`) repartidas por hubs y zonas existentes de los Actos II–IV, sin inflar innecesariamente el número de mapas que ilustrar en el futuro.
3. **Culminar con un Superboss opcional en el Acto V (`SQ11`):** *Echo of the First Star* dentro del **Observatorio Sunwarden Hundido** (2 mapas nuevos, nivel recomendado 28–30, equipo *best-in-slot*).
4. **Exprimir al 100% los sprites válidos restantes de `assets/sprites/enemies/bck/`:** Incorporar los **6 sprites intactos sin usar** (`flayed_duelist`, `slag_homunculus`, `furnace_warden`, `ironforge_tyrant`, `molten_sovereign`, `blood_god_avatar`), manteniendo excluido `bck/high_lord_carmilla.png` por recorte lateral en origen.
5. **Recompensa narrativa en el Epílogo:** Los compañeros opcionales reclutados (`caelen`, `goran`, `thaddeus`, `zephyr`) aparecen con diálogos propios en [aethelgard_coronation_hall](../assets/maps/aethelgard_coronation_hall/map.json), y `SQ1` abre un **atajo subterráneo real de 1 salto** entre `oakhaven_village_main` y `amberfell_town`.

### Reglas Técnicas Obligatorias (idénticas a `QUEST_ROADMAP.md`)
- **Idioma in-game:** Todos los títulos de quest, nombres de objetos/enemigos/habilidades y líneas de diálogo en código **deben estar en inglés** para mantener coherencia con el juego existente. Este roadmap se redacta en español.
- **Separación de capas:** Los módulos en `src/data/` y `src/systems/` son de dominio puro y **nunca importan `pygame` ni `src.frontends`** (`tests/test_architecture_boundary.py`).
- **Conexiones bidireccionales obligatorias en `map.json`:** Todo mapa nuevo debe conectarse bidireccionalmente con `trigger_type: "transition"`, spawns libres de colisiones y continuidad cardinal coherente (Oeste ↔ Este, Norte ↔ Sur).
- **Generación greybox no destructiva:** Todo nuevo placeholder pasa por `src/tools/generate_greybox_assets.py` sin sobreescribir PNGs existentes salvo `--force`.
- **Dimensiones estrictas (`aethelgard-asset-guide`):** Jugables/NPC adultos `64×80` (mirando `←`), retratos `128×128`, enemigos `MINION` `80×80` (`→`), `ELITE` `112×112` (`→`), `BOSS` `128×144` (`→`), fondos de combate `1280×720`.

---

## 2. Resumen Maestro de Sidequests (`SQ1–SQ11`)

> Nota: Las 2 sidequests originales de Acto I (`briarwood_monolith` y `find_lyra`) permanecen activas tal como están definidas en `src/data/quests.py`.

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

## 3. Fundación Mecánica Wave 2 (Prerrequisito — Fase S0)

El motor ya soporta reclutamiento escalado al nivel de Rowan (`GameSession.unlock_character(char_id)` en `src/core/session.py`), banquillo ilimitado (`Party.active_members` / `reserve_members` + `PartyView`) y el trigger de diálogo `UNLOCK_CHAR:<char_id>`. Sin embargo, `src/data/characters.py` y `src/data/classes.py` ya referencian IDs para **Goran**, **Zephyr** y **Thaddeus** que todavía no existen en los registros:

### Inventario exacto a completar en Fase S0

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

## 4. Bloque A — Cadenas de Reclutamiento Wave 2 (`SQ1–SQ4`, 5 Mapas Nuevos)

### SQ1 — *Shadows Under the Pass* (Reclutamiento de Caelen)
- **Quest ID:** `sq1_smuggler_tunnels`
- **Ventana de disponibilidad:** Acto II, nada más llegar a `amberfell_town` (sin requisito previo de acto avanzado).
- **Sinopsis:** Un enlace herido advierte junto a las murallas de Amberfell que la cuadrilla de **Caelen** (que guiaba a familias desde el bloqueo de Oakhaven por antiguas galerías bajo el paso) ha quedado atrapada por un sicario implacable del Consejo y bestias subterráneas. Limpiar el túnel rescata a Caelen y abre un atajo permanente entre Oakhaven y Amberfell.
- **NPC gancho:** `Injured Smuggler` (`npc_variant_06_viajero_capa.png`) en `amberfell_town` (`x=860, y=355`) → activa `START_QUEST:sq1_smuggler_tunnels` y `SET_FLAG:sq1_started`.

#### Mapa S1.1: `smuggler_tunnels_pass` (*Smuggler's Pass*)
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

### SQ2 — *Fire in the Deep Vein* (Reclutamiento de Goran)
- **Quest ID:** `sq2_deepforge_vein`
- **Ventana de disponibilidad:** Acto II (desde `amberfell_inn_interior`).
- **Sinopsis:** El minero veterano **Goran** advierte en la posada de Amberfell que cuadrillas forzadas por el Consejo perforaron una falla prohibida bajo las **Minas de Hierro Profundo** en busca de cristales Ley para los Geomantes, despertando magma etérico y autómatas fundidos.
- **NPC gancho:** **Goran** en `amberfell_inn_interior` (`x=160, y=145`) → activa `START_QUEST:sq2_deepforge_vein` y `SET_FLAG:sq2_started`.

#### Mapa S1.2: `deepforge_mines_entry` (*Deepforge Mines*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Galería minera con vagonetas volcadas, raíles de hierro, vetas de mineral incandescente en la roca oscura y mineros refugiados junto a la entrada este.
- **Atmósfera:** `ambient_light: [180, 120, 100]`, `ambient_particles: "dust"`, luces cálidas `(255, 130, 50)`.
- **Combat Background:** `assets/backgrounds/combat/deepforge_mines_entry/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `minecart_ore_prop.png` (`64×48`), `glowing_ore_vein.png` (`48×48`).

#### Mapa S1.3: `deepforge_molten_heart` (*Deepforge Molten Heart*)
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

### SQ3 — *The Runaway Experiment* (Reclutamiento de Thaddeus)
- **Quest ID:** `sq3_runaway_experiment`
- **Ventana de disponibilidad:** Acto II/III (en `lyceum_courtyard`, tras `mq5_complete`).
- **Sinopsis:** El inventor excéntrico **Thaddeus** ha improvisado un taller en una ruina Ley anexa al oeste del Lyceum para destilar contra-sueros de *Root Blight*, pero una bobina de cristal sobrecargada ha enloquecido a su autómata blindado principal.
- **NPC gancho:** **Thaddeus** en `lyceum_courtyard` (`x=140, y=290`, visible/habilitado desde `mq5_complete`) → activa `START_QUEST:sq3_runaway_experiment` y `SET_FLAG:sq3_started`.

#### Mapa S1.4: `thaddeus_workshop_ruins` (*Thaddeus' Ley Workshop*)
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

### SQ4 — *The Ballad of the Phantom Regent* (Reclutamiento de Zephyr)
- **Quest ID:** `sq4_phantom_regent_ballad`
- **Ventana de disponibilidad:** Acto III/IV (desde `lindenbrook_village`, disponible tras `mq10_complete`).
- **Sinopsis:** El bardo errante **Zephyr** compuso una balada satírica que enumera en clave a los nobles sobornados por Lord Vaelor. En represalia, acólitos carmesíes ligados a la corte sitiaron la posada del Camino Real al oeste de Lindenbrook y sustrajeron su laúd, donde oculta el pergamino de nombres.
- **NPC gancho:** `Travelling Stagehand` (`ciudadano_08_hombre_viajero.png`) en `lindenbrook_village` (`x=140, y=310`) → activa `START_QUEST:sq4_phantom_regent_ballad` y `SET_FLAG:sq4_started`.

#### Mapa S1.5: `highroad_waystation_inn` (*Highroad Waystation*)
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

## 5. Bloque B — Cacerías de Élites en Mapas Existentes (`SQ5–SQ7`, 0 Mapas Nuevos)

Las cacerías aprovechan mapas existentes con **encuentros únicos activados por flag** (`ELITE`, `112×112`), de modo que volver a zonas visitadas ofrece desafíos tácticos nuevos y equipo único.

### SQ5 — *Bounty: The Blightmane Alpha* (Acto II)
- **Quest ID:** `sq5_hunt_briarwood_stalker`
- **Contrato:** `amberfell_notice_board_dlg` en `amberfell_town` añade una opción de contrato opcional (`SET_FLAG:sq5_started`, `START_QUEST:sq5_hunt_briarwood_stalker`).
- **Ubicación del objetivo:** `amberfell_pass_south` (escena/marcador de rastro bestial al abrigo del risco norte, visible cuando `sq5_started && !sq5_hunt_defeated`).
- **Élite:** `blightmane_alpha` (`ELITE`, **`112×112`**, Nv. 8 — alfa mutado con `BLEED` y velocidad alta, débil a `FIRE` / `HOLY`).
- **Recompensa:** Regresar al tablón o al Capitán Alaric en `amberfell_town` tras derrotarlo entrega **`frontier_warden_signet`** (Accessory: +4 ATK, +4 SPD, +5% Crit), +400 EXP, +300g.

### SQ6 — *Bounty: The Weeping Spire* (Acto III)
- **Quest ID:** `sq6_hunt_priory_gargoyle`
- **Contrato:** Novicia/Custodia de suministros en `broken_light_priory` tras `mq10_complete` (cuando las catacumbas ya están desbloqueadas) informa de una gárgola animada por el vacío que bloquea los osarios antiguos.
- **Ubicación del objetivo:** `priory_catacombs_upper` (ala lateral de los incensarios).
- **Élite:** `obsidian_reliquary_warden` (`ELITE`, **`112×112`**, Nv. 15 — defensa elevada + `STUN`, débil a `EARTH` / `HOLY`).
- **Recompensa:** Entrega en `broken_light_priory`: **`sunwarden_aegis_charm`** (Accessory: +8 DEF, +8 MDEF, +30 Max HP), +950 EXP, +550g.

### SQ7 — *Bounty: Terror of the Cistern* (Acto IV)
- **Quest ID:** `sq7_hunt_aqueduct_leviathan`
- **Contrato:** Enlace de la resistencia en `capital_safehouse_tavern` tras `mq15_complete` (después de drenar/cruzar las cisternas reales).
- **Ubicación del objetivo:** `capital_aqueducts_cistern` (borde del estanque profundo).
- **Élite:** `abyssal_cistern_maw` (`ELITE`, **`112×112`**, Nv. 21 — terror abisal con `POISON` / `WEAKEN`, débil a `FIRE` / `HOLY`).
- **Recompensa:** Entrega en `capital_safehouse_tavern`: **`cistern_starlight_blade`** (Weapon: +22 ATK, +8 MATK, +5% Crit), +1500 EXP, +900g.

---

## 6. Bloque C — Lore y Vínculos en Hubs Existentes (`SQ8–SQ10`, 0 Mapas Nuevos)

### SQ8 — *Letters Across the Blockade* (Acto II)
- **Quest ID:** `sq8_oakhaven_letters`
- **Inicio:** Ciudadano preocupado / Mensajero en `amberfell_town` tras `mq4_complete` entrega un fajo sellado de cartas familiares para **Elder Tomas** en Oakhaven (si ya completaste `SQ1`, el jugador puede cruzar en 1 minuto por el atajo subterráneo de Caelen).
- **Flujo:** `amberfell_town` → entregar cartas a Elder Tomas en `oakhaven_village_main` (`townhall_interior_oakhaven` o plaza) → recibir respuesta y pruebas del aislamiento del Consejo → volver a `amberfell_town`.
- **Recompensa:** **`oakhaven_keepsake_locket`** (Accessory: +25 Max HP, +4 MDEF) + 3× `healing_poultice`, +350 EXP, +250g.

### SQ9 — *Pages of the First Vigil* (Acto III)
- **Quest ID:** `sq9_torn_psalter`
- **Inicio:** **Sister Valora** y una clériga en `broken_light_priory` (tras `mq10_complete`) descubren que al *Tomo de la Vigilia Solar* le faltan tres folios arrancados siglos atrás y guardados en el archivo abierto del Lyceum.
- **Flujo:** Hablar con la archivera/erudito en `lyceum_courtyard` → cotejar el estandarte/atril con **Melissa** y Valora (diálogo sobre la reconciliación entre fe solar y Ley) → devolver los folios en `broken_light_priory`.
- **Recompensa:** **`sunweave_diadem`** (Accessory: +8 MATK, +15 Max MP, +6 MDEF — ideal para Valora, Lyra, Melissa o Rachel), +800 EXP, +400g.

### SQ10 — *Lanterns Before the Dawn* (Acto IV)
- **Quest ID:** `sq10_lanterns_of_the_lower_ward`
- **Inicio:** En `capital_safehouse_tavern` tras `mq16_complete`, un superviviente del distrito bajo pide restaurar los **3 faroles solares de ronda** (`PUZZLE_NODE:sq10_lantern_1/2/3`) en `capital_lower_district` antes del asalto al palacio para guiar a los civiles hacia los refugios.
- **Flujo:** Encender los 3 faroles en `capital_lower_district` → escena breve de respiro donde **Jack y Lyra** prometen cuidarse pase lo que pase en palacio y **Rowan y Rachel** recuerdan su primera misión en la frontera → regresar a `capital_safehouse_tavern`.
- **Recompensa:** **`dawnfire_lantern_charm`** (Accessory: +15 Max HP, +15 Max MP, +6 DEF, +6 MDEF), +1200 EXP, +600g.

---

## 7. Bloque D — Superboss Opcional del Acto V (`SQ11`, 2 Mapas Nuevos)

### SQ11 — *Echo of the First Star* (Nv. 28–30)
- **Quest ID:** `sq11_echo_of_the_first_star`
- **Ventana de disponibilidad:** Acto V, justo en la antecámara final (`void_nexus_core_gate`), tras derrotar a `null_singularity` (`mq21_complete`) y antes de cruzar hacia el Trono Terraformado.
- **Sinopsis:** Junto al cristal solar de descanso de `void_nexus_core_gate`, un **Astrolabio Estelar Quebrado** reacciona ante el linaje de Rowan y revela una cámara sellada por los Primeros Sunwardens: el **Observatorio Hundido**, donde encerraron el primer fragmento consciente del *Astral Void* que intentó caer sobre Aethelgard mil años atrás. Derrotarlo despoja a la corrupción astral de su ancla más antigua y otorga reliquias legendarias para el combate final contra Vaelor.
- **NPC / Prop gancho:** `broken_starlight_astrolabe.png` (`48×64`) en el flanco este de `void_nexus_core_gate` (`x=790, y=460`) → activa `START_QUEST:sq11_echo_of_the_first_star` y `SET_FLAG:sq11_observatory_unlocked`.

#### Mapa S2.1: `sunken_observatory_entry` (*Sunken Observatory Gallery*)
- **Dimensiones:** `1280×720` (2×2 pantallas).
- **Dirección de Arte:** Planetario antiguo tallado en mármol estelar flotando sobre el vacío; pasarelas doradas partidas por esferas celestes detenidas en el tiempo.
- **Atmósfera:** `ambient_light: [95, 85, 165]`, `ambient_particles: "spores"`, luces azul/dorado estelar `(140, 210, 255)`.
- **Combat Background:** `assets/backgrounds/combat/sunken_observatory_entry/combat_background_01.png` (`1280×720`).
- **Props (`assets/sprites/props/`):** `celestial_orrery_pedestal.png` (`48×80` × 3 nodos de puzle: `PUZZLE_NODE:sq11_orrery_1/2/3` → `SET_FLAG:sq11_orrery_aligned`).
- **Encuentros:** `stareater_wisp`, `comet_stalker`, `celestial_hermit` (versión Acto V de alto nivel).

#### Mapa S2.2: `sunken_observatory_sanctum` (*First Star Sanctum*)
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

## 8. Bloque E — Integración en el Epílogo (`aethelgard_coronation_hall`)

Cuando el jugador derrota a Vaelor en `MQ22` y camina por el Salón de la Coronación:
- **Cameos condicionales Wave 2:** Añadimos 4 NPCs/zonas de diálogo condicionales (o un punto de diálogo por compañero cuyas líneas responden solo si está reclutado en `session.has_character(...)` / `sqX_complete`, ocultándose o mostrando un guardia genérico si no fue reclutado):
  - **Caelen** (`sq1_complete`): celebra mantener limpia la vieja ruta fronteriza y bromea con las patrullas reales.
  - **Goran** (`sq2_complete`): promete forjar nuevas armas de paz en Hierro Profundo para la guardia de Rowan.
  - **Thaddeus** (`sq3_complete`): muestra un faro Ley estabilizado sin esporas que iluminará las provincias.
  - **Zephyr** (`sq4_complete`): recita los primeros versos de *"The Ballad of the Sunwarden King and the Orchid Queen"*.
- **Reconocimiento de `sq11_complete`:** Melissa y Elder Tomas añaden un comentario opcional admirando cómo el grupo silenció hasta el *Echo of the First Star*.

---

## 9. Planificación de Implementación por Fases (`S0`, `S1`, `S2`)

### Estado Actual de Fases

| Fase | Nombre | Estado | Mapas Nuevos | Objetivo Clave |
| :--- | :--- | :---: | :---: | :--- |
| **Fase S0** | Fundación Mecánica Wave 2 y Placeholders | `Completada` | 0 | Completar habilidades, equipo, skill trees y placeholders de Goran, Zephyr y Thaddeus |
| **Fase S1** | Reclutamientos Wave 2 (`SQ1–SQ4`) | `Completada` | 5 | Implementar 4 cadenas de reclutamiento, 6 sprites `bck/`, atajo SQ1 y tests E2E |
| **Fase S2** | Mundo Vivo (`SQ5–SQ10`), Superboss (`SQ11`), Epílogo y Guías | `Completada` | 2 | Implementar cacerías, misiones de lore, Observatorio Hundido, cameos de Epílogo y sync de guías |

---

### Fase S0 — Fundación Mecánica Wave 2 y Placeholders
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

### Fase S1 — Reclutamientos Wave 2 (`SQ1–SQ4`, 5 Mapas Greybox y 6 Sprites `bck/`)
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

### Fase S2 — Mundo Vivo (`SQ5–SQ10`), Superboss (`SQ11`), Epílogo y Sincronización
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

## 10. Checklist Consolidado de Producción de Arte Final

Cuando se sustituyan los placeholders greybox por arte final siguiendo `aethelgard-asset-guide`:

- **Mapas nuevos (`7×`, todos `1280×720`):** `smuggler_tunnels_pass`, `deepforge_mines_entry`, `deepforge_molten_heart`, `thaddeus_workshop_ruins`, `highroad_waystation_inn`, `sunken_observatory_entry`, `sunken_observatory_sanctum`.
- **Combat Backgrounds (`7×`, `1280×720`):** Uno por cada mapa nuevo bajo `assets/backgrounds/combat/<map_id>/combat_background_01.png`.
- **Personajes jugables Wave 2 (`64×80` + `walk/` + `attack/` + portrait `128×128`):**
  - Arte completo pendiente: **Goran**, **Thaddeus**, **Zephyr**.
  - Solo `walk/`/`attack/` pendientes: **Caelen**.
- **Enemigos `bck/` ya listos para pulido/integración (`6×`):** `flayed_duelist`, `slag_homunculus`, `furnace_warden`, `ironforge_tyrant`, `molten_sovereign`, `blood_god_avatar`.
- **Enemigos nuevos a ilustrar desde cero (`4×`):** `blightmane_alpha` (`112×112`), `obsidian_reliquary_warden` (`112×112`), `abyssal_cistern_maw` (`112×112`), `echo_of_the_first_star` (`128×144` + portrait `128×128`).
- **Props clave (`15×`):** `smuggler_crates_stack`, `tunnel_support_beams`, `secret_hatch_door`, `minecart_ore_prop`, `glowing_ore_vein`, `molten_anvil_altar`, `clockwork_workbench`, `unstable_crystal_coil`, `scrap_automaton_pile`, `traveler_stagecoach`, `wanted_minstrel_poster`, `camp_ambush_tent`, `broken_starlight_astrolabe`, `celestial_orrery_pedestal`, `first_star_mirror_altar`.
