# The Rise of Aethelgard — Story & Quest Roadmap (10h Campaign)

> **Estado del documento:** Documento vivo de diseño narrativo y especificación técnica de producción.  
> **Objetivo de duración:** **~9.5–10 horas** jugando la historia principal ("a piñón", ~15–35 min por Main Quest según formato mixto), más **~2–3 horas** adicionales en sidequests de compañeros opcionales.

---

## 1. Pilares de Lore (Canon Oficial)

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

## 2. Elenco de Compañeros y Notas de Implementación

### A. Grupo de Historia Principal (6 personajes)
| Personaje | Clase | Rol narrativo | Cómo se une | Notas técnicas pendientes |
| :--- | :--- | :--- | :--- | :--- |
| **Rowan** | Sunwarden Vanguard | Protagonista, primogénito bastardo | Inicial (Oakhaven) | Listo |
| **Rachel** | Orchid Witch | Amada de Rowan, ancla emocional | Inicial (Oakhaven) | Listo |
| **Lyra** | Grove Botanist | Herborista de Oakhaven | Acto I (*Find Lyra*) | Promover/asegurar como obligatoria antes de MQ3 |
| **Melissa** | Weave Scholar | Erudita del Lyceum | Acto I (*The Foul Monolith*) | Promover/asegurar como obligatoria antes de MQ3 |
| **Jack** | Wilderness Hunter | Cazador; interés romántico mutuo (tímido) con Lyra | **Acto II (MQ5)** | Sprite/portrait listos; requiere quest de reclutamiento + walk sheet si falta |
| **Sister Valora** | Clériga / Sacerdotisa | **Healer / Buffer clásica** (fe pura del reino) | **Acto III (MQ10)** | **Refactor pendiente:** en `src/data/classes.py` aparece como `inquisitor` con ritos de sangre; cambiar a Clériga/Sacerdotisa |

### B. Compañeros Opcionales (4 Sidequests propias — Wave 2)
| Personaje | Clase | Ventana de Sidequest |
| :--- | :--- | :--- |
| **Caelen** | Frontier Scout | Acto I / II (Rutas de contrabando en Paso de Amberfell) |
| **Goran** | Ironclad Berserker | Acto II (Minas del Norte / Forja Profunda) |
| **Thaddeus** | Blight Artificer | Acto III (Taller experimental / Ruinas Ley) |
| **Zephyr** | Steppe Minstrel | Acto III / IV (Posadas de las Tierras Altas) |

---

## 3. Convenciones Técnicas de Assets (Referencia Rápida)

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

## 4. Mapa Maestro de la Campaña (~10 Horas "a piñón")

| Acto | Misiones Principales | Tiempo est. | Bioma / Región | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **Acto I** | MQ1–MQ3 | ~50 min | Oakhaven, Briarwood, Rooted Hollows, Paso de Amberfell | **Greybox implementado y verificado** |
| **Acto II** | MQ4–MQ8 | ~2h 15m | Amberfell, Espesura Gris, Lyceum, Piedra Blanca, 2º Manantial | **Greybox implementado y verificado** |
| **Acto III** | MQ9–MQ13 | ~2h 15m | Priorato de la Luz Rota, Lindenbrook, Aguja de Highwatch | **Greybox implementado y verificado** |
| **Acto IV** | MQ14–MQ18 | ~2h 10m | Suburbios de la Capital, Acueductos, Criptas Reales, Corte | **Greybox implementado y verificado** |
| **Acto V** | MQ19–MQ22 | ~2h 05m | Capital Terraformada, Santuario Real, Nexo del Astral Void | **Greybox implementado y verificado** |
| **Total Main** | **22 Main Quests** | **~9h 35m** *(~10h con gestión)* | **5 Regiones + 5 Hubs (43 mapas nuevos)** | **Greybox 100 % implementado y verificado** |
| **Sidequests** | Caelen, Goran, Thaddeus, Zephyr | +2h–3h | 4 Cadenas Opcionales (Wave 2) | **Detallado abajo** |

---

## 5. ACTO I — Cenizas en la Frontera (~50 min)

### Estado actual (Ya implementado)
- **MQ1 — *Shadows in Briarwood*** (`shadow_in_briarwood`): `oakhaven_village` (`1280×720`), `oakhaven_village_main` (`1280×720`), `briarwood_verge` (`640×1080`). Jefe: `corrupted_treant`.
- **MQ2 — *Whispers in the Roots*** (`whispers_in_the_roots`): `rooted_hollows` (`1280×720`). Jefe: `root_goliath`.
- **Ajustes de continuidad requeridos antes de MQ3:**
  1. Convertir `find_lyra` y `briarwood_monolith` en pasos obligatorios previos a salir de Oakhaven hacia el Paso de Amberfell.
  2. Reubicar/integrar la revelación de `PROLOGUE_VICTORY_NODES` al sellar la *Blight Font* de `rooted_hollows`: allí encuentran el **Sello del Alto Prelado** incrustado en la raíz madre.
  3. Habilitar la puerta del Ayuntamiento (`trigger_enter_townhall_oakhaven` en `oakhaven_village_main`) para iniciar **MQ3**.

---

### MQ3 — *El Sello en la Ceniza* (~25 min)
**Objetivo narrativo:** Informar a Elder Tomas sobre el Sello del Alto Prelado, recibir la noticia de la muerte del Rey y el cierre de fronteras por el Consejero Real, y romper el bloqueo militar en el Paso de Amberfell.

#### Mapa 1.1: `townhall_interior_oakhaven` (*Ayuntamiento de Oakhaven*)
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

#### Mapa 1.2: `amberfell_pass_south` (*Desfiladero Sur de Amberfell*)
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

#### Mapa 1.3: `amberfell_pass_north` (*Mirador del Valle*)
- **Tipo:** Zona panorámica de transición / Safe Zone narrativa.
- **Dimensiones y Pantallas:** **`1280×360`** (**2×1 pantallas**).
- **Dirección de Arte:** Sendero elevado junto al acantilado con vista panorámica del reino interior de Aethelgard, un antiguo santuario Sunwarden derruido en el centro y un poste indicador hacia Amberfell al este.
- **Atmósfera:** `ambient_light: [215, 190, 175]` (amanecer dorado), `ambient_particles: "dust"`.
- **Escena:** Rachel atiende a Rowan tras el combate contra Varrick; dialogan sobre su juramento en la incursión y la muerte del Rey. Melissa señala un destello violeta apenas perceptible en el cielo lejano.
- **Props (`assets/sprites/props/`):**
  - `broken_sunwarden_shrine.png` (**`64×80`**): Estatua/monolito solar agrietado (cura HP/MP al interactuar).
  - `milepost_amberfell.png` (**`32×48`**): Poste de madera con flechas direccionales.

---

## 6. ACTO II — La Terraformación Oculta (~2h 15m)

> **Arco del Acto:** El grupo descubre que la Plaga no es un brote aislado ni una enfermedad natural: está dirigida contra los **Manantiales Antiguos** para **terraformar** Aethelgard y permitir que entidades incorpóreas del **Astral Void** tomen forma física. Se une **Jack** (y empieza su dinámica romántica tímida con **Lyra**).

---

### MQ4 — *Las Puertas de Amberfell* (~20 min)
**Sinopsis:** El grupo llega a la próspera ciudad comercial de **Amberfell**. Aunque la fachada parece intacta, hay patrullas nerviosas del Consejo y cazadores desaparecidos en la cercana **Espesura Gris**. Conocen a **Jack**, quien planea colarse en el bosque para rescatar a sus compañeros; **Lyra** insiste en acompañarle con antídotos.

#### Mapa 2.1: `amberfell_town` (*Ciudad Fronteriza de Amberfell*)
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

#### Mapa 2.2: `amberfell_inn_interior` (*Posada El Ciervo Dorado*)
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

### MQ5 — *Rastros en la Espesura Gris* (~25 min)
**Sinopsis:** Jack guía al grupo por un paso oculto hacia la **Espesura Gris**, un bosque pantanoso donde la savia ha tornado gris-violeta. Encuentran un emplazamiento de **Geomantes Corruptos** cultivando esporas de terraformación y rescatan a los cazadores atrapados. **Jack se une oficialmente al grupo.**

#### Mapa 2.3: `greywood_mire_west` (*Linde de la Espesura Gris*)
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

#### Mapa 2.4: `greywood_spore_hollow` (*Claro de la Siembra*)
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

### MQ6 — *El Archivo del Lyceum* (~30 min)
**Sinopsis:** Melissa guía al grupo a la ciudad académica del **Lyceum** para analizar la Savia Astral. Encuentran el Ala Subterránea clausurada por el Consejo. Al infiltrarse hasta el Observatorio, descubren la verdad: la *Root Blight* está **terraformando** Aethelgard para que seres del **Astral Void** puedan manifestarse físicamente.

#### Mapa 2.5: `lyceum_courtyard` (*Atrio del Lyceum*)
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

#### Mapa 2.6: `lyceum_sealed_wing` (*Ala Sellada del Archivo*)
- **Tipo:** Mazmorra Sala 1 de 2 (Combates + puzle de 3 atriles rúnicos).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Galerías de biblioteca en penumbra, alfombras rojas raídas, estanterías altas de caoba, libros esparcidos y 3 atriles de cristal que abren la bóveda del Observatorio al oeste/norte.
- **Atmósfera:** `ambient_light: [120, 115, 160]`, `ambient_particles: "dust"`, luces azules/violetas en candelabros arcanos.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/lyceum_sealed_wing/combat_background_01.png` y `02.png`: Pasillo de biblioteca oscura con vidrieras astrales rotas.
- **Props (`assets/sprites/props/`):**
  - `arcane_lectern_off.png` / `arcane_lectern_on.png` (**`32×48`**): Atriles rúnicos interactivos (puzle simple: activar los 3 para desbloquear la puerta norte).
  - `tall_bookshelf.png` (**`64×80`**): Estantería alta de libros antiguos.

#### Mapa 2.7: `lyceum_observatory_vault` (*Bóveda del Observatorio*)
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

### MQ7 — *La Purga de Piedra Blanca* (~25 min)
**Sinopsis:** Siguiendo la ruta hacia el Segundo Manantial, llegan a **Piedra Blanca**, donde fuerzas fanáticas del **Alto Prelado** están quemando el pueblo alegando que la infección es "castigo divino". Al frenar la purga descubren pruebas de que el Alto Prelado coordina los movimientos militares siguiendo el consejo envenenado del **Consejero Real**.

#### Mapa 2.8: `whitebridge_hamlet` (*Aldea de Piedra Blanca*)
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

### MQ8 — *El Segundo Manantial* (~35 min — Clímax del Acto II)
**Sinopsis:** Con la clave de las órdenes, el grupo corre hacia el **Manantial Antiguo del Este** para impedir que sea corrompido. Llegan justo cuando el ritual concluye: el cielo subterráneo se desgarra y el primer **Heraldo del Astral Void** se materializa físicamente ante ellos.

#### Mapa 2.9: `wellspring_sanctum_entry` (*Vestíbulo del Manantial del Este*)
- **Tipo:** Mazmorra Sala 1 de 3 (Puzle de 2 pedestales + combates).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Templo Sunwarden semienterrado en roca viva; columnas solares doradas partidas por vetas cristalinas púrpuras que descienden desde el techo.
- **Atmósfera:** `ambient_light: [130, 120, 165]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/wellspring_sanctum_entry/combat_background_01.png`: Columnata antigua con cristales violetas emergiendo del suelo.
- **Props (`assets/sprites/props/`):**
  - `sun_seal_pedestal.png` (**`32×48`**): Pedestal Sunwarden (alinear 2 para abrir la compuerta norte/este).
  - `astral_crystal_pillar.png` (**`48×80`**): Pilar cristalino irradiando luz púrpura `(180, 90, 255)`.

#### Mapa 2.10: `wellspring_catacombs` (*Galerías del Éter*)
- **Tipo:** Mazmorra Sala 2 de 3 (Recorrido largo con élites y primeros seres del Astral Void).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Pasadizos abisales donde el agua subterránea refleja estrellas y constelaciones en lugar de techo de roca; puentes estrechos sobre pozos brillantes de savia astral.
- **Atmósfera:** `ambient_light: [85, 75, 135]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/wellspring_catacombs/combat_background_01.png` y `02.png`: Puente de piedra sobre un abismo estrellado de éter violeta.
- **Props (`assets/sprites/props/`):**
  - `starlight_puddle.png` (**`64×48`**): Charco de éter que refleja constelaciones.
  - `blighted_root_arch.png` (**`96×96`**): Arco natural de raíces oscuras luminosas.

#### Mapa 2.11: `east_wellspring_altar` (*Altar del Segundo Manantial*)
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

## 7. ACTO III — El Linaje y la Fe Rota (~2h 15m)

> **Arco del Acto:** El grupo busca respuestas sobre los Sunwardens en el **Priorato de la Luz Rota**, recluta a **Sister Valora**, descubre la verdad sobre el nacimiento de **Rowan** (primogénito bastardo del Rey), sobrevive a un asedio inquisitorial y derrota al **Alto Prelado**, un humano manipulado que antes de morir revela la traición suprema del **Consejero Real**.

---

### MQ9 — *El Priorato de la Luz Rota* (~20 min)
**Sinopsis:** Guiados por las referencias del Lyceum, llegan a un antiguo Priorato de los Sunwardens en las tierras altas donde hoy se refugian supervivientes de las purgas. Allí conocen a **Sister Valora**, una sacerdotisa (*healer/buffer*) que desobedece al clero para sanar a los heridos y sospecha que la cúpula eclesiástica ha perdido el juicio. Para demostrar cómo desterrar al *Astral Void*, necesitan entrar en las catacumbas selladas bajo la capilla.

#### Mapa 3.1: `broken_light_priory` (*Priorato de la Luz Rota*)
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

#### Mapa 3.2: `priory_chapel_interior` (*Capilla de la Luz Rota*)
- **Tipo:** Interior / Safe Zone (enfermería, descanso/lore y acceso a catacumbas).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Capilla austera convertida en enfermería; bancos apartados, camastros con heridos, altar de mármol con un emblema Sunwarden apagado y una verja/escalera trasera hacia las catacumbas.
- **Atmósfera:** `ambient_light: [185, 175, 180]`, `ambient_particles: "dust"`, velas cálidas `(255, 200, 125)`.
- **Conexiones:** Salida sur ↔ `broken_light_priory` | Trampilla/arco norte → `priory_catacombs_upper`.
- **Props (`assets/sprites/props/`):**
  - `sunwarden_altar_dim.png` (**`96×64`**): Altar solar apagado.
  - `infirmary_cots.png` (**`64×48`**): Camastros de enfermería.

---

### MQ10 — *Las Crónicas del Juramento* (~25 min)
**Sinopsis:** Junto a **Sister Valora**, descienden a las **Catacumbas del Juramento** para recuperar el **Tomo de la Vigilia Solar**, el antiguo ritual Sunwarden contra intrusos del plano astral. En el sagrario final descubren murales olvidados: los Sunwardens solo servían a la **sangre directa de la Corona**, y el relicario reacciona levemente al acercarse Rowan. **Sister Valora se une permanentemente al grupo.**

#### Mapa 3.3: `priory_catacombs_upper` (*Catacumbas del Juramento*)
- **Tipo:** Mazmorra Sala 1 de 2 (Combates + puzle de 2 incensarios).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Criptas eclesiásticas de arcos góticos bajos, osarios laterales, musgo oscuro y braseros litúrgicos encendidos con llamas violetas anómalas.
- **Atmósfera:** `ambient_light: [110, 105, 145]`, `ambient_particles: "dust"`, luces violeta/naranja en incensarios.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/priory_catacombs_upper/combat_background_01.png`: Pasillo gótico subterráneo con candelabros y nichos.
- **Props (`assets/sprites/props/`):**
  - `corrupted_censer_brazier.png` (**`32×48`**): Incensario litúrgico interactivo (purificar/encender 2 para abrir la puerta norte).

#### Mapa 3.4: `priory_reliquary_sanctum` (*Sagrario de las Crónicas*)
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

### MQ11 — *La Carta de la Sirvienta* (~20 min — Revelación Personal)
**Sinopsis:** Siguiendo los registros de protección del Priorato, Rowan y el grupo viajan a la aldea natal de su madre, **Lindenbrook**. En la vieja cabaña familiar descubren un cofre oculto con una carta manuscrita y el **Anillo de Lacre Real**: el difunto Rey amó en secreto a una humilde sirvienta de palacio, y **Rowan es su primogénito bastardo**. Al verse convertido sin querer en el legítimo primero en la sucesión, Rowan duda; **Rachel** reafirma su promesa junto a él frente a la tumba de su madre.

#### Mapa 3.5: `lindenbrook_village` (*Aldea de Lindenbrook*)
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

#### Mapa 3.6: `rowan_mother_cottage` (*Cabaña de la Madre de Rowan*)
- **Tipo:** Interior / Safe Zone (Escena de revelación).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Hogar sencillo y polvoriento preservado en silencio; un telar antiguo, mesa de madera, chimenea fría y un arca familiar cerrada al fondo.
- **Atmósfera:** `ambient_light: [190, 175, 160]`, `ambient_particles: "dust"`, haz de luz entrando por la ventana.
- **Props (`assets/sprites/props/`):**
  - `wooden_heirloom_chest.png` (**`48×48`**): Arca con doble fondo (otorga `maid_testament_letter` y `royal_signet_ring`).
  - `weaving_loom.png` (**`64×64`**): Telar de madera antiguo.

---

### MQ12 — *Asedio al Priorato* (~25 min)
**Sinopsis:** Al regresar a **Broken Light Priory**, las tropas del **Alto Prelado** han rodeado el santuario para silenciar cualquier registro sobre el heredero. El grupo rompe el cerco defendiendo el claustro. Tras la batalla, mientras atienden heridos, **Jack y Lyra** comparten un momento casi confesional antes de ser interrumpidos por la noticia de dónde se oculta el Alto Prelado: la **Aguja de Highwatch**.

#### Mapa 3.7: `broken_light_priory_siege` (*Priorato Bajo Asedio*)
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

### MQ13 — *La Aguja de Highwatch* (~35 min — Clímax del Acto III)
**Sinopsis:** Ascenso a la catedral-observatorio de **Highwatch**, donde el **Alto Prelado Aldric** dirige el ritual del Tercer Manantial para abrir una brecha mayor sobre el reino. Al derrotarlo, el trance astral que nublaba su mente se rompe: el anciano descubre horrorizado que el *Astral Void* no trae salvación sino extinción, y confiesa antes de morir que fue manipulado desde el principio por el **Consejero Real**, quien mató al Rey y está a punto de asumir la **Regencia** en la Alta Capital.

#### Mapa 3.8: `highwatch_base_stair` (*Escalinata de Highwatch*)
- **Tipo:** Mazmorra Sala 1 de 3 (Tramo exterior montañoso con combates).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Larga escalinata de piedra gris-azulada suspendida entre riscos nevados/ventosos, con cristales del *Astral Void* perforando los parapetos y estandartes del Prelado ondeando bajo la aurora violeta.
- **Atmósfera:** `ambient_light: [105, 95, 150]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/highwatch_base_stair/combat_background_01.png`: Escalinata de alta montaña bajo cielo nocturno astral.

#### Mapa 3.9: `highwatch_nave` (*Nave Astral de la Aguja*)
- **Tipo:** Mazmorra Sala 2 de 3 (Puzle de 2 prismas solares + élite).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Catedral monumental con altísimas columnas góticas, alfombra púrpura rasgada y grandes ventanales rotos por donde entra la luz violeta del cielo. En el centro-norte hay dos prismas solares que deben alinearse para disipar la barrera hacia la cima.
- **Atmósfera:** `ambient_light: [95, 85, 145]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/highwatch_nave/combat_background_01.png`: Nave gótica iluminada por haces violetas desde los ventanales.
- **Props (`assets/sprites/props/`):**
  - `sun_prism_pedestal.png` (**`48×64`**): Prisma giratorio de cristal solar (puzle de 2 pedestales).
  - `stained_glass_debris.png` (**`64×48`**): Cristales de colores y escombros.

#### Mapa 3.10: `highwatch_spire_summit` (*Cima de la Aguja*)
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

## 8. ACTO IV — La Máscara de la Regencia (~2h 10m)

> **Arco del Acto:** El grupo se infiltra en la **Alta Capital**, cruza los **Acueductos**, regresa a las **Criptas Reales** donde comenzó el exilio de Rowan para probar el asesinato del Rey y legitimar su primogenitura, rompe el velo ilusorio sobre la ciudad e irrumpe en el Salón de Audiencias para **desenmascarar a Lord Canciller Vaelor Thorne** como un infiltrado del *Astral Void*.

---

### MQ14 — *La Ciudad Dorada en Penumbra* (~20 min)
**Sinopsis:** Llegada al Distrito Bajo de la **Alta Capital**. Las calles lucen estandartes de luto real en negro y oro mientras heraldos anuncian la inminente proclamación de **Lord Canciller Vaelor Thorne** como Regente (al haber muerto el Rey sin descendencia legítima). En la taberna *La Corona Quebrada*, el grupo contacta con el **Comandante Garrick** de la vieja Guardia Real, que les facilita el acceso clandestino a los Acueductos.

#### Mapa 4.1: `capital_lower_district` (*Distrito Bajo de la Alta Capital*)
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

#### Mapa 4.2: `capital_safehouse_tavern` (*Taberna La Corona Quebrada*)
- **Tipo:** Interior / Safe Zone (base de operaciones Acto IV: descanso + party + aliados).
- **Dimensiones y Pantallas:** **`640×360`** (**1×1 pantalla**).
- **Dirección de Arte:** Taberna discreta de madera oscura, mapas tácticos de la Capital sobre una mesa trasera y cortinas corridas.
- **Atmósfera:** `ambient_light: [195, 170, 145]`, `ambient_particles: "dust"`, luces cálidas `(255, 190, 110)`.
- **NPCs:**
  - **Comandante Garrick:** `64×80` (`guardia_09_capitan_real.png` existente) + portrait `garrick.png` (`128×128`).
  - **Posadero / Enlace:** `64×80` (`npc_variant_08_mercader_bigote.png` existente).

---

### MQ15 — *Las Venas Bajo los Muros* (~25 min)
**Sinopsis:** Cruce clandestino por los **Acueductos de la Capital** para llegar al subsuelo de las Criptas Reales. En un rellano seco antes de la ascensión, **Jack y Lyra** comparten su gran momento romántico (se confiesan por fin sus sentimientos antes del asalto final) y **Rowan y Rachel** renuevan su promesa.

#### Mapa 4.3: `capital_aqueducts_west` (*Acueductos — Tramo Oeste*)
- **Tipo:** Mazmorra Sala 1 de 2 (Puzle de 2 válvulas + combates).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Canales subterráneos de piedra verdosa húmeda, arcos de ladrillo antiguo, aguas oscuras con reflejos alquímicos y pasarelas estrechas con compuertas.
- **Atmósfera:** `ambient_light: [100, 120, 130]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/capital_aqueducts_west/combat_background_01.png` y `02.png`: Pasarela de acueducto sobre aguas verdosas iluminadas por antorchas.
- **Props (`assets/sprites/props/`):**
  - `sluice_valve_wheel.png` (**`32×48`**): Rueda de compuerta (activar 2 para drenar el paso este).
  - `sewer_grate_arch.png` (**`64×64`**): Arco enrejado de drenaje.

#### Mapa 4.4: `capital_aqueducts_cistern` (*Cisterna de la Marea Negra*)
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

### MQ16 — *Las Criptas Reales* (~30 min)
**Sinopsis:** Regreso al foco donde Rowan descubrió la plaga meses atrás (motivo por el cual Vaelor lo mandó a la incursión fronteriza para matarlo). En el **Sepulcro del Rey**, vencen a la abominación dejada para ocultar el crimen y obtienen dos pruebas decisivas: el rastro del **Veneno Astral** con el que asesinaron al Rey y el **Edicto de Sucesión Real** que reconoce oficialmente a Rowan como su primogénito.

#### Mapa 4.5: `royal_crypts_hall` (*Galería de los Reyes*)
- **Tipo:** Mazmorra Sala 1 de 3.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Pasillos fúnebres de mármol negro y estatuas de antiguos monarcas estranguladas por venas de *Root Blight* roja y violeta.
- **Atmósfera:** `ambient_light: [105, 95, 130]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/royal_crypts_hall/combat_background_01.png`: Galería de estatuas reales cubiertas de raíces negras.

#### Mapa 4.6: `royal_crypts_ossuary` (*Osario Abisal*)
- **Tipo:** Mazmorra Sala 2 de 3 (Puzle de 2 sellos dinásticos que responden al anillo de Rowan).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Cripta profunda con fosas de huesos, raíces pulsantes y dos portones sellados con el escudo Sunwarden de la Corona.
- **Atmósfera:** `ambient_light: [90, 80, 120]`, `ambient_particles: "spores"`.
- **Props (`assets/sprites/props/`):**
  - `bloodline_seal_gate.png` (**`64×96`**): Puerta dinástica sellada.
  - `abysmal_root_veins.png` (**`64×64`**): Racimo de raíces abisales.

#### Mapa 4.7: `royal_crypts_king_tomb` (*Sepulcro del Rey*)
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

### MQ17 — *La Torre del Velo* (~25 min)
**Sinopsis:** Para que la corte vea la verdad con sus propios ojos, el grupo asalta la **Torre del Velo**, desde donde una noble cómplice de Vaelor mantiene un espejismo dorado que oculta la terraformación de la ciudad. Al romper el Prisma del Velo, toda la Alta Capital descubre el cielo rasgado sobre palacio.

#### Mapa 4.8: `veil_tower_interior` (*Torre del Velo — Ascenso*)
- **Tipo:** Mazmorra Sala 1 de 2 (Ascenso vertical con combates).
- **Dimensiones y Pantallas:** **`640×1080`** (**1×3 pantallas verticales**).
- **Dirección de Arte:** Interior aristocrático en terciopelo carmesí, oro y espejos encantados distorsionando la luz.
- **Atmósfera:** `ambient_light: [140, 105, 145]`, `ambient_particles: "dust"`.

#### Mapa 4.9: `veil_tower_chamber` (*Cámara del Prisma del Velo*)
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

### MQ18 — *El Juicio del Regente* (~30 min — Clímax del Acto IV)
**Sinopsis:** En el **Gran Salón de Audiencias**, **Lord Canciller Vaelor Thorne** está a punto de recibir el cetro de Regente ante la nobleza conmocionada por la caída del velo. Rowan irrumpe junto a todo el grupo y el Comandante Garrick, presenta el **Anillo de Lacre**, el **Edicto de Sucesión Real** y las pruebas del magnicidio. **Sister Valora** alza el **Tomo de la Vigilia Solar**: su luz quema el disfraz humano de Vaelor ante toda la corte, **desenmascarándolo como un infiltrado del *Astral Void***. Vaelor arroja la máscara, invoca una vanguardia astral en el salón y abre el paso hacia el **Manantial Primordial** bajo el palacio para completar la terraformación por la fuerza.

#### Mapa 4.10: `royal_audience_hall` (*Gran Salón de Audiencias*)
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

## 9. ACTO V — El Ascenso de Aethelgard (~2h 05m)

> **Arco del Acto:** Con la mascarada rota, Vaelor acelera la terraformación desde el corazón de la capital. El grupo atraviesa las calles invadidas, supera el Santuario de los Antiguos Reyes, derrumba los Pilares del Vacío y derrota a **Lord Canciller Vaelor Thorne** en sus dos formas finales del *Astral Void*, culminando en la coronación de **Rowan y Rachel**.

---

### MQ19 — *La Capital Terraformada* (~25 min)
**Sinopsis:** Las avenidas de la Alta Capital mutan bajo raíces luminosas y criaturas del *Astral Void* plenamente encarnadas. Garrick y la guardia leal (junto a cameos en retaguardia de los aliados de Wave 2 reclutados) mantienen la línea mientras el grupo se abre camino hacia el Palacio Interior.

#### Mapa 5.1: `capital_avenue_blighted` (*Avenida Real Terraformada*)
- **Tipo:** Zona Urbana Hostil (Tramo 1 de 2).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Gran bulevar real fracturado por raíces negras/violetas colosales, estatuas derribadas y el firmamento dominado por la nebulosa del *Astral Void*.
- **Atmósfera:** `ambient_light: [120, 95, 165]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/capital_avenue_blighted/combat_background_01.png` y `02.png`: Avenida imperial cubierta de raíces bioluminiscentes bajo cielo astral.
- **Props (`assets/sprites/props/`):**
  - `terraform_root_spire.png` (**`96×128`**): Espira masiva de raíces astrales rompiendo el pavimento.
  - `fallen_royal_statue.png` (**`80×64`**): Estatua de caballero Sunwarden derribada.

#### Mapa 5.2: `palace_outer_courtyard` (*Patio del Palacio Interior*)
- **Tipo:** Zona Urbana Hostil (Tramo 2 de 2 + Punto de reagrupamiento con aliados).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Explanada frente a los enormes portones abiertos del Palacio Real; barricadas defensivas de la Guardia Real al sur y un brote masivo de cristales astrales al norte.
- **Atmósfera:** `ambient_light: [115, 90, 160]`, `ambient_particles: "spores"`.
- **Props (`assets/sprites/props/`):**
  - `palace_gates_breached.png` (**`128×96`**): Portones reales forzados por raíces.
- **Enemigos de MQ19 (mirando `→`):**
  - `stareater_wisp` (`80×80`), `comet_stalker` (`80×80`), `void_mirror` (`80×80`), `celestial_hermit` (`112×112`).

---

### MQ20 — *El Santuario de los Antiguos Reyes* (~30 min)
**Sinopsis:** El Palacio Interior se ha convertido en una catedral astral. Rowan despierta los tres braseros del **Santuario de los Reyes** asumiendo plenamente su sangre y el legado Sunwarden, y derrota al verdugo del vacío que custodia el descenso hacia el Manantial Primordial.

#### Mapa 5.3: `palace_grand_gallery` (*Galería Real Corrompida*)
- **Tipo:** Mazmorra Sala 1 de 3.
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Salones palaciegos con tapices desgarrados, columnas flotantes resquebrajadas y vetas doradas/violetas en el suelo.
- **Atmósfera:** `ambient_light: [110, 90, 155]`, `ambient_particles: "spores"`.

#### Mapa 5.4: `palace_sunwarden_sanctum` (*Santuario de los Reyes*)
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

#### Mapa 5.5: `sanctum_threshold_arena` (*Umbral del Trono Profundo*)
- **Tipo:** Mazmorra Sala 3 de 3 (Arena del Jefe).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Puente de mármol suspendido sobre un abismo estrellado que desciende hacia el Nexo.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/sanctum_threshold_arena/combat_background_01.png`: Puente de mármol sobre el abismo estelar.
- **Enemigos de MQ20 (mirando `→`):**
  - `amalgam_of_veins` (`80×80`), `chorus_of_damned` (`80×80`), `scylla_bone_weaver` (`112×112`), `rift_warden` (`112×112`).
  - **Jefe — El Supervisor de Ceniza, Verdugo del Velo** (`ashen_overseer`, `BOSS`, **`128×144`**) — Basado directamente en `bck/ashen_overseer.png`.

---

### MQ21 — *Los Pilares del Vacío* (~30 min)
**Sinopsis:** En las entrañas del **Manantial Primordial**, tres anclajes astrales sostienen el puente directo hacia el cielo del *Astral Void*. El grupo derriba los tres pilares y destruye la singularidad viviente que sella la entrada al Trono Terraformado.

#### Mapa 5.6: `void_nexus_approach` (*Camino de los Pilares*)
- **Tipo:** Mazmorra Final Sala 1 de 2 (3 objetivos de destrucción + encuentros de alto nivel).
- **Dimensiones y Pantallas:** **`1280×1080`** (**2×3 pantallas**).
- **Dirección de Arte:** Pasarelas de mármol blanco y raíces negras flotando sobre un océano de nebulosas índigo; tres plataformas laterales albergan sendos Pilares del Vacío.
- **Atmósfera:** `ambient_light: [95, 75, 155]`, `ambient_particles: "spores"`.
- **Combat Backgrounds (`1280×720`):**
  - `assets/backgrounds/combat/void_nexus_approach/combat_background_01.png`: Pasarela flotante sobre constelaciones y raíces oscuras.
- **Props (`assets/sprites/props/`):**
  - `void_anchor_pillar.png` (**`64×128`**): Pilar ancla astral (3 unidades interactivas).

#### Mapa 5.7: `void_nexus_core_gate` (*Antecámara de la Singularidad*)
- **Tipo:** Mazmorra Final Sala 2 de 2 (Mini-Jefe Final + Punto de Descanso/Guardado definitivo).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas**).
- **Dirección de Arte:** Plataforma circular frente al portal del Trono Terraformado, con un cristal de brasa solar (curación total + guardado previo al clímax).
- **Props (`assets/sprites/props/`):**
  - `dawn_ember_save_crystal.png` (**`48×64`**): Cristal de descanso y guardado final (`LightSource` `(255, 220, 130)`).
- **Enemigos de MQ21 (mirando `→`):**
  - `stareater_wisp` (`80×80`), `comet_stalker` (`80×80`), `celestial_hermit` (`112×112`).
  - **Jefe — La Singularidad Nula** (`null_singularity`, `BOSS`, **`128×144`**) — Basada directamente en **`bck/null_singularity.png`**.

---

### MQ22 — *El Trono Terraformado* (~40 min — Jefe Final en 2 Fases + Epílogo Jugable)
**Sinopsis:** En el corazón del Manantial Primordial espera **Lord Canciller Vaelor Thorne** en su verdadera gloria astral. Tras rechazar su oferta de un Aethelgard eterno bajo el vacío, Rowan y su grupo combaten contra Vaelor en **dos fases consecutivas**. Al caer, la brecha celestial se cierra, la *Root Blight* se marchita en todo el reino y la historia culmina en el **Salón de la Coronación**, donde **Rowan acepta el trono junto a Rachel**.

#### Mapa 5.8: `primal_wellspring_throne` (*El Trono Terraformado*)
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

#### Mapa 5.9: `aethelgard_coronation_hall` (*Salón de la Coronación — Epílogo Jugable*)
- **Tipo:** Epílogo / Safe Zone (variante luminosa y restaurada de `royal_audience_hall`).
- **Dimensiones y Pantallas:** **`1280×720`** (**2×2 pantallas** — reutiliza la estructura de `royal_audience_hall` limpia y bañada en sol dorado).
- **Atmósfera:** `ambient_light: [245, 230, 200]` (amanecer dorado radiante), `ambient_particles: "dust"`.
- **Escena final:** El jugador puede conversar con todos los compañeros (incluido **Elder Tomas**, **Melissa** como nueva Decana del Lyceum, **Sister Valora** reformando el clero, **Jack y Lyra** oficialmente juntos y tomados de la mano, más los compañeros opcionales de Wave 2 que hayan sido reclutados) antes de subir al estrado, donde **Rowan acepta la Corona de Aethelgard junto a Rachel como Reina**, dando inicio a la Edad Dorada que antecede a *Quest for Aethelgard*.

---

## 10. SIDEQUESTS DE COMPAÑEROS OPCIONALES (Wave 2 — +2h a 3h)

> [!NOTE]
> La especificación completa de todas las sidequests opcionales (**`SQ1–SQ11`**, incluyendo reclutamientos Wave 2, cacerías de élites, misiones de lore, el Superboss opcional del Acto V, las conexiones bidireccionales exactas en `map.json`, los cameos del Epílogo y su planificación en fases **S0–S2**) se encuentra en [SIDEQUEST_ROADMAP.md](SIDEQUEST_ROADMAP.md). Los resúmenes siguientes de `SQ1–SQ4` quedan como referencia original.

### SQ1 (Caelen — *Frontier Scout*): *Sombras bajo el Desfiladero* (~30 min)
- **Ventana:** Desde el final del Acto I / inicio del Acto II (`amberfell_pass_south` o `amberfell_town`).
- **Sinopsis:** Un enlace herido advierte que el grupo de contrabandistas de **Caelen** (que ayudaba a escapar a refugiados del bloqueo del Consejo) ha sido acorralado en los túneles bajo el desfiladero por un sicario despiadado y monstruos subterráneos.
- **Mapa:** `smuggler_tunnels_pass` (*Túneles del Contrabandista*, **`1280×720`**, 2×2 pantallas). Galerías de piedra con antorchas, barriles, carros volcados y compuerta secreta que conecta Oakhaven con Amberfell.
- **Atmósfera:** `ambient_light: [120, 110, 130]`, `ambient_particles: "dust"`.
- **Combat Background:** `assets/backgrounds/combat/smuggler_tunnels_pass/combat_background_01.png` (`1280×720`).
- **NPCs:** **Caelen** (`64×80`, ya tiene `assets/sprites/caelen.png` y `assets/portraits/caelen.png`; añadir `walk/` si falta), Contrabandistas (x2, `npc_variant_06_viajero_capa.png`, `ciudadano_08_hombre_viajero.png`).
- **Props:** `smuggler_crates_stack.png` (`64×48`), `tunnel_support_beams.png` (`48×80`), `secret_hatch_door.png` (`48×48`).
- **Enemigos (`bck/`):** `crypt_lurker` (`80×80`), `council_halberdier` (`80×80`) + **Jefe — El Duelista Desollado** (`flayed_duelist`, `BOSS`, **`128×144`** — basado directamente en `bck/flayed_duelist.png`).
- **Recompensa:** **Desbloqueo permanente de Caelen** + atajo rápido entre Oakhaven y Amberfell + equipamiento de explorador.

---

### SQ2 (Goran — *Ironclad Berserker*): *Fuego en la Veta Profunda* (~35 min)
- **Ventana:** Acto II (desde `amberfell_inn_interior`).
- **Sinopsis:** El minero y guerrero **Goran** pide ayuda: excavadores enviados por el Consejo perforaron la veta prohibida de las **Minas de Hierro Profundo** buscando cristales para los Geomantes, liberando magma etérico y horrores de la forja.
- **Mapas:**
  1. `deepforge_mines_entry` (*Minas de Hierro Profundo*, **`1280×720`**, 2×2 pantallas): Galerías mineras con raíles, vagonetas y vetas ardientes.
  2. `deepforge_molten_heart` (*Cámara de la Forja Fundida*, **`1280×720`**, 2×2 pantallas): Caverna volcánica presidida por un yunque colosal rodeado de magma.
- **Atmósfera:** `ambient_light: [185, 115, 95]`, `ambient_particles: "dust"` (chispas), luces naranja fuego `(255, 130, 50)`.
- **Combat Background:** `assets/backgrounds/combat/deepforge_mines_entry/combat_background_01.png` (`1280×720`).
- **NPCs:** **Goran** (**`64×80`** combate/walk o **`80×96`** overworld grande — **nuevo sprite `goran.png`, `walk/`, portrait `goran.png` `128×128`**), Mineros rescatados (x2, `npc_variant_03_trabajador_barbudo.png`, `npc_01_herrero.png`).
- **Props:** `minecart_ore_prop.png` (`64×48`), `molten_anvil_altar.png` (`80×64`), `glowing_ore_vein.png` (`48×48`).
- **Enemigos (`bck/`):**
  - `slag_homunculus` (`MINION`, `80×80` — `bck/slag_homunculus.png`), `cinder_sprite` (`MINION`, `80×80` — `bck/cinder_sprite.png`).
  - `furnace_warden` (`ELITE`, `112×112` — `bck/furnace_warden.png`), `ironforge_tyrant` (`ELITE`/mini-jefe, `112×112` — `bck/ironforge_tyrant.png`).
  - **Jefe — Soberano Fundido** (`molten_sovereign`, `BOSS`, **`128×144`** — basado directamente en `bck/molten_sovereign.png`).
- **Recompensa:** **Desbloqueo permanente de Goran** + arma/armadura pesada de forja.

---

### SQ3 (Thaddeus — *Blight Artificer*): *El Experimento Desbocado* (~30 min)
- **Ventana:** Acto II/III (desde `lyceum_courtyard`).
- **Sinopsis:** El inventor excéntrico **Thaddeus** ha estado estabilizando esporas de *Root Blight* en su taller entre ruinas Ley cercanas al Lyceum para crear armas contra la plaga, pero una sobrecarga ha vuelto locos a sus autómatas de laboratorio.
- **Mapa:** `thaddeus_workshop_ruins` (*Taller de las Ruinas Ley*, **`1280×720`**, 2×2 pantallas): Ruina de piedra repleta de bancos de latón, bobinas de cristal chispeantes, tuberías y jaulas mecánicas rotas.
- **Atmósfera:** `ambient_light: [140, 155, 180]`, `ambient_particles: "spores"`, luces cyan/ámbar `(110, 220, 255)`.
- **Combat Background:** `assets/backgrounds/combat/thaddeus_workshop_ruins/combat_background_01.png` (`1280×720`).
- **NPCs:** **Thaddeus** (`64×80` — gafas de latón, abrigo de inventor y trabuco de cristal — **nuevo sprite `thaddeus.png`, `walk/`, portrait `thaddeus.png` `128×128`**).
- **Props:** `clockwork_workbench.png` (`96×64`), `unstable_crystal_coil.png` (`48×80`), `scrap_automaton_pile.png` (`64×48`).
- **Enemigos (`bck/`):**
  - `clockwork_flayer` (`MINION`, `80×80` — `bck/clockwork_flayer.png`), `retching_alchemist` (`MINION`, `80×80` — `bck/retching_alchemist.png`), `possessed_grimoire` (`MINION`, `80×80`).
  - **Jefe — Prototipo Tirano de Latón** (`ironforge_tyrant` versión artífice/latón o `inquisitor_automaton` sobrecargado, `BOSS`, **`128×144`**).
- **Recompensa:** **Desbloqueo permanente de Thaddeus** + consumibles tácticos y accesorio cristalino.

---

### SQ4 (Zephyr — *Steppe Minstrel*): *La Balada del Regente Fantasma* (~30 min)
- **Ventana:** Acto III/IV (desde `broken_light_priory` o `capital_lower_district`).
- **Sinopsis:** El bardo errante **Zephyr** compuso una sátira que expone en verso los sobornos de Vaelor Thorne. Una secta de sicarios de la corte ha rodeado la posada del Camino Real y le ha robado su laúd, en cuyo interior esconde la lista de nobles comprados.
- **Mapa:** `highroad_waystation_inn` (*Posada del Camino Real*, **`1280×720`**, 2×2 pantallas): Parador amurallado junto a la calzada imperial con establos, carroza detenida y un bosquecillo de cipreses al oeste donde acampan los sicarios.
- **Atmósfera:** `ambient_light: [165, 130, 145]` (crepúsculo carmesí), `ambient_particles: "leaves"`.
- **Combat Background:** `assets/backgrounds/combat/highroad_waystation_inn/combat_background_01.png` (`1280×720`).
- **NPCs:** **Zephyr** (`64×80` — capa de estepa, arco recurvo y laúd — **nuevo sprite `zephyr.png`, `walk/`, portrait `zephyr.png` `128×128`**), Posadera (`npc_02_posadera.png`), Viajeros (`ciudadano_08_hombre_viajero.png`, `npc_09_noble.png`).
- **Props:** `traveler_stagecoach.png` (`128×80`), `wanted_minstrel_poster.png` (`32×48`), `camp_ambush_tent.png` (`80×64`).
- **Enemigos (`bck/`):**
  - `hemomancer_acolyte` (`MINION`, `80×80` — `bck/hemomancer_acolyte.png`), `sanguine_thrall` (`MINION`, `80×80` — `bck/sanguine_thrall.png`).
  - **Jefe — Avatar Carmesí del Pacto** (`blood_god_avatar`, `BOSS`, **`128×144`** — basado directamente en `bck/blood_god_avatar.png`, entidad invocada por el jefe de los sicarios para silenciar a Zephyr).
- **Recompensa:** **Desbloqueo permanente de Zephyr** + arco/túnica de bardo + balada dedicada a Rowan y Rachel en el Epílogo.

---

## 11. Resumen Maestro de Producción de Assets

### A. Conteo Total de Mapas Nuevos por Producir
- **Acto I (MQ3):** 3 mapas (`1×` `640×360`, `1×` `1280×360`, `1×` `1280×720`).
- **Acto II (MQ4–MQ8):** 11 mapas (`1×` `640×360`, `9×` `1280×720`, `1×` `1280×1080`).
- **Acto III (MQ9–MQ13):** 10 mapas (`2×` `640×360`, `6×` `1280×720`, `1×` variante nocturna de `broken_light_priory`, `1×` `1280×1080`).
- **Acto IV (MQ14–MQ18):** 10 mapas (`1×` `640×360`, `7×` `1280×720`, `1×` `640×1080`, `1×` `1280×1080`).
- **Acto V (MQ19–MQ22):** 9 mapas (`6×` `1280×720`, `1×` variante luminosa de `royal_audience_hall`, `2×` `1280×1080`).
- **Sidequests Wave 2 (SQ1–SQ4):** 5 mapas (`5×` `1280×720`).
- **Total campaña completa + Wave 2:** **48 mapas nuevos** (incluyendo 2 variantes reutilizadas de iluminación y 5 interiores pequeños `640×360`).

### B. Personajes Jugables Pendientes de Assets Gráficos
- **Main (prioridad alta):** **Sister Valora** (battle idle `64×80`, `walk/`, `attack/`, portrait `128×128`) + `walk/`/`attack/` pendientes para **Jack**.
- **Wave 2 (opcionales):** **Goran**, **Thaddeus**, **Zephyr** (battle idle `64×80`, `walk/`, `attack/`, portrait `128×128`) + `walk/`/`attack/` pendientes para **Caelen**.

### C. Mapa Completo de Aprovechamiento del Pool `assets/sprites/enemies/bck/`
- **Jefes principales mapeados desde `bck/`:**
  - `verdant_abomination.png` (MQ5), `inquisitor_automaton.png` (MQ6), `rift_warden.png` (MQ8 / MQ18), `crimson_gargoyle.png` (MQ10), `blind_archbishop.png` (MQ13 — Alto Prelado Aldric), `drowned_patriarch.png` (MQ15), `carrion_behemoth.png` (MQ16), `baroness_vespera.png` (MQ17), `ashen_overseer.png` (MQ20), `null_singularity.png` (MQ21), **`chronomancer_praetor.png`** (MQ22 Fase 1 — Lord Canciller Vaelor), **`devouring_constellation.png`** (MQ22 Fase 2 — Constelación Devoradora).
- **Jefes de Sidequests mapeados desde `bck/`:**
  - `flayed_duelist.png` (SQ1 Caelen), `molten_sovereign.png` + `ironforge_tyrant.png` (SQ2 Goran), `blood_god_avatar.png` (SQ4 Zephyr).
- **Descartado por recorte visual en archivo origen:** `high_lord_carmilla.png` (borde derecho cortado).
- **Enemigos humanos nuevos por generar (no están en `bck/`):** `council_halberdier`, `council_crossbowman`, `council_captain_varrick` (Acto I), `inquisitor_solarius` (Acto II), `high_inquisitor_malcor` (Acto III).
