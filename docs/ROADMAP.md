# Hoja de ruta de OpenGenie Android Evolved

El trabajo va en fases. Una fase se da por terminada cuando compila, pasa sus
pruebas y tiene los resultados anotados aquí. OpenAoK Android Evolved
(*The Age of Kings* y *The Conquerors*) tiene que seguir funcionando igual
durante todas: el hash de `tools/check_determinism.sh` no cambia salvo que un
cambio de la simulación lo busque.

## Estado

| Fase | Estado | Resultado |
|---|---|---|
| 1. Auditoría y respaldo | Hecha | Rama propia; carpeta del juego fuera de Git; [auditoría](PROJECT_AUDIT.md) |
| 2. Compilación base sin regresiones | Hecha para lo tocado | `dump_dat` da la misma salida byte a byte para AoK y AoC; el motor no ha cambiado (hash `e3ee8d61ecf85d23` en `266df3e`) |
| 3. Análisis de formatos | Hecha para cabeceras, tablas, SLP, WAV, dat y campañas | [Compatibilidad](FORMAT_COMPATIBILITY.md) |
| 4. Adaptadores y pruebas | Inspector hecho | `tools/inspection/`, 16 pruebas sintéticas, `dump_dat` con `swgb` y `clones` |
| 5. Simulación RTS ampliada | Pendiente | |
| 6. Renderizado y recursos propios | Pendiente | |
| 7. Interfaz y controles táctiles | Pendiente | |
| 8. Integración Android | Pendiente | |
| 9. Demostración técnica | Pendiente | |
| 10. Pruebas, optimización y documentación | Pendiente | |

## Estructura

El motor ya está dividido en un módulo por tarea, así que no se crea un
`engine/` paralelo que duplique código. Las carpetas pedidas corresponden a
estas:

| Pedido | En el repositorio |
|---|---|
| `engine/core` | `src/core` |
| `engine/simulation` | `src/ecs`, `src/pathfinding`, `src/physics`, `src/ai` |
| `engine/rendering` | `src/rendering`, `src/hal/GraphicCache` |
| `engine/audio`, `engine/input` | `src/audio`, `src/hal/Audio`; `src/core/InputManager`, `src/hal/Pad`, `src/hal/Touch` |
| `engine/formats` | `src/scenario`, `src/save`; `tools/data` y `tools/inspection` para los datos |
| `engine/filesystem`, `engine/profiles` | `src/hal/Platform`, `src/core/Edition`, `src/core/Profile` |
| `android/app`, `android/native`, `android/controls` | `android/app`, `android/app/jni`, `assets/evolved/controls` |
| `tools/validation`, `inspection`, `conversion` | `tools/check_determinism.sh` y `src/verify`; `tools/inspection`; `tools/data` y `tools/evolved` |
| `tests/formats` y los demás | `tests/` (Python) y `src/verify` (motor) |

## Próximos pasos

**Fase 4, continuación.**
- Un lector DRS del motor y de `tools/data` que conozca las dos cabeceras,
  compartiendo la detección del inspector.
- Leer en el inspector, de los escenarios de SWGB, los bloques de después de
  la cabecera, para localizar dónde se separa la estructura de la de AoC.

**Fase 5.** Ampliar la simulación con componentes nuevos, activos solo cuando
los datos de una unidad los piden, para que AoK y AoC no cambien:
- Unidades aéreas: altura lógica en punto fijo, una capa de colisión propia y
  rutas sin la rejilla de terreno.
- Escudos con regeneración.
- Energía: edificios que la dan y edificios que la necesitan en su radio.
- Recursos configurables, más allá de los cuatro de la época.

Cada sistema llevará su comprobación en `src/verify`, vista fallar una vez, y
se probará con unidades y facciones de prueba originales.

**Fase 7.** El importador por Storage Access Framework, en vez del permiso de
acceso a todos los archivos que usa hoy la app.

## Límites actuales

- Nada de SWGB se juega todavía: hoy solo se pueden inspeccionar sus archivos.
- El lector de escenarios del motor no lee los de SWGB.
- No hay mediciones de rendimiento de ninguna parte nueva.
