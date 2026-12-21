# Compatibilidad de formatos Genie

Comparación medida entre la generación 5.7 (*Age of Empires II*, *The
Conquerors*) y la 5.9 (*Star Wars: Galactic Battlegrounds* y *Clone
Campaigns*), sobre copias de cada juego y con `tools/inspection/`. Lo que no
figura aquí no se ha comprobado.

```sh
python tools/inspection/genie_inspect.py CARPETA --out INFORME.json [--quick] [--dump-dat RUTA/dump_dat]
python -m unittest tests.test_genie_formats
```

## Resumen

| Formato | 5.7 (AoK, AoC) | 5.9 (SWGB, CC) | ¿Iguales? |
|---|---|---|---|
| Cabecera DRS | Copyright de 40 bytes, versión `1.00`, tipo `tribe`; 64 bytes | Copyright de 60 bytes, versión `1.00`, tipo `swbg`; 84 bytes | **No** |
| Tablas DRS | `bina`, `slp`, `wav`: (id, offset, tamaño) | Las mismas | Sí |
| SLP | `2.0N` | `2.0N` (4.873 SLP, todas las filas recorridas sin error) | Sí |
| WAV dentro de DRS | RIFF PCM | RIFF PCM (3.682 sin error) | Sí |
| Dat | Deflate sin cabecera, `VER 5.7` | Deflate sin cabecera, `VER 5.9` | **No**: otra estructura |
| LANGUAGE.DLL | PE32, tabla de cadenas | PE32, tabla de cadenas (11.114 + 2.041 textos) | Sí |
| Campaña | `1.00`, nombre de 256 bytes, tabla de 520 bytes por escenario | Igual (`.cp1` en la edición base, `.cpx` en CC) | Sí |
| Escenario | Exterior `1.18`/`1.21`; datos de jugador `1.20`/`1.22` | Exterior `1.21`; datos de jugador `1.22` (CC) y `1.30` (base) | **No** por dentro |
| Paletas sueltas | — | JASC-PAL de 256 colores | — |
| Música y voces | WAV y MP3 | MP3 (2.543) | — |

## DRS

La cabecera tiene el texto de copyright, la versión (4 bytes), el tipo
(12 bytes), el número de tablas y el offset del primer archivo. Solo cambia la
longitud del copyright:

| Generación | Copyright | Tamaño de la cabecera | Tipo |
|---|---|---|---|
| 5.7 | 40 bytes, "Copyright (c) 1997 Ensemble Studios." | 64 | `tribe` |
| 5.9 | 60 bytes, "Copyright (c) 2001 LucasArts Entertainment Company LLC" | 84 | `swbg` |

El lector no supone ninguna de las dos: prueba cada longitud conocida y se
queda con la que da una versión `N.NN` y tablas que caben en el archivo. Si no
encaja ninguna o encajan las dos, falla. Leído con la disposición de 40 bytes,
un DRS de SWGB da una versión `"nt C"` y ninguna tabla. Por eso
`tools/data/slp.py`, que solo conoce la de 40 bytes, no sirve tal cual para SWGB.

| Archivo SWGB | Tablas | Archivo CC | Tablas |
|---|---|---|---|
| `GRAPHICS.DRS` | 3.243 slp | `graphics_x1.drs` | 1.357 slp |
| `INTERFAC.DRS` | 125 bina, 191 slp, 50 wav | `interfac_x1.drs` | 15 bina, 42 slp, 2 wav |
| `SOUNDS.DRS` | 2.369 wav | `sounds_x1.drs` | 1.261 wav |
| `TERRAIN.DRS` | 38 slp | `terrain_x1.drs` | 2 slp |
| `GAMEDATA.DRS` | 97 bina | `gamedata_x1.drs` | 105 bina |

## Dat

Los dos dat de la generación 5.9 dicen `VER 5.9`. El texto de versión no
distingue la edición base de Clone Campaigns: lo hace el nombre del archivo
(`genie.dat` frente a `genie_x1.dat`), y genieutils necesita saberlo
(`GV_SWGB` o `GV_CC`). `dump_dat` los admite como `swgb` y `clones`.

Lectura completa con genieutils, escribiendo de nuevo el dat y comparándolo con
el original descomprimido:

| Dat | Civ. | Unidades | Tecnologías | Efectos | Gráficos | Sonidos | Terrenos | Ida y vuelta |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `GENIE.DAT` (swgb) | 7 | 1.459 | 537 | 526 | 7.315 | 973 | 55 | Mismos valores |
| `genie_x1.dat` (clones) | 9 | 1.596 | 593 | 610 | 10.611 | 1.430 | 55 | Mismos valores |
| `empires2.dat` (aok) | 14 | 750 | 426 | 438 | 5.577 | 496 | 32 | Idéntico |
| `empires2_x1_p1.dat` (conquerors) | 19 | 866 | 460 | 514 | 7.367 | 506 | 42 | Idéntico |

"Mismos valores": el archivo reescrito mide lo mismo, y los únicos bytes que
cambian (10.613 y 16.822) están detrás del cero final de nombres de longitud
fija, donde el original conserva restos que genieutils escribe como ceros. Es
lo que comprueba `--dump-dat`. Con estas cifras, los dat de la generación 5.9
tienen 55 terrenos frente a 32 y 42, más unidades por civilización y campos
que la 5.7 no tiene (genieutils los lee cuando la versión es `GV_SWGB` o
posterior).

## Escenarios

Las 57 misiones de las campañas de SWGB tienen la versión exterior `1.21`,
igual que parte de las de AoC. Su cuerpo comprimido empieza con la versión de
los datos de jugador:

| Origen | Exterior | Datos de jugador | Escenarios |
|---|---|---|---:|
| AoC, campañas de AoK | 1.18 | 1.20 | 31 |
| AoC, campañas de The Conquerors | 1.21 | 1.22 | 26 |
| SWGB, edición base (`.cp1`) | 1.21 | 1.30 | 14 |
| SWGB, Clone Campaigns (`.cpx`) | 1.21 | 1.22 | 43 |

El lector del motor (`src/scenario`) lee las 57 de AoC y rechaza las 57 de
SWGB: 43 con "an impossible number of units" y 14 con "no separator before the
victory conditions". Aunque compartan versiones con AoC, la disposición de los
datos de SWGB después de las cabeceras es otra. El inspector solo lee las
cabeceras y la versión de los datos de jugador; los bloques de jugadores,
unidades y disparadores de SWGB no se leen.

## Errores ante archivos dañados o desconocidos

Cada lector comprueba tamaños y offsets antes de leerlos y lanza
`FormatError` con el tipo de archivo, el problema y el byte donde está. Las
pruebas lo verifican con archivos sintéticos truncados, con tablas fuera del
archivo, con ids repetidos, con filas SLP que no cubren su anchura o sin
final, con comandos desconocidos, con versiones de SLP que no son 2.0N, con
paletas incompletas, con WAV cortados y con dat que no están comprimidos.
