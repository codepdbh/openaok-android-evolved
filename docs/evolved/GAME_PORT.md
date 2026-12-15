# Juego en Android

`OpenAoK Evolved` (`org.openaok.evolved`) es el motor de OpenAoK v0.7.1 con los cambios de este fork. El APK no contiene archivos del juego.

## Preparar, compilar e instalar

```powershell
python tools/evolved/migrate_game_data.py
python tools/evolved/build_game_android.py --install --push-data
```

1. La migración lee `game/` (datos v3), comprueba cada archivo por CRC y escribe `build/OpenAoK-data` (datos v4). No modifica el origen.
2. El script descarga SDL2 y FreeType, compila `android/` y deja el APK en `dist/OpenAoK-Evolved.apk`.
3. `--push-data` copia los datos a `aokandroidevolved`, en la memoria interna, y concede a la app el acceso a esa carpeta. Si el cable se corta, repetir la orden continúa donde quedó.

## La carpeta `aokandroidevolved`

El juego lee los datos directamente de esta carpeta, en la raíz de la memoria interna. También se puede llenar a mano con el contenido de `OpenAoK-data`.

| Contenido | Uso |
|---|---|
| `manifest.txt`, `version.txt`, `assets/`, `fonts/`, `original_game_1999/` | Datos del juego. |
| `SaveGame/`, `Profile/`, `Scenario/`, `Campaign/`, `AI/` | Partidas, opciones y archivos propios. Se conservan al desinstalar la app. |
| `arguments.txt` (opcional) | Opciones del motor, una por línea. Por ejemplo, `--fps` muestra los cuadros por segundo. |

- La app pide el acceso a todos los archivos la primera vez. Sin ese permiso puede usar una copia en su memoria privada.
- La primera vez comprueba cada archivo por CRC. Después solo comprueba los tamaños.
- Si ya había una copia en la memoria privada, la mueve a esta carpeta, la verifica y libera la anterior.

Para traer novedades del proyecto original: `git fetch upstream` y `git merge upstream/main`, con `upstream` apuntando a `https://github.com/Zaydme/openaok.git`.

## De datos v3 a v4

La copia local no incluye `EMPIRES2.CAB`, `EMPIRES2.DAT`, `LANGUAGE.DLL` ni `EMPIRES2.EXE`, necesarios para la preparación normal.

| Dato nuevo en v4 | Origen |
|---|---|
| `obstruction` | `interface.json` de v3, leído del DAT, para 468 unidades. Las otras 252 usan el valor por defecto del motor (2). |
| `shadows.json` | Recalculado desde `graphics.drs` con el extractor de upstream. Añade 3 gráficos. |
| `can_be_built_on` | **Deducido** por nombre: 2 tipos de tocón y 6 de escombros. |
| Gráficos de vuelo del halcón | **Deducidos** de un comentario de `dump_dat.cpp`: 846 y 1595. |
| `connections.json` | Vacío, como hace upstream sin la carpeta `DIRECTX`. El menú multijugador muestra solo la red local. |

Con un CD completo conviene usar `android/package.py`, que no deduce nada.

## Controles

Los gestos de upstream se mantienen: toque, mantener para ordenar, arrastre, dos dedos y pellizco. Durante la partida se añaden botones, que se ocultan en menús y diálogos.

| Botón | Acción |
|---|---|
| Aldeano, militar, centro urbano, alerta | Saltan al siguiente ocioso, al centro o al último aviso. |
| El toque da órdenes | Queda activado. Con unidades propias seleccionadas, un toque en el mapa es una orden inmediata. |
| Añadir | Mantiene Shift: suma a la selección y encola órdenes. |
| Grupos | Toque para elegir, mantener para asignar. |
| Lápiz | Elige botones (hasta 9 grupos, ir a la selección, eliminar), modo zurdo y contraste alto. |
| Cancelar | Aparece al colocar un edificio o elegir un objetivo. |

Los botones envían los atajos de teclado por defecto. Si se reasignan en las opciones del juego, dejan de coincidir.

## Cambios en el motor

`hal/Touch` e `InputManager` comunican a Android si hay partida, selección propia u orden pendiente. `src/ecs`, `src/ai`, `src/pathfinding` y `src/physics` no cambian.

`GameActivity` solo cuenta como ratón un dispositivo externo y activo. El Galaxy S25 Ultra declara un touchpad interno desactivado que activaba el desplazamiento por bordes.
