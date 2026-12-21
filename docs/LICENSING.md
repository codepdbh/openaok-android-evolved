# Licencias

## El código del proyecto

El código propio de OpenAoK y de Android Evolved está bajo licencia MIT
(`LICENSE`). Las partes de terceros conservan la suya; están listadas en
`THIRD_PARTY_NOTICES.md`.

## Qué se puede incorporar

| Origen | Licencia | ¿Se puede copiar código en el motor (MIT)? |
|---|---|---|
| MIT, BSD, zlib, Unlicense, CC0 | Permisivas | Sí, con su aviso de copyright |
| genieutils | LGPL-3.0 | Solo como biblioteca separada. Hoy solo lo usan las herramientas de PC, no la APK. Para enlazarla dentro de la APK habría que permitir sustituirla (por ejemplo como `.so` aparte) y publicar sus fuentes. |
| freeaoe | GPL-3.0 | No. Copiar su código obligaría a publicar todo el motor bajo GPL-3.0. Solo sirve de consulta del comportamiento de los formatos. |
| openage | GPL-3.0 o posterior | No, por el mismo motivo |
| Indeo 5 (de FFmpeg) | LGPL-2.1 o posterior | Ya presente, en archivos propios y con su aviso |

Antes de añadir cualquier componente: comprobar su licencia, anotar autor,
versión y origen en [DEPENDENCIES.md](DEPENDENCIES.md) y en
`THIRD_PARTY_NOTICES.md`, y conservar sus créditos.

## Datos de los juegos

Ningún archivo de *Age of Empires II* ni de *Star Wars: Galactic Battlegrounds*
está en el repositorio ni en las APK: gráficos, sonidos, música, textos,
campañas, escenarios, ejecutables, ni nada extraído de ellos. Cada jugador los
aporta desde su propia copia. `.gitignore` excluye sus carpetas, incluida
`Star Wars Galactic Battlegrounds/`.

Las pruebas que se publican solo usan archivos sintéticos fabricados en la
propia prueba (`tests/test_genie_formats.py`). Las comprobaciones con copias
reales se ejecutan en el equipo local y sus informes se escriben en `build/`,
que tampoco entra en Git.

## Contenido nuevo

Iconos, interfaz, unidades y escenas de demostración nuevas deben ser
originales: sin logotipos, personajes, nombres, facciones, campañas ni
ilustraciones de juegos comerciales. Los iconos de controles existentes
(`assets/evolved/controls`) se generan con geometría propia en
`tools/evolved/control_catalog.py`.
