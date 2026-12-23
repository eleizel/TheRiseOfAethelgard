# Prompts de Generación de Mapas Pendientes (Actos II–V + Hubs + Sidequests)

Cada bloque sigue exactamente la plantilla solicitada y combina la dirección de arte de [QUEST_ROADMAP.md](file:///C:/Users/Sergio/PycharmProjects/TheRiseOfAethelgard/docs/QUEST_ROADMAP.md) / [SIDEQUEST_ROADMAP.md](file:///C:/Users/Sergio/PycharmProjects/TheRiseOfAethelgard/docs/SIDEQUEST_ROADMAP.md) con las dimensiones, atmósfera, transiciones y props reales de cada `map.json`.

> [!NOTE]
> - **Total de prompts incluidos:** **52** (**39** de la ruta principal en Actos II–V + **6** tiendas/armerías de hubs + **7** mapas de Sidequests).
> - Los props marcados como *(sprite/NPC/jefe aparte — no dibujar fijo en el fondo)* corresponden a entidades interactivas que el motor renderiza encima del mapa.

---

## ACTO II — La Terraformación Oculta (10 mapas MQ + 2 opcionales)

> `amberfell_town` (Mapa 2.1) ya cuenta con arte final y se omite.

### Mapa 2.2 — `amberfell_inn_interior` (Posada El Ciervo Dorado — MQ4)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.2: amberfell_inn_interior (Posada El Ciervo Dorado)
- Tipo: Interior / Safe Zone (descanso, gestión de party y rumores).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Taberna acogedora de frontera en madera noble y piedra cálida, con trofeos de caza (cornamentas de ciervo) en las paredes, barra de madera al norte, hogar/chimenea encendido, mesas con velas y escalera al piso superior. Salida centrada al sur hacia amberfell_town.
- Atmósfera: ambient_light: [205, 175, 140] (luz cálida de interior), ambient_particles: "dust", luces de velas y barra [255, 195, 115].
- Props (`assets/sprites/props/`):
  - tavern_bar_counter: Barra de taberna con barriles, jarras y farol (norte, centro).
  - mounted_antlers_wall: Trofeo de caza (cornamenta) sobre la pared/chimenea.
  - Nota: Greta, Toren y Goran son sprites de NPC aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.3 — `greywood_mire_west` (Linde de la Espesura Gris — MQ5)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.3: greywood_mire_west (Linde de la Espesura Gris)
- Tipo: Zona de exploración y combate (Sala 1 de 2).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Bosque húmedo y pantanoso con pasarelas de tablones podridos sobre aguas verdosas/violáceas, árboles retorcidos con savia gris-violeta, hongos bioluminiscentes pálidos y sendero que entra por el norte (desde amberfell_town) y gira hacia el este (hacia greywood_spore_hollow).
- Atmósfera: ambient_light: [115, 130, 145] (niebla fría verde-azulada), ambient_particles: "spores", luces tenues cyan/verde-menta [120, 220, 190] en setas pantanosas.
- Props (`assets/sprites/props/`):
  - hunter_snare_prop: Trampa de caza rota con rastro de huellas en el cruce central.
  - bioluminescent_mushroom_cluster: Racimo de setas pantanosas brillantes al noreste del camino.
  - mire_lantern_post: Poste inclinado con farol tenue junto a la pasarela.
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.4 — `greywood_spore_hollow` (Claro de la Siembra — MQ5)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.4: greywood_spore_hollow (Claro de la Siembra)
- Tipo: Zona de exploración, rescate y Jefe (Sala 2 de 2).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Claro circular pantanoso rodeado de aguas estancadas y raíces corrompidas; entrada desde el oeste (greywood_mire_west) hacia una explanada al centro-este presidida por una colosal Torre de Siembra orgánica y jaulas de lianas donde están atrapados los cazadores.
- Atmósfera: ambient_light: [100, 95, 140] (crepúsculo violeta), ambient_particles: "spores", luz magenta/violeta [190, 90, 230] emanando de la torre.
- Props (`assets/sprites/props/`):
  - seeding_spore_spire: Torre orgánica pulsante de raíces entrelazadas expulsando esporas violetas (centro-este, x=760, y=190).
  - vine_cage_prisoners: Jaula/capullo de lianas con suministros de cazadores al sureste de la torre (x=890, y=320).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.5 — `lyceum_courtyard` (Atrio del Lyceum — MQ6)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.5: lyceum_courtyard (Atrio del Lyceum)
- Tipo: Hub Académico / Safe Zone.
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Plaza monumental en cruz de mármol blanco y azul celeste, estanques o parterres simétricos en las esquinas, fachada de la Gran Biblioteca al norte con escalinata sellada hacia lyceum_sealed_wing, camino sur hacia amberfell_town, salida oeste hacia thaddeus_workshop_ruins y salida este hacia whitebridge_hamlet.
- Atmósfera: ambient_light: [215, 225, 245] (luz diurna académica limpia y fría), ambient_particles: "dust", destellos azul arcano [110, 185, 255].
- Props (`assets/sprites/props/`):
  - arcane_obelisk: Obelisco de mármol con cristal azul flotante (x=480, y=210).
  - sealed_archive_door: Puerta monumental del Archivo con sello rúnico al norte (x=608, y=46).
  - lyceum_psalter_stand: Atril de piedra académico en la zona centro-este (x=760, y=295).
  - Nota: Dean Vespera y Thaddeus son sprites de NPC aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.6 — `lyceum_sealed_wing` (Ala Sellada del Archivo — MQ6)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.6: lyceum_sealed_wing (Ala Sellada del Archivo)
- Tipo: Mazmorra Sala 1 de 2 (Combates + puzle de 3 atriles rúnicos).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Galerías de biblioteca antigua en penumbra en forma de cruz, alfombras rojas raídas sobre suelo de piedra pulida, altas estanterías de caoba llenas de tomos cubriendo las cuatro esquinas, libros esparcidos y acceso sur desde lyceum_courtyard hacia la puerta norte de lyceum_observatory_vault.
- Atmósfera: ambient_light: [120, 115, 160] (penumbra arcana), ambient_particles: "dust", luces azul celeste [110, 185, 255] en los atriles.
- Props (`assets/sprites/props/`):
  - arcane_lectern (×3): Tres atriles rúnicos interactivos situados al oeste (x=210, y=315), centro-norte (x=624, y=240) y este (x=1040, y=315).
  - tall_bookshelf: Estanterías altas de libros antiguos integradas en los cuadrantes bloqueados.
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.7 — `lyceum_observatory_vault` (Bóveda del Observatorio — MQ6)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.7: lyceum_observatory_vault (Bóveda del Observatorio)
- Tipo: Mazmorra Sala 2 de 2 (Cámara del Jefe + Revelación de Terraformación).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Cámara abovedada circular/central delimitada por abismo estelar a izquierda y derecha; suelo de mármol oscuro grabado con constelaciones doradas y anillos arcanos, bóveda abierta o ventanales mostrando un cielo violeta del Astral Void y entrada desde el sur (lyceum_sealed_wing).
- Atmósfera: ambient_light: [95, 90, 145] (penumbra cósmica), ambient_particles: "spores", luz violeta arcana [175, 120, 255] desde el centro.
- Props (`assets/sprites/props/`):
  - astral_orrery_centerpiece: Enorme planetario/astrolabio mecánico-arcano central proyectando líneas estelares (x=576, y=250).
  - forbidden_scroll_pedestal: Pedestal de piedra al norte con el códice de terraformación (x=624, y=150).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.8 — `whitebridge_hamlet` (Aldea de Piedra Blanca — MQ7)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.8: whitebridge_hamlet (Aldea de Piedra Blanca)
- Tipo: Zona Urbana Hostil (Encuentros activos + Jefe Inquisidor Solarius).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Aldea de casas de piedra pálida y puente de piedra atravesando de oeste (desde lyceum_courtyard) a este (hacia wellspring_sanctum_entry) sobre un lecho fluvial seco cubierto de raíces grises; varias casas arden con humo denso al norte y al sur, con estandartes del Sol Negro/Dorado clavados en la plaza.
- Atmósfera: ambient_light: [185, 130, 115] (cielo ceniciento con resplandor de incendio), ambient_particles: "dust" (cenizas), luz de fuego [255, 120, 50].
- Props (`assets/sprites/props/`):
  - burning_barricade: Restos y barricada en llamas en el lado centro-oeste (x=540, y=250).
  - prelate_inquisition_banner: Estandartes clericales del Alto Prelado en la plaza.
  - Nota: El Inquisidor Solarius y el aldeano superviviente son sprites aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.9 — `wellspring_sanctum_entry` (Vestíbulo del Manantial del Este — MQ8)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.9: wellspring_sanctum_entry (Vestíbulo del Manantial del Este)
- Tipo: Mazmorra Sala 1 de 3 (Puzle de 2 pedestales + combates).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Templo antiguo Sunwarden semienterrado en roca viva; corredor en cruz con entrada al oeste (desde whitebridge_hamlet), salida al este (hacia wellspring_catacombs) y alcobas norte y sur; columnas solares doradas partidas por vetas cristalinas púrpuras que brotan de las paredes.
- Atmósfera: ambient_light: [130, 120, 165], ambient_particles: "spores", brillo púrpura astral [180, 90, 255].
- Props (`assets/sprites/props/`):
  - sun_seal_pedestal (×2): Dos pedestales Sunwarden en las alcobas norte (x=624, y=175) y sur (x=624, y=495).
  - astral_crystal_pillar: Pilares cristalinos violetas incrustados en las esquinas de roca.
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.10 — `wellspring_catacombs` (Galerías del Éter — MQ8)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.10: wellspring_catacombs (Galerías del Éter)
- Tipo: Mazmorra Sala 2 de 3 (Recorrido abisal con élites y criaturas del Astral Void).
- Dimensiones y Pantallas: 1280×1080 (2×3 pantallas).
- Dirección de Arte: Pasadizo largo de piedra antigua suspendido horizontalmente de oeste (wellspring_sanctum_entry) a este (east_wellspring_altar) sobre un inmenso abismo subterráneo al norte y al sur donde el agua/éter refleja estrellas, constelaciones y nebulosas violetas; arcos de raíces oscuras luminosas flanquean el puente.
- Atmósfera: ambient_light: [85, 75, 135] (oscuridad estelar), ambient_particles: "spores", luminiscencia violeta [180, 100, 255].
- Props (`assets/sprites/props/`):
  - starlight_puddle: Charco de éter en el centro de la pasarela que refleja constelaciones (x=600, y=510).
  - blighted_root_arch: Arcos naturales de raíces oscuras y cristales bordeando el puente.
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 2.11 — `east_wellspring_altar` (Altar del Segundo Manantial — MQ8)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 2.11: east_wellspring_altar (Altar del Segundo Manantial)
- Tipo: Mazmorra Sala 3 de 3 (Arena del Jefe Final de Acto II — Rift Warden).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Gran santuario circular subterráneo conectado al oeste con wellspring_catacombs y al este con la salida hacia broken_light_priory; suelo de piedra ceremonial agrietada rodeado de acantilados al norte y al sur, con un estanque central sagrado corrompido y energía astral concentrada.
- Atmósfera: ambient_light: [105, 80, 155], ambient_particles: "spores", luz intensa violeta/magenta [200, 110, 255].
- Props (`assets/sprites/props/`):
  - corrupted_wellspring_basin: Gran pozo sagrado corrompido echando vapor astral violeta en el centro (x=560, y=290).
  - astral_rift_tear: Desgarro vertical luminoso flotando en el lado este del altar (x=760, y=250).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

#### Interiores opcionales del Hub de Amberfell (MQ4)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa Hub II-A: shop_interior_amberfell (Puesto de Suministros de Amberfell)
- Tipo: Interior / Safe Zone (Tienda de provisiones y pieles).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Interior acogedor de almacén fronterizo de piedra caliza y vigas de madera; mostrador central al norte con balanzas, pociones, fardos de pieles y cajas de viaje, estanterías laterales y puerta centrada al sur hacia amberfell_town.
- Atmósfera: ambient_light: [225, 212, 196], ambient_particles: "dust", farol cálido sobre el mostrador [255, 200, 115].
- Props (`assets/sprites/props/`): Ninguno independiente en map.json (mobiliario integrado en el fondo; el mercader es sprite de NPC aparte).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa Hub II-B: armory_interior_amberfell (Forja Fronteriza de Amberfell)
- Tipo: Interior / Safe Zone (Armería y herrería).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Herrería fronteriza de piedra y madera robusta con fragua encendida, yunque, armeros de espadas/escudos y mostrador al norte; puerta centrada al sur hacia amberfell_town.
- Atmósfera: ambient_light: [225, 212, 196], ambient_particles: "dust", resplandor cálido de fragua y farol [255, 200, 115].
- Props (`assets/sprites/props/`): Ninguno independiente en map.json (fragua, yunque y mostrador integrados en el fondo; el herrero es sprite de NPC aparte).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

---

## ACTO III — El Linaje y la Fe Rota (10 mapas MQ + 2 opcionales)

### Mapa 3.1 — `broken_light_priory` (Priorato de la Luz Rota — MQ9)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.1: broken_light_priory (Priorato de la Luz Rota)
- Tipo: Hub Monástico / Safe Zone.
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Claustro de piedra caliza dorada desgastada por el viento de montaña, patio en cruz con jardín de hierbas medicinales, fachada de la capilla al norte (priory_chapel_interior), acceso al oeste (desde east_wellspring_altar), camino al sur (hacia lindenbrook_village) y sendero este (hacia highwatch_base_stair), además de puertas laterales de servicio en el patio para armería y dispensario. En el horizonte superior se insinúa una tenue aurora violeta.
- Atmósfera: ambient_light: [200, 190, 210] (luz fría y melancólica de montaña), ambient_particles: "dust".
- Props (`assets/sprites/props/`):
  - priory_sundial_statue: Estatua solar agrietada en el centro-norte del claustro (x=495, y=205).
  - refugee_supply_tent: Carpa de refugiados con cajas de hierbas en el cuadrante sureste (x=740, y=445).
  - herb_planter_bed: Bancales de hierbas medicinales junto a los muros del claustro.
  - Nota: Sister Valora (x=490, y=320) es sprite de NPC aparte (no dibujarla en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.2 — `priory_chapel_interior` (Capilla de la Luz Rota — MQ9)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.2: priory_chapel_interior (Capilla de la Luz Rota)
- Tipo: Interior / Safe Zone (enfermería y acceso a catacumbas).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Capilla austera de piedra antigua reconvertida en enfermería; bancos apartados, puerta sur hacia broken_light_priory y arco/trampilla centrada al norte que desciende hacia priory_catacombs_upper.
- Atmósfera: ambient_light: [185, 175, 180], ambient_particles: "dust", velas cálidas [255, 200, 125] junto al altar.
- Props (`assets/sprites/props/`):
  - sunwarden_altar_dim: Altar solar de mármol apagado al noroeste (x=145, y=70).
  - infirmary_cots: Camastros de enfermería con sábanas y vendajes al este (x=430, y=150).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.3 — `priory_catacombs_upper` (Catacumbas del Juramento — MQ10)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.3: priory_catacombs_upper (Catacumbas del Juramento)
- Tipo: Mazmorra Sala 1 de 2 (Combates + puzle de 2 incensarios).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Criptas eclesiásticas en cruz con arcos góticos bajos, osarios y nichos en las paredes de piedra oscura y musgo húmedo; escalera sur desde priory_chapel_interior y portón sellado al norte hacia priory_reliquary_sanctum.
- Atmósfera: ambient_light: [110, 105, 145], ambient_particles: "dust", llamas violetas anómalas [190, 110, 255] en los incensarios.
- Props (`assets/sprites/props/`):
  - corrupted_censer_brazier (×2): Dos incensarios litúrgicos en los brazos oeste (x=230, y=320) y este (x=1015, y=320).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.4 — `priory_reliquary_sanctum` (Sagrario de las Crónicas — MQ10)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.4: priory_reliquary_sanctum (Sagrario de las Crónicas)
- Tipo: Mazmorra Sala 2 de 2 (Cámara del Jefe Crimson Gargoyle + Lore del Linaje).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Sala sagrada octogonal de piedra clara y oro antiguo con entrada por el sur desde priory_catacombs_upper; muros antiguos con relieves solares y estandartes históricos de los primeros Sunwardens.
- Atmósfera: ambient_light: [130, 120, 165], ambient_particles: "dust", aura dorada cálida [255, 220, 130] sobre el pedestal central.
- Props (`assets/sprites/props/`):
  - sunwarden_oath_mural: Gran mural tallado del Primer Rey Sunwarden y su guardia en el muro norte (x=576, y=130).
  - solar_reliquary_pedestal: Pedestal dorado en el centro-norte sosteniendo el Tomo de la Vigilia Solar (x=616, y=260).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.5 — `lindenbrook_village` (Aldea de Lindenbrook — MQ11)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.5: lindenbrook_village (Aldea de Lindenbrook)
- Tipo: Aldea Pastoral / Safe Zone (Contraste emocional sereno).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Aldea verde y apacible junto a un arroyo azul claro con campos de flores amarillas, entrada al norte desde el Priorato (que conecta luego a broken_light_priory_siege), camino al oeste hacia highroad_waystation_inn, una humilde cabaña de piedra y techo de paja al noreste (puerta en x=920, y=210 hacia rowan_mother_cottage) y una colina tranquila al oeste.
- Atmósfera: ambient_light: [230, 215, 190] (tarde dorada cálida), ambient_particles: "leaves".
- Props (`assets/sprites/props/`):
  - watermill_wheel_prop: Rueda de molino sobre el arroyo al centro-suroeste (x=380, y=440).
  - mother_grave_stone: Lápida humilde rodeada de flores silvestres en la colina oeste (x=180, y=290).
  - Nota: Marta y el tramoyista viajero son sprites de NPC aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.6 — `rowan_mother_cottage` (Cabaña de la Madre de Rowan — MQ11)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.6: rowan_mother_cottage (Cabaña de la Madre de Rowan)
- Tipo: Interior / Safe Zone (Escena íntima de revelación).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Hogar rural sencillo y polvoriento preservado en silencio, suelo de tablones desgastados, mesa humilde de madera, chimenea fría, ventana lateral por donde entra un haz de luz cálida y puerta centrada al sur hacia lindenbrook_village.
- Atmósfera: ambient_light: [190, 175, 160] (tarde nostálgica), ambient_particles: "dust".
- Props (`assets/sprites/props/`):
  - weaving_loom: Telar de madera antiguo en el lado oeste (x=140, y=90).
  - wooden_heirloom_chest: Arca familiar cerrada en el lado este (x=440, y=120).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.7 — `broken_light_priory_siege` (Priorato Bajo Asedio — MQ12)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.7: broken_light_priory_siege (Priorato Bajo Asedio)
- Tipo: Variante Hostil nocturna de broken_light_priory (Combates + Jefe High Inquisitor Malcor).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Reutiliza la arquitectura del claustro de broken_light_priory, pero de noche bajo la aurora violeta del Astral Void, con puertas selladas por barricadas rotas, llamas en el patio, suelo ennegrecido por hollín, acceso sur desde lindenbrook_village y salida este hacia highwatch_base_stair.
- Atmósfera: ambient_light: [110, 95, 145] (noche astral), ambient_particles: "spores", resplandor ígneo naranja [255, 125, 60].
- Props (`assets/sprites/props/`):
  - priory_smoke_rubble: Restos humeantes de barricada en el patio (x=500, y=435).
  - Nota: High Inquisitor Malcor (x=680, y=300) es sprite de jefe aparte (no dibujarlo en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.8 — `highwatch_base_stair` (Escalinata de Highwatch — MQ13)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.8: highwatch_base_stair (Escalinata de Highwatch)
- Tipo: Mazmorra Sala 1 de 3 (Tramo exterior montañoso con combates).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Larga escalinata y puente de piedra gris-azulada suspendida de oeste (desde broken_light_priory_siege) a este (hacia highwatch_nave) entre riscos altos y ventosos bajo un cielo nocturno dominado por la aurora violeta, con estandartes rasgados del Alto Prelado en los parapetos.
- Atmósfera: ambient_light: [105, 95, 150], ambient_particles: "spores", brillo violeta [180, 95, 255] del cristal conductor.
- Props (`assets/sprites/props/`):
  - void_conduit_spire: Obelisco/aguja conductora con cristal astral perforando el parapeto norte (x=600, y=155).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.9 — `highwatch_nave` (Nave Astral de la Aguja — MQ13)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.9: highwatch_nave (Nave Astral de la Aguja)
- Tipo: Mazmorra Sala 2 de 3 (Puzle de 2 prismas solares + élite).
- Dimensiones y Pantallas: 1280×1080 (2×3 pantallas).
- Dirección de Arte: Catedral monumental en forma de T/cruz con altísimas columnas góticas, alfombra púrpura rasgada, grandes ventanales rotos filtrando haces de luz violeta y escalinata norte hacia highwatch_spire_summit; entrada lateral desde el oeste (highwatch_base_stair).
- Atmósfera: ambient_light: [95, 85, 145], ambient_particles: "spores", luz dorada solar [255, 225, 140] en los prismas.
- Props (`assets/sprites/props/`):
  - sun_prism_pedestal (×2): Dos prismas giratorios de cristal solar en las alas oeste (x=260, y=500) y este (x=960, y=500).
  - stained_glass_debris: Cristales de colores y escombros caídos de los ventanales.
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 3.10 — `highwatch_spire_summit` (Cima de la Aguja — MQ13)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 3.10: highwatch_spire_summit (Cima de la Aguja)
- Tipo: Mazmorra Sala 3 de 3 (Arena del Jefe Final de Acto III — Alto Prelado Aldric).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Terraza circular abierta de mármol blanco y filigrana dorada en lo más alto de la torre entre nubes nocturnas, sin techo, bajo un inmenso remolino estelar violeta del Astral Void; acceso desde el sur (highwatch_nave) y bajada al este hacia capital_lower_district.
- Atmósfera: ambient_light: [115, 85, 165], ambient_particles: "spores", energía violácea [210, 120, 255].
- Props (`assets/sprites/props/`):
  - prelate_throne_altar: Altar ritual de piedra blanca y oro en la cabecera norte (x=592, y=160).
  - void_conduit_spire: Agujas conductoras rodeando el borde de la terraza.
  - Nota: El Alto Prelado Aldric (x=600, y=260) es sprite de jefe aparte (no dibujarlo en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

#### Interiores opcionales del Hub del Priorato (MQ9)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa Hub III-A: shop_interior_priory (Dispensario del Priorato)
- Tipo: Interior / Safe Zone (Tienda de consumibles y hierbas).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Pequeño dispensario monástico de piedra clara y estanterías de roble con frascos de tónicos, morteros, manojos de hierbas secas y mostrador central al norte; salida centrada al sur hacia broken_light_priory.
- Atmósfera: ambient_light: [225, 212, 196], ambient_particles: "dust", vela/farol cálido [255, 200, 115].
- Props (`assets/sprites/props/`): Ninguno independiente en map.json (mobiliario integrado en el fondo; el comerciante es sprite de NPC aparte).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa Hub III-B: armory_interior_priory (Armería de la Luz Rota)
- Tipo: Interior / Safe Zone (Armería monástica).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Sala de armas y forja improvisada de piedra antigua con brasero/fragua pequeña, estandartes Sunwarden desgastados, escudos y mazas ordenados junto al mostrador norte; salida centrada al sur hacia broken_light_priory.
- Atmósfera: ambient_light: [225, 212, 196], ambient_particles: "dust", luz cálida [255, 200, 115].
- Props (`assets/sprites/props/`): Ninguno independiente en map.json (mobiliario integrado en el fondo; el herrero es sprite de NPC aparte).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

---

## ACTO IV — La Máscara de la Regencia (10 mapas MQ + 2 opcionales)

### Mapa 4.1 — `capital_lower_district` (Distrito Bajo de la Alta Capital — MQ14)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.1: capital_lower_district (Distrito Bajo de la Alta Capital)
- Tipo: Hub de Ciudad Imperial / Safe Zone.
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Avenidas empedradas de mármol crema y dorado, arcos imperiales con colgaduras de luto real negro y oro, fachada de la taberna La Corona Quebrada al suroeste (entrada x=270, y=395), accesos a armería y botica en el lado este (x=1020), gran portón norte hacia royal_audience_hall, acceso oeste desde highwatch_spire_summit, acceso este hacia veil_tower_interior y acceso sur hacia la rejilla de capital_aqueducts_west. En el cielo nocturno superior brilla la aurora violeta.
- Atmósfera: ambient_light: [160, 150, 190] (anochecer urbano con tinte astral), ambient_particles: "dust", farolas doradas [255, 205, 130].
- Props (`assets/sprites/props/`):
  - mourning_royal_banner: Estandarte imperial con crespón negro y oro (x=510, y=210).
  - capital_street_lamp: Farola ornamentada de hierro y oro (x=740, y=210).
  - regency_proclamation_pillar: Pedestal con el edicto de Regencia junto a la taberna (x=280, y=355).
  - aqueduct_grate_locked: Rejilla metálica de acceso subterráneo al sur (x=608, y=610).
  - solar_lantern_post (×3): Tres faroles de ronda distribuidos en el bulevar central (x=360, 620, 920; y=310).
  - Nota: El Heraldo del Consejo (x=750, y=435) es sprite de NPC aparte (no dibujarlo en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.2 — `capital_safehouse_tavern` (Taberna La Corona Quebrada — MQ14)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.2: capital_safehouse_tavern (Taberna La Corona Quebrada)
- Tipo: Interior / Safe Zone (base de operaciones clandestina del Acto IV).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Taberna urbana discreta en madera oscura y ladrillo, cortinas corridas en las ventanas, barra al oeste/norte, mesa táctica en la zona central con planos de la Capital y velas encendidas, y puerta centrada al sur hacia capital_lower_district.
- Atmósfera: ambient_light: [195, 170, 145], ambient_particles: "dust", luz cálida de velas [255, 190, 110].
- Props (`assets/sprites/props/`): Ninguno independiente en map.json (mesa táctica, barra y mobiliario integrados en el fondo; Comandante Garrick y el posadero son sprites de NPC aparte).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.3 — `capital_aqueducts_west` (Acueductos — Tramo Oeste — MQ15)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.3: capital_aqueducts_west (Acueductos — Tramo Oeste)
- Tipo: Mazmorra Sala 1 de 2 (Puzle de 2 válvulas + combates).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Canales subterráneos de piedra verdosa húmeda y arcos de ladrillo antiguo bajo la capital, con canales de agua oscura alquímica separando pasarelas estrechas en cruz; escalera al norte desde capital_lower_district y compuerta al este hacia capital_aqueducts_cistern.
- Atmósfera: ambient_light: [100, 120, 130] (humedad subterránea verdosa), ambient_particles: "spores".
- Props (`assets/sprites/props/`):
  - sluice_valve_wheel (×2): Dos ruedas de compuerta en las plataformas oeste (x=230, y=320) y sur (x=624, y=580).
  - sewer_grate_arch: Arcos enrejados de drenaje en los canales laterales.
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.4 — `capital_aqueducts_cistern` (Cisterna de la Marea Negra — MQ15)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.4: capital_aqueducts_cistern (Cisterna de la Marea Negra)
- Tipo: Mazmorra Sala 2 de 2 (Cámara del Jefe Drowned Patriarch + Escena de campamento).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Gran cisterna circular inundada de agua verdosa turbulenta rodeando una plataforma central de combate; acceso por el oeste desde capital_aqueducts_west y escalinata seca al norte que asciende hacia royal_crypts_hall.
- Atmósfera: ambient_light: [90, 115, 135], ambient_particles: "spores", luz cálida puntual [255, 210, 135] en el farol de campamento al norte.
- Props (`assets/sprites/props/`):
  - camp_lantern_rest: Farol de campamento sobre el rellano seco norte (x=624, y=150).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.5 — `royal_crypts_hall` (Galería de los Reyes — MQ16)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.5: royal_crypts_hall (Galería de los Reyes)
- Tipo: Mazmorra Sala 1 de 3.
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Pasillo fúnebre imperial de mármol negro y columnas antiguas estranguladas por venas de Root Blight roja y violeta; acceso sur desde capital_aqueducts_cistern y paso norte hacia royal_crypts_ossuary.
- Atmósfera: ambient_light: [105, 95, 130], ambient_particles: "spores".
- Props (`assets/sprites/props/`):
  - king_statue_corrupted: Estatua de antiguo monarca agrietada y envuelta en raíces (x=440, y=280).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.6 — `royal_crypts_ossuary` (Osario Abisal — MQ16)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.6: royal_crypts_ossuary (Osario Abisal)
- Tipo: Mazmorra Sala 2 de 3 (Puzle de 2 sellos dinásticos).
- Dimensiones y Pantallas: 1280×1080 (2×3 pantallas).
- Dirección de Arte: Cripta profunda en forma de cruz con fosas de osario, raíces pulsantes rojizas/violáceas en las paredes de mármol negro, entrada sur desde royal_crypts_hall y salida norte hacia royal_crypts_king_tomb.
- Atmósfera: ambient_light: [90, 80, 120], ambient_particles: "spores".
- Props (`assets/sprites/props/`):
  - bloodline_seal_gate (×2): Dos portones/sellos dinásticos con el escudo real Sunwarden en las alas oeste (x=220, y=495) y este (x=996, y=495).
  - abysmal_root_veins: Racimos de raíces abisales trepando por los nichos.
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.7 — `royal_crypts_king_tomb` (Sepulcro del Rey — MQ16)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.7: royal_crypts_king_tomb (Sepulcro del Rey)
- Tipo: Mazmorra Sala 3 de 3 (Arena del Jefe Carrion Behemoth + Pruebas del Magnicidio).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Cámara abovedada majestuosa de mármol oscuro y oro antiguo, rodeada de llamas funerarias azul-doradas, con estrado al norte para el sarcófago del Rey fallecido y entrada desde el sur (royal_crypts_ossuary).
- Atmósfera: ambient_light: [115, 110, 150], ambient_particles: "dust", resplandor funerario azul-dorado [135, 185, 255].
- Props (`assets/sprites/props/`):
  - royal_sarcophagus_king: Sarcófago solemne del Rey en el estrado norte (x=592, y=165).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.8 — `veil_tower_interior` (Torre del Velo — Ascenso — MQ17)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.8: veil_tower_interior (Torre del Velo — Ascenso)
- Tipo: Mazmorra Sala 1 de 2 (Ascenso vertical con combates).
- Dimensiones y Pantallas: 640×1080 (1×3 pantallas verticales).
- Dirección de Arte: Gran galería vertical ascendente de estilo aristocrático palaciego en terciopelo carmesí, mármol y oro, con escalinatas interiores, entrada al sur desde capital_lower_district y acceso al norte hacia veil_tower_chamber.
- Atmósfera: ambient_light: [140, 105, 145] (luz carmesí/ilusionista), ambient_particles: "dust".
- Props (`assets/sprites/props/`):
  - ornate_void_mirror_prop: Espejo barroco encantado distorsionando la luz en el flanco oeste central (x=180, y=500).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.9 — `veil_tower_chamber` (Cámara del Prisma del Velo — MQ17)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.9: veil_tower_chamber (Cámara del Prisma del Velo)
- Tipo: Mazmorra Sala 2 de 2 (Arena del Jefe Baroness Vespera).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Salón circular acristalado en lo alto de la torre con ventanales panorámicos mostrando la Alta Capital bajo un halo ilusorio dorado-violáceo, suelo de mosaico ornamental y entrada al sur desde veil_tower_interior.
- Atmósfera: ambient_light: [145, 110, 165], ambient_particles: "spores", brillo ilusorio violeta [210, 130, 255].
- Props (`assets/sprites/props/`):
  - veil_illusion_prism: Gran prisma cristalino del velo ilusorio sobre pedestal en el centro-norte (x=608, y=160).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 4.10 — `royal_audience_hall` (Gran Salón de Audiencias — MQ18)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 4.10: royal_audience_hall (Gran Salón de Audiencias)
- Tipo: Escenario de Clímax Político + Combate Scripted de Acto IV (Safe Zone de encuentros aleatorios).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Salón imperial solemne de mármol blanco y columnas doradas, gran alfombra carmesí desde la entrada sur (capital_lower_district) hacia el estrado norte, altos ventanales rotos dejando ver el cielo violáceo real de la ciudad y salida abierta al norte tras el estrado hacia capital_avenue_blighted.
- Atmósfera: ambient_light: [185, 165, 195], ambient_particles: "dust".
- Props (`assets/sprites/props/`):
  - golden_throne_dais: Estrado y Trono Real dorado al norte (x=576, y=120).
  - regency_scepter_stand / shattered_sun_windows: Detalles nobles y ventanales astillados en la arquitectura del salón.
  - Nota: Vaelor Thorne (x=600, y=235) y el Comandante Garrick (x=480, y=450) son sprites aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

#### Interiores opcionales del Hub de la Alta Capital (MQ14)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa Hub IV-A: shop_interior_capital (Botica del Distrito Bajo)
- Tipo: Interior / Safe Zone (Botica y tienda imperial).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Botica refinada de la Capital en piedra pulida y madera oscura, estanterías con alambiques de vidrio, frascos de elixires y pergaminos médicos, mostrador elegante al norte y puerta centrada al sur hacia capital_lower_district.
- Atmósfera: ambient_light: [225, 212, 196], ambient_particles: "dust", farol cálido [255, 200, 115].
- Props (`assets/sprites/props/`): Ninguno independiente en map.json (mobiliario integrado en el fondo; el boticario es sprite de NPC aparte).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa Hub IV-B: armory_interior_capital (Forja de la Resistencia de la Capital)
- Tipo: Interior / Safe Zone (Armería clandestina de élite).
- Dimensiones y Pantallas: 640×360 (1×1 pantalla).
- Dirección de Arte: Armería subterránea/discreta de la resistencia en piedra imperial y hierro, con armeros de acero real, placas de armadura dorada, fragua encendida y mostrador al norte; puerta centrada al sur hacia capital_lower_district.
- Atmósfera: ambient_light: [225, 212, 196], ambient_particles: "dust", resplandor cálido [255, 200, 115].
- Props (`assets/sprites/props/`): Ninguno independiente en map.json (mobiliario integrado en el fondo; el herrero es sprite de NPC aparte).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

---

## ACTO V — El Ascenso de Aethelgard (9 mapas MQ)

### Mapa 5.1 — `capital_avenue_blighted` (Avenida Real Terraformada — MQ19)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.1: capital_avenue_blighted (Avenida Real Terraformada)
- Tipo: Zona Urbana Hostil (Tramo 1 de 2).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Gran bulevar real de mármol blanco y dorado fracturado por enormes raíces negras y cristales luminosos violetas; recorre de sur (royal_audience_hall) a norte (palace_outer_courtyard) bajo el cielo nocturno dominado por la nebulosa del Astral Void.
- Atmósfera: ambient_light: [120, 95, 165], ambient_particles: "spores", luminiscencia violeta [195, 105, 255].
- Props (`assets/sprites/props/`):
  - terraform_root_spire: Espira masiva de raíces astrales rompiendo el pavimento al noroeste de la avenida (x=385, y=220).
  - fallen_royal_statue: Estatua de caballero Sunwarden derribada en el flanco este (x=805, y=340).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.2 — `palace_outer_courtyard` (Patio del Palacio Interior — MQ19)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.2: palace_outer_courtyard (Patio del Palacio Interior)
- Tipo: Zona Urbana Hostil (Tramo 2 de 2 + Punto de reagrupamiento con Garrick).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Gran explanada imperial frente a la fachada monumental del Palacio Interior al norte; barricadas defensivas de la Guardia Real al sur junto a la entrada desde capital_avenue_blighted y cristales astrales brotando en los flancos del patio.
- Atmósfera: ambient_light: [115, 90, 160], ambient_particles: "spores".
- Props (`assets/sprites/props/`):
  - palace_gates_breached: Enormes portones reales forzados y abiertos por raíces al norte (x=576, y=55) dando paso a palace_grand_gallery.
  - Nota: El Comandante Garrick (x=500, y=320) es sprite de NPC aparte (no dibujarlo en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.3 — `palace_grand_gallery` (Galería Real Corrompida — MQ20)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.3: palace_grand_gallery (Galería Real Corrompida)
- Tipo: Mazmorra Sala 1 de 3.
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Lujosos salones palaciegos transformados en catedral astral; suelo de mármol atravesado por vetas doradas y violetas que conectan el acceso sur (palace_outer_courtyard) con la entrada norte (palace_sunwarden_sanctum).
- Atmósfera: ambient_light: [110, 90, 155], ambient_particles: "spores".
- Props (`assets/sprites/props/`):
  - floating_palace_pillar: Columna de mármol fracturada levitando levemente en el ala oeste (x=445, y=250).
  - royal_tapestry_torn: Tapiz imperial rasgado en el ala este (x=785, y=250).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.4 — `palace_sunwarden_sanctum` (Santuario de los Reyes — MQ20)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.4: palace_sunwarden_sanctum (Santuario de los Reyes)
- Tipo: Mazmorra Sala 2 de 3 (Puzle de 3 braseros solares).
- Dimensiones y Pantallas: 1280×1080 (2×3 pantallas).
- Dirección de Arte: Templo interior consagrado a los reyes fundadores de Aethelgard, con amplias salas en cruz, tres grandes estatuas monumentales detrás de sus pedestales, entrada sur desde palace_grand_gallery y umbral norte hacia sanctum_threshold_arena.
- Atmósfera: ambient_light: [125, 110, 165], ambient_particles: "dust", llamas solares doradas [255, 210, 120] en los tres braseros.
- Props (`assets/sprites/props/`):
  - ancient_king_brazier (×3): Tres braseros reales dispuestos al oeste (x=220, y=500), centro (x=616, y=490) y este (x=1012, y=500).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.5 — `sanctum_threshold_arena` (Umbral del Trono Profundo — MQ20)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.5: sanctum_threshold_arena (Umbral del Trono Profundo)
- Tipo: Mazmorra Sala 3 de 3 (Arena del Jefe Ashen Overseer).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Puente monumental y plataforma circular de mármol blanco suspendida sobre un abismo estrellado que desciende hacia el Nexo del Vacío; acceso sur desde palace_sunwarden_sanctum y descenso norte hacia void_nexus_approach.
- Atmósfera: ambient_light: [105, 85, 155], ambient_particles: "spores".
- Props (`assets/sprites/props/`):
  - Nota: El Supervisor de Ceniza (x=600, y=250) es sprite de jefe aparte (no dibujarlo en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.6 — `void_nexus_approach` (Camino de los Pilares — MQ21)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.6: void_nexus_approach (Camino de los Pilares)
- Tipo: Mazmorra Final Sala 1 de 2 (Destrucción de 3 Pilares del Vacío + encuentros de alto nivel).
- Dimensiones y Pantallas: 1280×1080 (2×3 pantallas).
- Dirección de Arte: Pasarelas y plataformas de mármol blanco y raíces negras flotando sobre un océano cósmico de nebulosas índigo y violeta; conector en cruz desde el sur (sanctum_threshold_arena) hacia el norte (void_nexus_core_gate) con tres plataformas para los pilares.
- Atmósfera: ambient_light: [95, 75, 155], ambient_particles: "spores", luz púrpura intensa [205, 100, 255].
- Props (`assets/sprites/props/`):
  - void_anchor_pillar (×3): Tres pilares-ancla astrales situados en las plataformas oeste (x=210, y=480), centro (x=608, y=460) y este (x=1006, y=480).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.7 — `void_nexus_core_gate` (Antecámara de la Singularidad — MQ21)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.7: void_nexus_core_gate (Antecámara de la Singularidad)
- Tipo: Mazmorra Final Sala 2 de 2 (Mini-Jefe Null Singularity + Punto de descanso definitivo).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Plataforma circular flotante sobre el vacío estelar frente al portal monumental norte hacia primal_wellspring_throne, con entrada sur desde void_nexus_approach y pasillo abierto al este hacia sunken_observatory_entry (SQ11).
- Atmósfera: ambient_light: [100, 80, 160], ambient_particles: "spores", contraste entre el cristal dorado [255, 220, 130] y el portal violeta [190, 90, 255].
- Props (`assets/sprites/props/`):
  - dawn_ember_save_crystal: Cristal solar de descanso y guardado en el flanco suroeste (x=475, y=480).
  - broken_starlight_astrolabe: Astrolabio estelar quebrado en el flanco sureste (x=790, y=460).
  - Nota: La Singularidad Nula (x=600, y=230) es sprite de jefe aparte (no dibujarla en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.8 — `primal_wellspring_throne` (El Trono Terraformado — MQ22)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.8: primal_wellspring_throne (El Trono Terraformado)
- Tipo: Arena del Jefe Final (Vaelor en 2 Fases).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Santuario monumental abismal donde el Trono Real ha quedado fundido con las raíces del Manantial Primordial bajo una bóveda abierta al cielo ardiente de nebulosas y estrellas del Astral Void; acceso desde el sur (void_nexus_core_gate).
- Atmósfera: ambient_light: [120, 90, 175], ambient_particles: "spores", halo cósmico violeta [210, 120, 255].
- Props (`assets/sprites/props/`):
  - terraform_throne_nexus: Trono real envuelto en raíces y luz estelar al norte (x=560, y=130).
  - primal_wellspring_halo: Halo luminoso del Manantial Primordial grabado en el suelo central (x=544, y=240).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa 5.9 — `aethelgard_coronation_hall` (Salón de la Coronación — MQ22 Epílogo)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa 5.9: aethelgard_coronation_hall (Salón de la Coronación — Epílogo Jugable)
- Tipo: Epílogo / Safe Zone (variante luminosa y restaurada de royal_audience_hall).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Reutiliza la arquitectura de royal_audience_hall completamente restaurada: mármol blanco impecable, estandartes solares dorados y azules de Aethelgard, gran alfombra carmesí hacia el estrado norte, flores y altos ventanales intactos bañados por un amanecer dorado radiante sin rastro de corrupción; salida sur hacia capital_lower_district.
- Atmósfera: ambient_light: [245, 230, 200] (amanecer dorado triunfal), ambient_particles: "dust", luz cálida solar [255, 225, 145].
- Props (`assets/sprites/props/`):
  - golden_throne_dais: Estrado y Trono Real dorado restaurado al norte (x=576, y=120).
  - Nota: Elder Tomas, Melissa/Valora, Jack/Lyra y los compañeros Wave 2 son sprites de NPC aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

---

## BONUS — Sidequests Wave 2 y Superboss (7 mapas opcionales)

> Estos 7 mapas no son obligatorios para completar la Main Quest, pero sí para las 4 cadenas de compañeros opcionales (`SQ1–SQ4`) y el Superboss del Acto V (`SQ11`).

### Mapa S1.1 — `smuggler_tunnels_pass` (Túneles del Contrabandista — SQ1, Acto II)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa S1.1: smuggler_tunnels_pass (Túneles del Contrabandista)
- Tipo: Mazmorra Opcional SQ1 (Reclutamiento de Caelen + Atajo Amberfell ↔ Oakhaven).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Galerías subterráneas de mampostería antigua y roca caliza húmeda con antorchas de pez, carros volcados y pasillo continuo de oeste (amberfell_town) a este (oakhaven_village_main).
- Atmósfera: ambient_light: [125, 115, 138], ambient_particles: "dust".
- Props (`assets/sprites/props/`):
  - smuggler_crates_stack: Cajas y barriles de suministros al oeste (x=220, y=295).
  - tunnel_support_beams: Vigas de madera reforzando la bóveda (x=420, y=195).
  - Nota: The Flayed Duelist (x=600, y=250) y Caelen (x=710, y=310) son sprites aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa S1.2 — `deepforge_mines_entry` (Minas de Hierro Profundo — SQ2, Acto II)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa S1.2: deepforge_mines_entry (Minas de Hierro Profundo)
- Tipo: Mazmorra Opcional Sala 1 de 2 SQ2 (Reclutamiento de Goran).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Galería minera profunda de roca oscura con raíles de hierro, entibados de madera y paso de este (amberfell_town) a oeste (deepforge_molten_heart).
- Atmósfera: ambient_light: [180, 120, 100], ambient_particles: "dust", brillo cálido naranja [255, 130, 50].
- Props (`assets/sprites/props/`):
  - minecart_ore_prop: Vagoneta minera volcada con mineral brillante al norte (x=620, y=210).
  - glowing_ore_vein: Veta de mineral incandescente en la pared sur (x=490, y=420).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa S1.3 — `deepforge_molten_heart` (Corazón Fundido — SQ2, Acto II)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa S1.3: deepforge_molten_heart (Corazón Fundido de Hierro Profundo)
- Tipo: Mazmorra Opcional Sala 2 de 2 SQ2 (Jefe Molten Sovereign).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Caverna volcánica abovedada rodeada de canales de lava etérica y escoria cristalizada, con acceso desde el este (deepforge_mines_entry).
- Atmósfera: ambient_light: [195, 110, 90], ambient_particles: "dust", luz incandescente [255, 130, 50].
- Props (`assets/sprites/props/`):
  - molten_anvil_altar: Yunque colosal antiguo en el centro-norte de la caverna (x=560, y=230).
  - Nota: The Molten Sovereign (x=560, y=310) y Goran (x=740, y=310) son sprites aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa S1.4 — `thaddeus_workshop_ruins` (Taller Ley de Thaddeus — SQ3, Acto II/III)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa S1.4: thaddeus_workshop_ruins (Taller Ley de Thaddeus)
- Tipo: Mazmorra Opcional SQ3 (Reclutamiento de Thaddeus + puzle de 2 bobinas + Jefe Brass Tyrant).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Ruinas académicas de piedra blanca anexas al Lyceum adaptadas como laboratorio con tuberías de cobre, suelo con grabados Ley y entrada por el este desde lyceum_courtyard.
- Atmósfera: ambient_light: [140, 155, 185], ambient_particles: "spores", chispas azul cyan [110, 220, 255].
- Props (`assets/sprites/props/`):
  - clockwork_workbench: Banco de trabajo de latón y herramientas al noreste (x=740, y=165).
  - unstable_crystal_coil (×2): Dos bobinas de cristal Ley al norte (x=460, y=180) y sur (x=460, y=450) del sector oeste.
  - scrap_automaton_pile: Pila de piezas y engranajes destruidos al sureste (x=860, y=460).
  - Nota: Brass Tyrant (x=600, y=295) y Thaddeus (x=840, y=310) son sprites aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa S1.5 — `highroad_waystation_inn` (Parador del Camino Real — SQ4, Acto III/IV)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa S1.5: highroad_waystation_inn (Parador del Camino Real)
- Tipo: Zona Opcional SQ4 (Reclutamiento de Zephyr + Jefe Crimson Pact Avatar).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Parador amurallado junto a la calzada imperial rodeado por un soto de cipreses al atardecer carmesí, con acceso por el este desde lindenbrook_village.
- Atmósfera: ambient_light: [165, 130, 145] (crepúsculo carmesí), ambient_particles: "leaves".
- Props (`assets/sprites/props/`):
  - traveler_stagecoach: Carruaje detenido junto al parador al noreste (x=860, y=175).
  - wanted_minstrel_poster: Poste con cartel de "Se Busca" contra Zephyr (x=760, y=180).
  - camp_ambush_tent: Tienda/altar improvisado de acólitos carmesíes al noroeste (x=420, y=190).
  - Nota: Crimson Pact Avatar (x=480, y=300) y Zephyr (x=780, y=310) son sprites aparte (no dibujarlos en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa S2.1 — `sunken_observatory_entry` (Galería del Observatorio Hundido — SQ11, Acto V)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa S2.1: sunken_observatory_entry (Galería del Observatorio Hundido)
- Tipo: Mazmorra Opcional Endgame Sala 1 de 2 SQ11 (Puzle de 3 planetarios).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Planetario antiguo de los Primeros Sunwardens tallado en mármol estelar y oro flotando sobre el vacío cósmico, con entrada desde el oeste (void_nexus_core_gate) y salida norte hacia sunken_observatory_sanctum.
- Atmósfera: ambient_light: [95, 85, 165], ambient_particles: "spores", luz estelar azul-dorada [140, 210, 255].
- Props (`assets/sprites/props/`):
  - celestial_orrery_pedestal (×3): Tres pedestales con esferas celestes detenidas en el tiempo formando arco al oeste (x=420, y=295), centro-norte (x=616, y=200) y este (x=810, y=295).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```

### Mapa S2.2 — `sunken_observatory_sanctum` (Sagrario de la Primera Estrella — SQ11, Acto V)

```text
 Adjunto skill background actual junto a su capa de colisiones.

Necesito que me generes el mapa para sustituir el adjunto, respetando la capa de colisiones, con la estructura del placeholder y usando las indicaciones para mapas de la skill adjunta. Se adjuntan ejemplos para ver el estilo (solo el estilo, los colores y tonos se especifican en la direccion de arte). La direccion de arte es la siguiente:
Mapa S2.2: sunken_observatory_sanctum (Sagrario de la Primera Estrella)
- Tipo: Mazmorra Opcional Endgame Sala 2 de 2 SQ11 (Arena del Superboss Echo of the First Star).
- Dimensiones y Pantallas: 1280×720 (2×2 pantallas).
- Dirección de Arte: Cúpula celeste agrietada de mármol estelar abierta a una nebulosa blanca-violácea deslumbrante, con acceso desde el sur (sunken_observatory_entry).
- Atmósfera: ambient_light: [110, 95, 180], ambient_particles: "spores", reflejo estelar celeste [175, 225, 255].
- Props (`assets/sprites/props/`):
  - first_star_mirror_altar: Espejo solar roto y altar ceremonial en el estrado norte (x=576, y=150).
  - Nota: Echo of the First Star (x=600, y=265) es sprite de superboss aparte (no dibujarlo en el fondo).
Las dimensiones son obligatorias. El map.json tiene preferencia sobre el mapa placeholder actual. Incluye los props en el background. Ignora los NPC's.
```
