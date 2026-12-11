# ROADMAP_REFACTOR

## Objetivo
Definir un plan de refactorización por fases para reducir deuda técnica, mejorar la mantenibilidad y preparar la base del proyecto para iteraciones seguras y rápidas.

## Principios
- Mantener el juego funcional en todo momento.
- Refactorizar por etapas pequeñas y verificables.
- No mezclar refactor de arquitectura con cambios de gameplay no relacionados.
- Priorizar módulos con mayor complejidad, acoplamiento e impacto en el desarrollo.

## Diagnóstico resumido
### Hallazgos principales
1. **Vistas monolíticas**: módulos como `menu_view.py` y `combat_view.py` concentran demasiada lógica de UI, flujo y reglas.
2. **Estado global concentrado**: `session.py` mezcla progresión, guardado, mapa, quests y transición de estados.
3. **Modelo de datos frágil**: algunos módulos de datos, especialmente `items.py`, están creciendo como catálogos monolíticos y favorecen importaciones frágiles.
4. **Riesgo de ciclos de importación**: existe un problema real de dependencias cruzadas en la capa de datos/skills.
5. **Falta de fronteras claras**: la separación entre dominio, servicios y presentación no está suficientemente marcada.

## Metas técnicas
- Reducir acoplamiento entre UI y lógica de dominio.
- Eliminar importaciones circulares.
- Reorganizar el estado de juego en componentes más cohesionados.
- Introducir contratos claros entre módulos.
- Mejorar la testabilidad de combate, inventario, quests y progresión.
- Preparar el código para crecer sin convertir cada cambio en una excavación arqueológica.

---

## Fase 0 — Preparación y control de riesgo
### Objetivo
Establecer una base segura antes de tocar arquitectura crítica.

### Tareas
- Identificar módulos con mayor deuda técnica y mayor frecuencia de cambio.
- Congelar contratos públicos existentes.
- Añadir o ampliar tests de humo para flujos clave:
  - arranque del juego
  - menú principal
  - combate básico
  - carga/guardado de sesión
  - transición entre pantallas
- Registrar dependencias entre módulos.

### Entregables
- Inventario técnico de módulos críticos.
- Mapa básico de dependencias.
- Suite mínima de regresión.

### Criterio de salida
- Existe cobertura mínima para validar que el refactor no rompe el arranque ni los flujos esenciales.

---

## Fase 1 — Desacoplar vistas de lógica de dominio
### Objetivo
Separar renderizado e interacción de las reglas del juego.

### Problema
Las vistas Pygame tienden a concentrar:
- construcción de UI
- gestión de eventos
- decisiones de flujo
- lógica de combate o narrativa

### Estrategia
Crear una capa intermedia de servicios/controladores para mover lógica fuera de las vistas.

### Refactors propuestos
#### 1. `menu_view.py`
- Extraer la lógica de navegación y acciones a un controlador de menú.
- Mantener la vista centrada en render y eventos.
- Representar opciones como datos configurables, no como lógica hardcodeada.

#### 2. `combat_view.py`
- Separar cálculo de daño, turnos, estados y efectos en un servicio de combate.
- Dejar la vista como capa de presentación y entrada.
- Aislar animaciones de la resolución de reglas.

#### 3. Narrativa / pantallas especiales
- Mover condiciones de avance y desbloqueo a servicios del dominio.
- Evitar que la vista tome decisiones de reglas.

### Entregables
- Controladores o servicios nuevos.
- Vistas más pequeñas y legibles.
- Menos lógica de negocio en archivos de UI.

### Criterio de salida
- Las vistas solo orquestan entrada y salida visual.
- La lógica de reglas vive fuera de la capa gráfica.

---

## Fase 2 — Sanear el modelo de datos y romper ciclos de importación
### Objetivo
Eliminar dependencias frágiles y hacer que la capa de datos sea predecible.

### Problema
El módulo de datos ha ido acumulando responsabilidades y dependencias cruzadas.

### Estrategia
- Separar definición de datos de ensamblado de colecciones.
- Introducir registros/fábricas si es necesario.
- Aplazar imports solo cuando sea imprescindible y corregir el diseño raíz cuando no lo sea.

### Refactors propuestos
#### 1. `items.py`
- Dividir por categorías si el catálogo sigue creciendo.
- Crear un punto de agregación limpio si hace falta.
- Evitar imports al final como parche permanente.

#### 2. Skills / entidades relacionadas
- Sacar dependencias cruzadas entre definiciones de habilidades, efectos y catálogo.
- Definir interfaces o tipos compartidos mínimos.

#### 3. Capa de construcción de datos
- Centralizar la creación de objetos del dominio.
- Evitar que módulos de definición dependan de otros módulos de definición.

### Entregables
- Import graph saneado.
- Eliminación de ciclos conocidos.
- Estructura de datos más modular.

### Criterio de salida
- El juego arranca sin soluciones de compromiso en imports.
- Los módulos de datos no dependen circularmente entre sí.

---

## Fase 3 — Reorganizar el estado global y la sesión
### Objetivo
Reducir el tamaño de `session.py` y convertir el estado en componentes claros.

### Problema
`session.py` concentra demasiadas responsabilidades:
- progresión
- guardado/carga
- mapa
- quests
- transiciones de modo
- estado global del jugador

### Estrategia
Dividir por contextos funcionales.

### Refactors propuestos
- Crear un servicio de progresión.
- Crear un servicio de guardado/carga.
- Separar gestión de mapa y navegación.
- Separar estado de quests.
- Introducir contenedores de estado explícitos.

### Entregables
- `session.py` reducido a orquestación.
- Servicios especializados por dominio.
- Estado más fácil de testear y serializar.

### Criterio de salida
- Cada responsabilidad principal tiene una ubicación clara y propia.
- Las funciones de sesión dejan de ser el vertedero oficial del reino.

---

## Fase 4 — Normalización de contratos y tipos
### Objetivo
Hacer explícitos los acuerdos entre módulos.

### Tareas
- Definir interfaces o tipos compartidos para entidades principales.
- Unificar estructuras de datos usadas entre combate, inventario, quests y UI.
- Reducir el uso de diccionarios implícitos cuando el dominio ya está claro.
- Documentar contratos de entrada/salida de cada servicio.

### Entregables
- Tipos más consistentes.
- Menos errores por forma de datos inesperada.
- Mayor facilidad para refactorizar sin romper cosas accidentalmente, lo cual sería un hobby lamentable.

### Criterio de salida
- Los módulos se comunican mediante contratos claros, no por telepatía.

---

## Fase 5 — Consolidación de tests y validación continua
### Objetivo
Evitar que el refactor degrade la experiencia de juego.

### Tareas
- Añadir tests unitarios para servicios desacoplados.
- Añadir tests de integración para flujos principales.
- Ejecutar validación tras cada fase.
- Medir regresiones en arranque, combate, guardado y navegación.

### Entregables
- Suite de tests más útil.
- Validación automatizada por fases.
- Mayor confianza para seguir refactorizando.

### Criterio de salida
- Cada cambio estructural importante llega acompañado de pruebas.

---

## Prioridad recomendada
### P1 — Máxima prioridad
1. Desacoplar vistas de lógica de dominio.
2. Romper ciclos de importación.
3. Reducir el tamaño y responsabilidad de `session.py`.

### P2 — Alta prioridad
4. Normalizar contratos y tipos.
5. Modularizar catálogos de datos grandes.

### P3 — Evolutiva
6. Ampliar la suite de tests y automatizar más validaciones.

---

## Riesgos
- Refactor demasiado amplio sin test de regresión.
- Cambios simultáneos en UI y lógica.
- Introducir nuevas abstracciones antes de haber estabilizado el dominio.
- Romper serialización o carga de partidas por cambios de estructura.

## Mitigaciones
- Trabajar por PR o lotes pequeños.
- Validar después de cada fase.
- Mantener compatibilidad temporal cuando sea necesario.
- Evitar limpiar “por estética” si no reduce complejidad real.

---

## Definición de hecho
Un refactor queda completado cuando:
- el comportamiento observable sigue igual o mejora,
- los módulos han reducido acoplamiento,
- la intención del código es más clara,
- los tests pasan,
- y no hace falta invocar a los dioses antiguos cada vez que se toca un archivo.

---

## Siguiente paso sugerido
- Aprobar este roadmap como documento base.
- Ejecutar una primera iteración centrada en `menu_view.py`, `combat_view.py` y el ciclo de imports más urgente.
- Revisar resultados tras la primera ola de separación arquitectónica.
