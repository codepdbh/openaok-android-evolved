# Auditoría del proyecto

Estado de OpenAoK Android Evolved, base de OpenGenie Android Evolved, en la rama
`feature/opengenie-android-evolved`, que parte de `main` en `266df3e`.

## Repositorio

| Elemento | Estado |
|---|---|
| Rama de trabajo | `feature/opengenie-android-evolved`. `main` sigue sin cambios y publicada como `evolved-0.8.0`. |
| Remotos | `origin`: codepdbh/openaok-android-evolved. `upstream`: Zaydme/openaok, sin push. `old`: repositorio anterior. |
| Cambios sin confirmar al empezar | Ninguno. Solo la carpeta del juego, que no estaba ignorada y ahora lo está (`.gitignore`). |
| Datos de juegos | Fuera de Git: `original_game_*`, `aoe/`, `game/`, `build/`, `assets/original/` y `Star Wars Galactic Battlegrounds/`. |

## Código del motor (`src/`, C++20)

| Módulo | Archivos | Líneas | Función |
|---|---:|---:|---|
| `core` | 42 | 9.635 | Punto fijo 32.32, reglas del dat, mapas aleatorios, textos, idioma, perfiles |
| `ecs` | 142 | 21.440 | Simulación: componentes EnTT y sistemas (economía, combate, construcción, producción, visión, victoria) |
| `ai` | 42 | 8.771 | Jugadores del ordenador: intérprete de scripts `.per` |
| `pathfinding`, `physics` | 6 | 1.805 | Rutas, aproximación y rejilla de ocupación |
| `rendering` | 27 | 8.940 | Dibujo isométrico, orden de profundidad, niebla, minimapa e interfaz de partida |
| `hal` | 32 | 15.215 | SDL2: caché de gráficos SLP en páginas de textura, audio, vídeo AVI (Indeo 5), red, mandos y tacto |
| `screens`, `editor` | 34 | 15.255 | Menús y editor de escenarios |
| `scenario`, `save`, `net` | 18 | 5.053 | Escenarios y campañas, partidas guardadas y multijugador por turnos |
| `verify` | 145 | 26.494 | 132 comprobaciones autónomas (`--verify`) con su hash de determinismo |

La simulación es determinista: sin coma flotante en `ecs`, `pathfinding`,
`physics` ni `ai`; tick fijo de 16 ms; aleatoriedad solo de generadores con
semilla. `tools/check_determinism.sh` lo vigila. Desde `266df3e`, `Core::Int128`
da los mismos resultados en 32 y en 64 bits.

## Android (`android/`)

| Elemento | Versión real |
|---|---|
| Gradle | 8.13 (wrapper) |
| compileSdk, targetSdk, minSdk | 36, 36, 29 |
| NDK | 28.2.13676358. También está instalado el 29.0.14206865, sin usar. |
| CMake | 3.31.6 |
| JDK | 21.0.10 (el `jbr` de Android Studio) |
| SDL2 y FreeType | 2.32.10 y 2.13.3, descargados por `fetch_deps.sh` |
| ABI | `arm64-v8a`, y `armeabi-v7a` experimental con `OPENAOK_ABI` |
| App | 7 clases Java (2.014 líneas): lanzador, copia de datos, idioma, informes, controles táctiles y actividad SDL |
| Permisos | `MANAGE_EXTERNAL_STORAGE`, para leer `/sdcard/aokandroidevolved` |
| Orientación | `sensorLandscape` |

APK publicadas: `evolved-0.8.0` (arm64 y 32 bits experimental). La de arm64
funciona en un Redmi Note 8 y en un Galaxy S25: lanzador y menús de los dos
juegos.

## Herramientas, recursos y pruebas

- `tools/data/`: preparación de datos de AoK y AoC (DRS, SLP, dat a través de
  genieutils con `dump_dat.cpp`, LANGUAGE.DLL, IA, mapas).
- `tools/evolved/`: compilación de la APK, copia al teléfono, iconos de juego,
  idiomas y migración de datos.
- `tools/inspection/` (nuevo): inspector de formatos de solo lectura.
- `assets/evolved/controls/`: 1.725 archivos propios (SVG generados por
  `control_catalog.py`, PNG de 64 a 512 px, atlas, 18 perfiles y temas). No
  procede de ningún juego.
- Pruebas: las 132 comprobaciones del motor, `tests/test_audit_game.py`,
  `tests/test_migrate_game_data.py` y `tests/test_genie_formats.py` (nuevo, 16
  casos con archivos sintéticos).

## Copia de Star Wars: Galactic Battlegrounds Saga

En `Star Wars Galactic Battlegrounds/`: 717 MB, edición española, con Clone
Campaigns actualizado a 1.1 (`UpdateX1_1.txt`). No se ha modificado ningún
archivo. Los informes se escriben fuera de la carpeta.

| Contenido | Edición base (2001) | Clone Campaigns |
|---|---|---|
| Reglas | `Game/Data/GENIE.DAT` | `Game/Data/genie_x1.dat` |
| Archivos DRS | `GAMEDATA`, `GRAPHICS`, `INTERFAC`, `SOUNDS` y `TERRAIN.DRS` | los mismos con `_x1` |
| Textos | `Game/language.dll` | `Game/language_x1.dll` |
| Campañas | `1CAM1.cp1`, `1CAM2.cp1` (14 escenarios) | 6 `.cpx` (43 escenarios) |
| Ejecutables | `Battlegrounds.exe` | `battlegrounds_x1.exe` |

También hay 2.543 MP3 (voces, música y burlas), 37 WAV, 8 paletas JASC de
fondos de campaña, 2 AVI, 66 textos de historia y los `.dat` auxiliares de
terreno (`blendomatic`, `TileEdge`, `BlkEdge` y otros). No hay escenarios
sueltos, scripts de IA ni scripts de mapas aleatorios: esas carpetas solo
contienen un `.txt`.

Archivos principales (SHA-256, primeros 16 dígitos):

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| `Game/Data/GENIE.DAT` | 752.088 | `cdef5abfe162681c` |
| `Game/Data/genie_x1.dat` | 1.274.348 | `9d2917c6c67e9df7` |
| `Game/Data/GRAPHICS.DRS` | 171.276.751 | `3f3128003e5c6c97` |
| `Game/Data/graphics_x1.drs` | 84.286.135 | `58fa082b5cd674fd` |
| `Game/Data/INTERFAC.DRS` | 33.609.445 | `c8430f912d1ece72` |
| `Game/Data/interfac_x1.drs` | 11.663.774 | `0021af7aae53e832` |
| `Game/Data/SOUNDS.DRS` | 109.389.448 | `645a10e009df8ddc` |
| `Game/Data/sounds_x1.drs` | 77.981.856 | `5a49fb9951647260` |
| `Game/Data/TERRAIN.DRS` | 9.724.672 | `adc05fdc6d6b387e` |
| `Game/Data/terrain_x1.drs` | 578.584 | `f3ab47a21c4fa374` |
| `Game/Data/GAMEDATA.DRS` | 1.259.867 | `cb64dc5aa4e1f7f4` |
| `Game/Data/gamedata_x1.drs` | 1.707.549 | `7b34f1cf872b35d0` |
| `Game/language.dll` | 1.454.080 | `d53360b59deb5a05` |
| `Game/language_x1.dll` | 454.656 | `4eeb62c05f030870` |

El inventario completo, con el hash entero de cada archivo, lo genera:

```sh
python tools/inspection/genie_inspect.py "Star Wars Galactic Battlegrounds" --out build/inspection/swgb.json
```

`build/` está fuera de Git. El resultado de los formatos está en
[FORMAT_COMPATIBILITY.md](FORMAT_COMPATIBILITY.md).

## Código reutilizable

| Parte | Reutilizable para Genie 5.9 | Qué falta |
|---|---|---|
| Punto fijo, ECS y determinismo | Sí, tal cual | Nada |
| Caché de gráficos SLP 2.0N y páginas de textura | Sí: los SLP son 2.0N | Leer DRS con cabecera de 84 bytes |
| Lector DRS de los datos (`tools/data/slp.py`) | Parcial | Solo conoce la cabecera de 40 bytes |
| genieutils (`dump_dat`) | Sí: lee los dos dat completos | Extraer las tablas en el formato del motor |
| Lector de LANGUAGE.DLL | Sí: 11.114 y 2.041 textos | Nada |
| Lector de escenarios | No para SWGB | Rechaza las 57 misiones; ver compatibilidad |
| Controles táctiles, lanzador, informes y APK | Sí | Perfil por juego |
| Recursos propios de controles | Sí | Iconos de las órdenes nuevas |
