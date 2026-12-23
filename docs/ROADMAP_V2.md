# The Rise of Aethelgard — Propuestas y Diseño v2.0

> **Fecha de creación:** 2026-12-20 (sincronizado el 2026-12-21)  
> **Estado:** Integrado en `docs/ROADMAP.md` (`Parte VII`, Fases `V2-1` a `V2-4`). Este documento permanece como referencia compacta de investigación comercial y decisiones de diseño.  
> **Propósito:** Consolidar la identidad propia de *The Rise of Aethelgard*, la investigación de éxitos comerciales del género, el diagnóstico `v1.x` y el catálogo curado de funcionalidades (`V2-CORE` + `V2-01` a `V2-36`) para la versión `2.0`.

---

## Índice

- [Parte 0 — Identidad Propia de *The Rise of Aethelgard* `v2.0` (Definida)](#parte-0--identidad-propia-de-the-rise-of-aethelgard-v20-definida)
- [Parte 1 — Investigación de Éxitos Comerciales del Género](#parte-1--investigación-de-éxitos-comerciales-del-género)
- [Parte 2 — Diagnóstico `v1.x` vs. Brechas para `v2.0`](#parte-2--diagnóstico-v1x-vs-brechas-para-v20)
- [Parte 3 — Catálogo Curado `v2.0` (`V2-CORE` y `V2-01` a `V2-36`)](#parte-3--catálogo-curado-v20-v2-core-y-v2-01-a-v2-36)
- [Parte 4 — Hoja de Ruta `v2.0` Curada por Olas](#parte-4--hoja-de-ruta-v20-curada-por-olas)

---

## Parte 0 — Identidad Propia de *The Rise of Aethelgard* `v2.0` (Definida)

### 1. Filosofía y Pilares
- **Filosofía ("Cartucho de SNES"):** Juego completo y cerrado de salida; cero DLCs, cero microtransacciones, cero parches interminables ni relleno artificial.
- **Pilar Narrativo:** Historia que enganche y merezca pararse a leer (especialmente en la primera partida), respaldada por los pilares canónicos existentes: terraformación oculta del *Astral Void* sobre el Alto Reino, conspiración política de **Vaelor Thorne** vs. fe manipulada de **Aldric**, linaje bastardo de **Rowan** y su vínculo con **Rachel**, y un elenco coral de **10 personajes jugables**.
- **Anti-metas (lo que NO queremos ser):**
  - No copiar barras ajenas (*Overdrive*, *Break & Boost*).
  - Sin QTEs / *Timed Hits* de reflejos en combate.
  - Sin sistemas de relleno que dispersen el foco (minijuegos desconectados, ciclo día/noche, reconstrucción de base o *reward boards* genéricos).
  - Sin fricción gratuita de los 90 (perder 30 minutos al morir, grindeo forzado o peleas eternas contra enemigos débiles).

### 2. Firma Mecánica Propia — *Astral Weaving* + *Astral Resonance*
- **Requisito de desbloqueo:** Ambos personajes deben haber completado su árbol de habilidades base (`~Lv 12–13`, `11–12 SP`).
- **Vínculo exclusivo 1-a-1 por partida:** Una vez un personaje vincula sus habilidades con otro, ambos quedan emparejados en exclusiva durante todo ese *playthrough* (hasta **5 parejas únicas** con el elenco de 10). Esto aporta una rejugabilidad natural altísima, potenciada por **New Game+**.
- **Creación de habilidades fusionadas (`5 SP` por fusión):** Aprovecha los `~13–18 SP` sobrantes entre niveles 12 y 30 (`2–3` fusiones por personaje). La fusión sustituye la ranura de la habilidad original elegida e incorpora un **botón *toggle*** en combate para elegir en cada turno entre la **versión normal** y la **versión fusionada**.
- **Regla de Fusión Libre (Opción A — 3 combinaciones):**
  1. *Ataque + Ataque:* La habilidad Base (del lanzador) aporta elemento, potencia/escala y prefijo; la Donante (de la pareja) aporta alcance (`TargetScope`), efecto de estado secundario y sufijo. Ejemplo canónico: Rowan (*Radiant Slash* + *Orchid Mist*) → ***Radiant Mist*** (AoE `HOLY` con `POISON`); Rachel (*Orchid Mist* + *Radiant Slash*) → ***Orchid Slash*** (single-target `DARK` con `WEAKEN`).
  2. *Soporte + Soporte:* Base aporta curación/efecto principal; Donante aporta alcance (individual → grupal) y buff adicional.
  3. *Cruzada (Ataque ↔ Soporte):* Ataque + Soporte añade buff o autocura al lanzador; Soporte + Ataque imbuye efecto ofensivo/represalia o daño colateral.
- **Medidor *Astral Resonance* (`0–100`, persistente por personaje):**
  - Visible en la pantalla de estado de cada personaje y persistente fuera de combate (guardado en `SaveMemento`).
  - Usar una habilidad en versión fusionada sube el medidor (`+8`); usar la versión normal de una habilidad fusionada lo reduce a la **mitad de velocidad** (`-4`, proporción `2:1`).
  - Descansar en posadas/santuarios **no** limpia gratis el medidor (preserva la tensión del enfriamiento táctico en combate) y persiste tras caer KO.
  - **Estado *Astral Resonance* (`>= 60`):**
    - *En combate:* El personaje es siempre **súper efectivo** contra enemigos de la tribu `ASTRAL_VOID` (`1.5x` infligido, apilable hasta `2.0x` con debilidad elemental), pero también siempre **vulnerable** (`1.5x` recibido) a los ataques de dicha tribu.
    - *En exploración:* Si **al menos un miembro del grupo activo** tiene `Astral Resonance`, los enemigos no-élite de la tribu `ASTRAL_VOID` se inyectan dinámicamente en el pool de encuentros de **cualquier zona no segura**, reflejado en el Indicador de Peligro y en una atmósfera astral sutil en `HD2DRenderer`.

### 3. Enfoque de Combate y Exploración
- **Combate 100% táctico por turnos (Enfoque 1):** *Astral Weaving + Astral Resonance* como único protagonista, amplificado por *Tag-Swap* de la reserva, química de estados, tribus visibles e indicador de intención/amenaza.
- **Exploración Clásico SNES Perfeccionado (Opción A):** Encuentros aleatorios en zonas no seguras + Indicador de Peligro con señal astral + auto-victoria contra enemigos muy inferiores + cofres y secretos persistentes.

---

## Parte 1 — Investigación de Éxitos Comerciales del Género

El mercado de JRPGs por turnos de corte retro / HD-2D (2022–2026) demuestra que los jugadores premian **estética cuidada + combate con un giro táctico claro + respeto absoluto al tiempo del jugador**.

### Comparativa de Referentes Comerciales

| Juego (Año) | Escala / Equipo | Rendimiento Comercial | Gancho Principal (*Core Hook*) | Lección directa para *Rise of Aethelgard* |
| :--- | :--- | :--- | :--- | :--- |
| **Octopath Traveler I & II** (2018 / 2023) | AA (Square Enix / Acquire) | **+7M copias** en la serie | Estética **HD-2D**, sistema **Break & Boost**, *Path Actions*, Ciclo Día/Noche, *Travel Banter* | La estética HD-2D atrae en capturas, pero la retención viene de explotar debilidades con *feedback* explosivo y dar vida al elenco entre misiones. |
| **Sea of Stars** (2023) | Indie estudio (Sabotage) | **250k** en semana 1; **+4M jugadores** globales (~500k+ en Steam) | **Golpes/bloqueos temporizados**, **Lock Breaking**, *Live Mana*, **Dual Techs**, 0 encuentros aleatorios, minijuego *Wheels* | Un combate clásico se vuelve inolvidable si el jugador puede **interrumpir ataques enemigos con estrategia elemental** y combinar personajes en técnicas conjuntas. |
| **Chained Echoes** (2022) | **Solo-dev** (Matthias Linda) | **Cientos de miles** en Steam + Game Pass + DLC *Ashes of Elrant* | **Barra Overdrive**, **curación total tras cada combate**, reintento instantáneo, **Reward Board**, *Tag-Swap* en combate, base de clan | Un solo desarrollador puede competir con estudios AA si **elimina el grindeo y el tedio**: cada combate es un puzle táctico y nunca se castiga el tiempo del jugador. |
| **Dragon Quest III HD-2D** (2024) | AA (Square Enix) | **+2M copias** rápido (+4M trilogía Erdrick HD-2D) | Fidelidad clásica + **velocidad 2x/3x**, auto-combate táctico, *Zoom* desde interiores, modo fácil *Dracky*, marcadores opcionales | Incluso el público más purista aplaude acelerar combates rutinarios, autoguardado constante y dificultad accesible. |
| **Clair Obscur: Expedition 33** (2025) | Indie/AA (Sandfall) | **+8M copias** globales | Turnos con **parry/esquiva reactiva**, sistema **Pictos/Lumina** (aprender pasivas del equipo), presentación cinematográfica | El *game feel* (cámara, impacto, sonido, *hitstop*) y convertir el equipo en **pasivas permanentes aprendibles** elevan enormemente el enganche. |
| **Metaphor: ReFantazio** (2024) | AAA (Atlus) | **1M en 24h**, **+2M copias** | **Press Turn** (debilidad = turno extra), **derrotar enemigos débiles en el overworld sin entrar a combate**, vínculos (*Bonds*) | Nada mejora más el ritmo de un RPG largo que **evitar entrar en batallas triviales** contra enemigos de nivel inferior. |
| **Cassette Beasts** (2023) | Indie (Bytten Studio) | **+1,1M copias** | **Química elemental** (reacciones entre estados y elementos), fusiones y vínculos de compañero | Las sinergias entre estados (`BURN`, `BLEED`, `POISON`, `FROST`) multiplican la profundidad táctica sin añadir complejidad de UI. |
| **Crystal Project** (2022) | **Solo-dev** (Andrew Willman) | **+125k copias** en Steam (91% Positivas) | **Timeline exacta de turnos**, **Threat/Aggro visible**, sistema de subclases y jefes-puzle | Hacer visible **a quién atacará el enemigo y por qué** convierte al tanque/soporte en roles apasionantes. |
| **Ara Fell / Rise of the Third Power / Bug Fables** | Micro-indies | Éxitos sostenidos de culto y muy rentables en Steam | Diálogos ágiles con química de grupo, **crafteo de mejoras** en lugar de loot basura, **Bestiario/Spy**, cero relleno | Un guion ágil con *banter* carismático y una campaña compacta (~10–20h bien medidas) generan reseñas extremadamente positivas. |

### 4 Pilares de Éxito en Postmortems de JRPGs Indie en Steam
1. **Respeto al tiempo del jugador:** Las quejas que más hunden a JRPGs indie en Steam son encuentros aleatorios agobiantes, animaciones lentas sin acelerador, picos de dificultad que obligan a grindear y perder progreso tras morir contra un jefe.
2. **Steam Deck y Mando como ciudadanos de primera clase:** Gran parte del público juega en portátil/mando; exigen glifos dinámicos (Xbox/PS/Switch/Teclado), menús con *wrap-around* y texto legible en 720p/800p.
3. **Demo *"Vertical Slice"*:** En *Steam Next Fest*, las demos con 30 minutos de texto sin combate pierden conversión; las que muestran combate táctico, progresión y un jefe en los primeros 15–20 minutos multiplican las wishlists.
4. **Localización (`i18n`) temprana:** Más del 60% del tráfico de Steam no juega en inglés; externalizar texto desde el principio permite lanzar en **EN + ES** y escalar luego a otros idiomas sin reescribir código.

---

## Parte 2 — Diagnóstico `v1.x` vs. Brechas para `v2.0`

### Lo que `v1.x` ya tiene resuelto
- **Campaña y contenido:** 5 Actos (~10h, 22 Main Quests + 14 Sidequests + Superboss `echo_of_the_first_star`), 63 mapas, 10 personajes jugables con sprites, portraits, poses y VFX propios (`skill_vfx.py`).
- **Combate táctico base (`RoundCombat`):** Orden de turno visible (`get_turn_order_preview`), debilidades/resistencias persistentes, jefes con Fase 2 (`<50% HP`), ataques telegrafiados interrumpibles con `STUN`, 11 `StatusType`, equipo con pasivas/inmunidades/*on-hit*, y 60% de EXP compartida a la reserva.
- **Sistemas y QoL actuales:** Fast Travel (`[T]`), Minimapa (`[Tab]`), tiendas por tramos + *Sell All Junk*, `SaveManager` con autoguardado (slot 0), y `GamepadManager` base en `input_handler.py`.

### Las 5 Brechas frente a los Éxitos Comerciales
1. **Falta un "gancho distintivo" de combate propio** vendible en una frase *(resuelto en diseño con `V2-CORE`: Astral Weaving + Astral Resonance)*.
2. **Exploración con encuentros aleatorios por pasos** (`EncounterSystem.record_movement`), que necesita mitigación moderna sin perder el pulso clásico *(resuelto con `V2-09` Opción A)*.
3. **Infrautilización del elenco de 10 personajes** en combate y narrativa intermedia *(resuelto con `V2-CORE-2`, `V2-04` y `V2-13`)*.
4. **Progresión paralela limitada:** `ItemType.MATERIAL` solo sirve para vender como chatarra *(resuelto con `V2-17` Forja/Runas)*.
5. **Pulido comercial y QoL moderno:** Velocidad 2x, *Retry Battle*, dificultad, *game feel*, ajustes, glifos dinámicos e `i18n`.

---

## Parte 3 — Catálogo Curado `v2.0` (`V2-CORE` y `V2-01` a `V2-36`)

### `V2-CORE` — Firma Propia de Aethelgard (`✅ Aprobada v2.0 — Prioridad Máxima`)

#### `V2-CORE-1` — Tribus de Enemigos (`EnemyTribe`)
- **Estado:** `✅ Aprobada v2.0`
- **Adaptación:** Añadir `EnemyTribe` (`ASTRAL_VOID`, `BLIGHT`, `HUMAN`, `BEAST`, `CONSTRUCT`) en `src/data/enemies.py` y mostrarla en combate y Bestiario. Es la base estructural de *Astral Resonance*.
- **Impacto:** Crítico | **Esfuerzo:** Bajo

#### `V2-CORE-2` — Sistema *Astral Weaving* (Vínculo Exclusivo 1-a-1 y Fusión Libre)
- **Estado:** `✅ Aprobada v2.0`
- **Adaptación:** Al completar el árbol base (`~Lv 12–13`), dos personajes pueden sellar un vínculo exclusivo 1-a-1 por partida. Por `5 SP`, fusionan habilidades bajo la **Opción A** (Ataque+Ataque, Soporte+Soporte, Cruzada Ataque↔Soporte), sustituyendo la ranura original y añadiendo un **toggle normal/fusionada** en combate.
- **Impacto:** Crítico | **Esfuerzo:** Medio–Alto

#### `V2-CORE-3` — Sistema *Astral Resonance* (Combate ↔ Mundo)
- **Estado:** `✅ Aprobada v2.0`
- **Adaptación:** Medidor persistente `0–100` por personaje (sube con fusionadas, baja a mitad de ritmo `2:1` con la versión normal de una habilidad fusionada; posadas no lo limpian gratis). A partir de `>= 60`: cañón de cristal contra `ASTRAL_VOID` (súper efectivo y vulnerable) e inyección de enemigos no-élite `ASTRAL_VOID` en cualquier zona no segura si hay al menos un miembro activo resonante, con atmósfera astral en `HD2DRenderer`.
- **Impacto:** Crítico | **Esfuerzo:** Medio

---

### A. Combate Complementario

- **`V2-01` — Sistema de Ruptura / *Astral Break*:** `🔄 Reemplazada por V2-CORE` *(evita competir con Astral Weaving)*.
- **`V2-02` — Técnicas Duales genéricas (*Bond Combos*):** `🔄 Absorbida por V2-CORE-2` *(la sinergia entre parejas se expresa vía Astral Weaving)*.
- **`V2-03` — Medidor Táctico (*Marea Etérica / Overdrive*):** `🔄 Reemplazada por V2-CORE-3` *(Astral Resonance ya cumple el rol de medidor táctico)*.
- **`V2-04` — Relevo Táctico en Combate (*Tag-Swap* con la Reserva):** `✅ Aprobada v2.0` — Cambiar un miembro activo por uno de `party.reserve_members` en mitad del combate; clave para retirar a un personaje saturado de *Astral Resonance* o meter una pareja vinculada. (**Impacto:** Muy Alto | **Esfuerzo:** Bajo–Medio)
- **`V2-05` — Química Elemental y Reacciones de Estados:** `✅ Aprobada v2.0` — Encadenar los 11 `StatusType` y 7 `AbilityElement` (`BURN+EARTH`, `POISON+BLEED`, `FROST+VULNERABLE`, `HOLY` sobre debuff) para multiplicar combos de habilidades fusionadas. (**Impacto:** Alto | **Esfuerzo:** Bajo)
- **`V2-06` — Golpes y Bloqueos Temporizados (*Timed Hits / QTEs*):** `❌ Descartada` *(combate 100% táctico puro, sin QTEs)*.
- **`V2-07` — Indicador de Intención y Amenaza (*Threat / Aggro*):** `✅ Aprobada v2.0` — Icono de intención enemiga y *Taunt/Aggro* para tanques (Rowan, Goran), vital cuando un aliado está vulnerable por *Astral Resonance*. (**Impacto:** Medio–Alto | **Esfuerzo:** Bajo–Medio)
- **`V2-08` — Habilidades Definitivas (*Overburst*):** `🔄 Reemplazada por V2-CORE-2`.

---

### B. Exploración Clásica Perfeccionada

- **`V2-09` — Mitigación de Encuentros Aleatorios (Opción A):** `✅ Aprobada v2.0 (Adaptada)` — Mantener encuentros aleatorios de `EncounterSystem` añadiendo **Indicador de Peligro** en HUD (se tiñe de violeta cuando hay *Astral Resonance* activa) y **auto-victoria** frente a enemigos muy inferiores en nivel. (**Impacto:** Muy Alto | **Esfuerzo:** Bajo–Medio)
- **`V2-10` — Cofres del Tesoro, Recolección y Secretos Persistentes:** `✅ Aprobada v2.0` — Cofres persistentes en `SaveMemento` y senderos ocultos en los 63 mapas. (**Impacto:** Alto | **Esfuerzo:** Bajo–Medio)
- **`V2-11` — Habilidades de Campo Sin Bloqueos:** `❌ Descartada` *(fuera de alcance v2.0)*.
- **`V2-12` — Ciclo Día / Noche y Clima Dinámico:** `❌ Descartada` *(fuera de alcance v2.0)*.

---

### C. Narrativa, Vínculos y Vida del Elenco

- **`V2-13` — Charlas de Campamento / Viaje (*Travel Banter / Skits*):** `✅ Aprobada v2.0` — Micro-escenas opcionales tras jefes, en posadas y escena especial al sellar cada **Vínculo de Fusión** 1-a-1. (**Impacto:** Muy Alto | **Esfuerzo:** Bajo)
- **`V2-14` — Sistema de Vínculos (*Bond Ranks 1–3*):** `🔄 Absorbida por V2-CORE-2 + V2-13`.
- **`V2-15` — Códice del Reino (Bestiario con Tribus + Lore + *"Anteriormente..."*):** `✅ Aprobada v2.0` — Pestaña **Codex** en *Camp Journal* con tribus, debilidades descubiertas y resumen al cargar partida. (**Impacto:** Alto | **Esfuerzo:** Bajo–Medio)
- **`V2-16` — Decisiones Morales con Eco en Acto V y Epílogo Dinámico:** `✅ Aprobada v2.0` — Que las decisiones y las parejas vinculadas en la partida tengan eco en el Epílogo. (**Impacto:** Medio–Alto | **Esfuerzo:** Bajo–Medio)

---

### D. Progresión, Crafteo y *Buildcraft*

- **`V2-17` — Forja de Mejoras y Engarce de Runas:** `✅ Aprobada v2.0` — Dar propósito real a `ItemType.MATERIAL` en herreros para mejorar equipo (`+1` a `+3`) y engarzar Runas. (**Impacto:** Alto | **Esfuerzo:** Medio)
- **`V2-18` — Alquimia Herborista y Cocina de Posada:** `⏸️ Opcional` — Evaluar al final del desarrollo si aporta valor real sin añadir relleno. (**Impacto:** Medio | **Esfuerzo:** Bajo–Medio)
- **`V2-19` — Tablero de Recompensas (*Reward Board*):** `❌ Descartada` *(evita dispersar el foco)*.
- **`V2-20` — *Respec* de Árbol Base:** `✅ Aprobada v2.0 (Parcial)` — Permitir reiniciar nodos del árbol base en posadas manteniendo la exclusividad del vínculo 1-a-1 de *Astral Weaving*. (**Impacto:** Alto | **Esfuerzo:** Bajo)

---

### E. Calidad de Vida (QoL), Accesibilidad y Respeto al Tiempo

- **`V2-21` — Velocidad de Combate (`1x`/`2x`), Memoria de Cursor y Auto-Combate:** `✅ Aprobada v2.0` — Acelerador `[R]` en `CombatView` y auto-combate inteligente para encuentros menores. (**Impacto:** Muy Alto | **Esfuerzo:** Bajo)
- **`V2-22` — Reintento Instantáneo en Derrota (*Retry* / *Re-equip & Retry*):** `✅ Aprobada v2.0` — Reintentar combate o reorganizar equipo tras `CombatPhase.DEFEAT` sin volver al título. (**Impacto:** Crítico | **Esfuerzo:** Bajo)
- **`V2-23` — Curación Cómoda Post-Combate (*Heal All*):** `✅ Aprobada v2.0` — Botón de 1 tecla para curar al grupo en exploración/menú. (**Impacto:** Alto | **Esfuerzo:** Bajo)
- **`V2-24` — Niveles de Dificultad (Historia / Clásico / Táctico):** `✅ Aprobada v2.0` — 3 presets claros cambiables desde Ajustes. (**Impacto:** Alto | **Esfuerzo:** Bajo)
- **`V2-25` — Mando Profesional, Glifos Dinámicos y Steam Deck:** `✅ Aprobada v2.0` — Evolucionar `GamepadManager` con detección de dispositivo, remapeo y *wrap-around*. (**Impacto:** Crítico | **Esfuerzo:** Bajo–Medio)
- **`V2-26` — Menú de Ajustes Completo y Accesibilidad:** `✅ Aprobada v2.0` — Volúmenes separados (Master/Música/SFX/Voces), velocidad de texto, salto de diálogos vistos y opciones visuales. (**Impacto:** Alto | **Esfuerzo:** Bajo–Medio)

---

### F. Contenido Secundario y *Endgame* de Cartucho Completo

- **`V2-27` — Minijuego de Taberna:** `❌ Descartada` *(fuera de alcance v2.0)*.
- **`V2-28` — Arena de Combate / *Boss Rush* y Contratos de Caza:** `✅ Aprobada v2.0` — Contratos de caza y *Boss Rush* en Acto V para exprimir las habilidades fusionadas junto a `echo_of_the_first_star`. (**Impacto:** Medio–Alto | **Esfuerzo:** Medio)
- **`V2-29` — Reconstrucción de Base:** `❌ Descartada` *(fuera de alcance v2.0)*.
- **`V2-30` — *New Game+* (NG+):** `✅ Aprobada v2.0` — Rejugar tras el Acto V probando nuevas parejas exclusivas de *Astral Weaving* con enemigos escalados. (**Impacto:** Alto | **Esfuerzo:** Bajo–Medio)

---

### G. *Game Feel* ("Juice") y Presentación HD-2D

- **`V2-31` — Pulido Cinético de Combate (*Juice*):** `✅ Aprobada v2.0` — *Hitstop*, *screen shake*, *white hit-flash*, números parabólicos y cámara en Fase 2. (**Impacto:** Muy Alto | **Esfuerzo:** Bajo–Medio)
- **`V2-32` — Retratos Expresivos y Tarjetas de Jefes:** `✅ Aprobada v2.0` — Variantes emocionales y banda cinematográfica de entrada en jefes de acto. (**Impacto:** Alto | **Esfuerzo:** Medio)
- **`V2-33` — Capa de Audio Reactivo y SFX Táctiles:** `✅ Aprobada v2.0` — SFX diferenciados de UI, impactos por elemento y tonos de diálogo. (**Impacto:** Muy Alto | **Esfuerzo:** Bajo–Medio)

---

### H. Preparación Comercial y Distribución

- **`V2-34` — Sistema de Internacionalización (`i18n` EN / ES):** `✅ Aprobada v2.0` — Externalización de textos a JSON. (**Impacto:** Muy Alto | **Esfuerzo:** Medio)
- **`V2-35` — Logros Integrados (*Achievements*):** `✅ Aprobada v2.0` — `AchievementManager` sobre `EventBus`. (**Impacto:** Medio–Alto | **Esfuerzo:** Bajo)
- **`V2-36` — Demo Comercial *"Vertical Slice"* (Acto I):** `✅ Aprobada v2.0` — Modo `DEMO_BUILD` con transferencia de guardado. (**Impacto:** Crítico | **Esfuerzo:** Bajo)

---

## Parte 4 — Hoja de Ruta `v2.0` Curada por Olas

| Ola | Enfoque | Funcionalidades incluidas |
| :--- | :--- | :--- |
| **Ola 1** | *Fundaciones, Estándar Moderno y Game Feel* | `V2-34a` (`i18n` Paso A + `SaveMemento v2`), `V2-22` (Retry Battle), `V2-21` (Velocidad 2x + Auto), `V2-26` (Ajustes), `V2-24` (Dificultad), `V2-31` (Juice combate), `V2-33` (SFX táctiles), `V2-25` (Glifos mando + Deck), `V2-23` (Heal All), `V2-20` (Respec) |
| **Ola 2** | *Identidad Propia (Astral Weaving & Resonance)* | `V2-CORE-1` (Tribus), `V2-CORE-2` (Astral Weaving), `V2-CORE-3` (Astral Resonance), `V2-04` (Tag-Swap), `V2-05` (Química elemental), `V2-07` (Intención/Aggro), `V2-09` (Indicador Peligro + Auto-victoria), `V2-10` (Cofres), `V2-17` (Forja/Runas) |
| **Ola 3** | *Narrativa y Endgame de Cartucho Completo* | `V2-13` (Travel Banter + escenas de vínculo), `V2-15` (Códice/Bestiario), `V2-16` (Epílogo dinámico), `V2-32` (Retratos/Tarjetas jefes), `V2-28` (Caza/Boss Rush), `V2-30` (New Game+) *(+ evaluación opcional de `V2-18` Alquimia/Cocina)* |
| **Ola 4** | *Pulido Comercial de Lanzamiento* | `V2-34b` (`i18n` Paso B migración EN/ES), `V2-35` (Logros), `V2-36` (Demo Acto I) |
