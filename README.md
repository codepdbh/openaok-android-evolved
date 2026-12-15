# OpenAoK Android Evolved

*Age of Empires II: The Age of Kings* (1999) en Android ARM64, con el motor libre [OpenAoK](https://github.com/Zaydme/openaok) v0.7.1 y controles táctiles propios.

**No incluye archivos del juego.** Necesitas los datos preparados desde tu propia copia.

## Qué añade

- Botones táctiles en partida: unidades ociosas, centro urbano, alertas, grupos, órdenes con un toque y modo zurdo.
- Instalación automática de los datos, con verificación por CRC, y textos de la app en español e inglés.
- Conversión de datos preparados v3 a v4, para copias sin los archivos originales del CD.
- Corrección del desplazamiento por bordes en teléfonos que declaran un touchpad interno.

## Uso

```powershell
python tools/evolved/migrate_game_data.py
python tools/evolved/build_game_android.py --install --push-data
```

Requisitos, controles y preparación de datos: [guía del juego en Android](docs/evolved/GAME_PORT.md). Estado y pruebas: [resultados](docs/evolved/BASELINE_TEST_RESULTS.md).

## Contenido

| Ruta | Contenido |
|---|---|
| `patches/` | Cambios sobre OpenAoK v0.7.1. |
| `tools/evolved/` | Migración de datos, compilación del juego y generación de iconos. |
| `assets/evolved/` | 167 iconos originales y sus layouts. [Catálogo](assets/evolved/controls/previews/contact_sheet.png) |
| `android/controls/` | Editor independiente de perfiles táctiles. [Compilación](docs/evolved/ANDROID_BUILD.md) |

## Créditos y licencias

OpenAoK es obra de Zaydme y sus colaboradores, con licencia MIT. Los avisos de terceros están en [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Age of Empires II pertenece a sus titulares; este proyecto no está afiliado a ellos.
