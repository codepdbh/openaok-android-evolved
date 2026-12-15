# Inventario de datos locales

`python scripts/audit_game.py` inspecciona el workspace y reporta candidatos, extensiones de medios y marcadores de paquetes preparados. Omite `assets/`, `upstream/` y enlaces de directorio. El resultado identifica candidatos por nombre y estructura.

| Hallazgo | Resultado |
|---|---|
| Distribución local | `OpenAoK.nro` y carpeta `game/`. |
| Datos preparados | `game/manifest.txt` y `game/version.txt` con valor 3. |
| Directorio asociado a 1999 | `game/original_game_1999/` contiene `GAME`, `SYSTEM` y `GOODIES`. |
| Medios del inventario | Se observó un `.SCN` de demostración. La búsqueda incluyó `.DAT`, `.DRS`, `.CAB`, ISO y BIN/CUE, sin coincidencias adicionales. |
| The Conquerors | Sin carpeta ni medio identificado en el workspace. |
| Datos requeridos por el checkout | `tools/data/prepare_data.py` de v0.7.1 indica la versión de paquete 4 y DAT `VER 5.7`. |

El inventario dejó los archivos locales en su sitio. La presencia de un marcador de paquete acredita la versión declarada del conjunto. El script inspecciona nombres y tamaños de los medios.
