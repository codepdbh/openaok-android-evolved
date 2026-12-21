# Dependencias

## En el repositorio

| Componente | Dónde | Versión u origen | Uso |
|---|---|---|---|
| EnTT | `third_party/entt` | 3.12.2 | ECS del motor |
| nlohmann/json | `third_party/nlohmann` | — | JSON del motor |
| minimp3 | `third_party/minimp3` | — | MP3 en el motor |
| stb_image | `src/hal/stb` | — | Imágenes e inflado de escenarios |
| genieutils | `third_party/genieutils` | Copia de sandsmark/genieutils, a su vez derivado de Tapsa/genieutils | Solo herramientas de datos (`dump_dat`); no entra en la APK |
| miniz, pcrio, zstr | `third_party/genieutils/extern` | Incluidos con genieutils | Dependencias de genieutils |
| Decodificador Indeo 5 | `src/hal/Indeo5*` | Basado en libavcodec de FFmpeg | Vídeos AVI |
| Glue Java de SDL 2 | `android/app/src/main/java/org/libsdl` | SDL 2.32.10 | Actividad de Android |

## Descargadas al compilar

| Componente | Versión | Lo descarga |
|---|---|---|
| SDL 2 | 2.32.10 | `android/fetch_deps.sh` |
| FreeType | 2.13.3 | `android/fetch_deps.sh` |
| Gradle | 8.13 | El wrapper |

## Herramientas instaladas en el equipo de desarrollo

| Herramienta | Versión |
|---|---|
| Android SDK | platforms 34, 35, 36 y 37.0; build-tools 34.0.0 a 36.1.0 |
| NDK | 28.2.13676358 (el que usa el proyecto) y 29.0.14206865 |
| CMake del SDK | 3.22.1, 3.30.5, 3.31.6 (el que usa el proyecto) |
| JDK | OpenJDK 21.0.10 (Android Studio) |
| Python | 3.14.2 |

Ninguna versión ha cambiado en este trabajo.

## Proyectos de referencia, no integrados

| Proyecto | Licencia | Último push | Uso |
|---|---|---|---|
| Zaydme/openaok | MIT | 2026-12-05 | Base del proyecto (`upstream`) |
| sandsmark/freeaoe | GPL-3.0 | 2022-12-08 | Solo consulta |
| SFTtech/openage | GPL-3.0 o posterior, con excepciones (GitHub lo marca como NOASSERTION) | 2026-12-17 | Solo consulta |
| heinezen/genieutils-1 | LGPL-3.0 | 2019-12-18 (último commit `e746b4809c`) | Fork de sandsmark/genieutils; la copia del repositorio ya cubre SWGB y CC |

No se ha copiado código de ninguno. Las condiciones están en [LICENSING.md](LICENSING.md).
