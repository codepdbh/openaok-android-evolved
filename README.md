<p align="center">
  <img src="docs/public/images/logo.png" width="600" alt="OpenAoK">
</p>

<h1 align="center">OpenAoK Android Evolved</h1>

<p align="center">
  <b>Age of Empires II: The Age of Kings (1999) en tu teléfono Android.</b><br>
  <b>Age of Empires II: The Age of Kings (1999) on your Android phone.</b>
</p>

<p align="center">
  <a href="#español">Español</a> · <a href="#english">English</a> · <a href="https://github.com/Zaydme/openaok">OpenAoK original</a>
</p>

<p align="center">
  <img src="docs/public/images/phone-town.png" width="820" alt="OpenAoK en un teléfono Android / OpenAoK on an Android phone">
</p>

<p align="center"><sub>Imagen del proyecto original, sin los botones de este fork. / Image from the original project, without this fork's buttons.</sub></p>

## Español

Fork de [OpenAoK](https://github.com/Zaydme/openaok), el motor libre escrito desde cero por Zaydme y sus colaboradores. Parte de la versión 0.7.1.

> **No incluye archivos del juego.** Necesitas tu propia copia legal de *The Age of Kings* (1999) y, si quieres la expansión, de *The Conquerors* (2000).

### Prioridad: Android

Este fork prioriza el port de Android. El trabajo se centra en que el juego sea cómodo en una pantalla táctil y fácil de instalar en el teléfono.

El código para Windows, macOS, Linux, iOS, Switch y web se conserva del original, pero aquí no se prueba ni se desarrolla. Para esas plataformas, usa [OpenAoK](https://github.com/Zaydme/openaok).

### Qué añade

- **Dos juegos en una app:** *The Age of Kings* y *The Conquerors*. Si están los datos de los dos, la app pregunta a cuál quieres jugar.
- **Botones en partida:** aldeano y militar ociosos, centro urbano, última alerta, grupos y cancelar.
- **Órdenes con un toque:** un botón que, activado, permite dar órdenes tocando el mapa, sin mantener pulsado.
- **Botones configurables:** elige cuáles ver, con modo zurdo y alto contraste.
- **Datos en una carpeta visible:** el juego lee `aokandroidevolved` en la memoria interna, y ahí guarda también tus partidas.
- **Conversión de datos v3 a v4:** aprovecha datos ya preparados si te faltan archivos del CD.
- **Selector de idioma:** la app está en español e inglés. Los juegos, en los idiomas que [añadas a tus datos](#otros-idiomas).
- **Informes de problemas:** la app guarda el registro de la partida, deja escrito un issue de GitHub o lo comparte como archivo.

### Estado

| | |
|---|---|
| ✅ Funciona | Instalación, menús y partida en mapa aleatorio, en un Galaxy S25 Ultra y un Redmi Note 8 (a 60 fps al empezar la partida). |
| 🚧 *The Conquerors* | En marcha: civilizaciones, mapas, jugadores del ordenador y campañas. En el Redmi se han probado una partida nueva, el primer escenario de Atila y el autoguardado. |
| 🧪 Falta probar | Cada botón por separado, campañas completas, partidas largas, multijugador y otros teléfonos. |
| 🔜 Pendiente | Usar en el juego los perfiles del [editor de controles](docs/evolved/ANDROID_BUILD.md). |

Detalle en los [resultados de verificación](docs/evolved/BASELINE_TEST_RESULTS.md).

### Instalar

Descarga el APK de la [página de versiones](https://github.com/codepdbh/openaok-android-evolved/releases):

| Archivo | Para |
|---|---|
| `OpenAoK-Evolved-…-arm64.apk` | Teléfonos ARM64 con Android 10 o posterior: casi todos los actuales. |
| `OpenAoK-Evolved-…-32bit-experimental.apk` | Teléfonos ARM de 32 bits con Android 10 o posterior. **Experimental: compila, pero no se ha probado en ningún teléfono.** |

El APK no incluye los juegos: prepara los datos con los pasos 1 y 2 y [cópialos a mano](#copiar-los-datos-a-mano), o compila tú mismo la app con el paso 3. Necesitas:

- Python 3 y Git.
- Solo para compilar: la depuración USB activada en el teléfono, JDK 21 y Android SDK con plataforma 36, NDK 28.2.13676358 y CMake 3.31.6.

**1. Prepara *The Age of Kings*.** El resultado queda en `build/OpenAoK-data`. Elige según lo que tengas:

```sh
# El CD completo, copiado en original_game_1999/
python android/package.py --out build

# Datos v3 ya preparados, en game/
python tools/evolved/migrate_game_data.py
```

La preparación desde el CD necesita además las herramientas que indica la [guía de Android](android/README.md).

**2. Prepara *The Conquerors*** (opcional). Copia en `aoe/` la carpeta del juego instalado con la expansión: la que contiene `Data`, `empires2.exe` y `age2_x1`. El resultado queda en `build/OpenAoC-data`:

```sh
python tools/evolved/prepare_conquerors.py
```

Este paso toma las fuentes de los datos del paso 1. También añade a cada juego su icono original (`icon.png`) y la imagen de su menú (`art.png`), sacados de tu copia.

**3. Compila, instala y copia los datos** con el teléfono conectado. Copia los juegos que tengas preparados:

```sh
python tools/evolved/build_game_android.py --install --push-data
```

**4. Abre OpenAoK Evolved.** La primera vez comprueba los datos. Si están los dos juegos, pregunta a cuál quieres jugar.

#### Copiar los datos a mano

El juego instalado o el CD, copiados tal cual, no sirven: copia las carpetas preparadas en los pasos 1 y 2.

| Juego | Copia todo lo que hay dentro de | En la memoria interna, en |
|---|---|---|
| *The Age of Kings* | `build/OpenAoK-data` | `aokandroidevolved` |
| *The Conquerors* | `build/OpenAoC-data` | `aokandroidevolved/aoc` |

Debe quedar así:

```text
aokandroidevolved/
├── assets/  build/  fonts/  original_game_1999/
├── manifest.txt  version.txt  icon.png  art.png
└── aoc/
    ├── assets/  build/  fonts/  original_game_1999/
    └── manifest.txt  version.txt  icon.png  art.png  edition.txt
```

- Cada juego funciona sin el otro. No mezcles sus archivos.
- Las partidas se guardan en `SaveGame` y en `aoc/SaveGame`. No borres esas carpetas al actualizar los datos.
- La app te pedirá permiso para leer la carpeta y dejará en ella un `LEEME.txt` con estas instrucciones.

#### Otros idiomas

Los textos y las voces son archivos del juego, así que cada idioma sale de una copia en ese idioma. Con los datos ya preparados, ejecuta:

```sh
python tools/evolved/add_language.py CARPETA
```

`CARPETA` es el juego instalado en ese idioma. Para los textos basta con sus archivos `language.dll`, `language_x1.dll` y `language_x1_p1.dll`. Copia después los datos al teléfono otra vez y elige el idioma en la app.

Más información en la [guía del juego en Android](docs/evolved/GAME_PORT.md).

### Controles táctiles

| Gesto | Acción |
|---|---|
| Tocar | Seleccionar; con el botón de órdenes activo y unidades propias seleccionadas, dar una orden |
| Mantener pulsado | Clic derecho |
| Arrastrar un dedo | Seleccionar varias unidades |
| Arrastrar dos dedos | Mover el mapa |
| Pellizcar | Acercar o alejar |
| Tocar un grupo / mantenerlo | Elegir el grupo / asignarlo |

### Colaborar

Lo más útil ahora es probarlo en otros teléfonos. Si algo falla, pulsa **Informar de un problema** en la app: abre un [issue](https://github.com/codepdbh/openaok-android-evolved/issues) ya escrito, con el modelo, la versión y el registro. Adjunta el archivo que deja en Descargas. Nunca subas archivos del juego.

### Créditos y licencia

El motor es obra de [Zaydme y sus colaboradores](https://github.com/Zaydme/openaok), con [licencia MIT](LICENSE). Consulta también los [avisos de terceros](THIRD_PARTY_NOTICES.md). *Age of Empires II* pertenece a sus titulares; este proyecto no está afiliado a ellos.

---

## English

A fork of [OpenAoK](https://github.com/Zaydme/openaok), the open-source engine written from scratch by Zaydme and contributors. It is based on version 0.7.1.

> **No game files are included.** You need your own legal copy of *The Age of Kings* (1999) and, for the expansion, of *The Conquerors* (2000).

### Priority: Android

This fork puts the Android port first. The work goes into making the game comfortable on a touch screen and easy to install on a phone.

The Windows, macOS, Linux, iOS, Switch and web code is kept from the original, but it is neither tested nor developed here. For those platforms, use [OpenAoK](https://github.com/Zaydme/openaok).

### What it adds

- **Two games in one app:** *The Age of Kings* and *The Conquerors*. With the data of both in place, the app asks which one to play.
- **In-game buttons:** idle villager and military, town center, last alert, groups and cancel.
- **One-tap orders:** a button that, while on, lets you give orders by tapping the map, with no need to hold.
- **Configurable buttons:** choose which ones to show, with left-handed and high-contrast modes.
- **Data in a folder you can reach:** the game reads `aokandroidevolved` on the phone's storage and keeps your saved games there too.
- **Data conversion from v3 to v4:** reuses data you already prepared if some CD files are missing.
- **Language choice:** the app is in Spanish and English; the games, in the languages you [add to your data](#other-languages).
- **Problem reports:** the app keeps the game's log, and writes a GitHub issue with it or shares it as a file.

### Status

| | |
|---|---|
| ✅ Works | Installation, menus and a random map game, on a Galaxy S25 Ultra and a Redmi Note 8 (60 fps at the start of a game). |
| 🚧 *The Conquerors* | Under way: civilizations, maps, computer players and campaigns. Tried on the Redmi: a new game, Attila's first scenario and the autosave. |
| 🧪 Not tested yet | Each button on its own, whole campaigns, long games, multiplayer and other phones. |
| 🔜 To do | Use the [controls editor](docs/evolved/ANDROID_BUILD.md)'s profiles in the game. |

See the [test results](docs/evolved/BASELINE_TEST_RESULTS.md) for details (in Spanish).

### Install

Download the APK from the [releases page](https://github.com/codepdbh/openaok-android-evolved/releases):

| File | For |
|---|---|
| `OpenAoK-Evolved-…-arm64.apk` | ARM64 phones with Android 10 or later: nearly all current ones. |
| `OpenAoK-Evolved-…-32bit-experimental.apk` | 32-bit ARM phones with Android 10 or later. **Experimental: it builds, but it has not been tested on any phone.** |

The APK does not include the games: prepare the data with steps 1 and 2 and [copy it by hand](#copying-the-data-by-hand), or build the app yourself with step 3. You need:

- Python 3 and Git.
- Only to build: USB debugging turned on in the phone, JDK 21 and the Android SDK with platform 36, NDK 28.2.13676358 and CMake 3.31.6.

**1. Prepare *The Age of Kings*.** The result goes to `build/OpenAoK-data`. Choose by what you have:

```sh
# The full CD, copied into original_game_1999/
python android/package.py --out build

# v3 data you already prepared, in game/
python tools/evolved/migrate_game_data.py
```

Preparing from the CD also needs the tools listed in the [Android guide](android/README.md).

**2. Prepare *The Conquerors*** (optional). Copy the folder of the installed game with the expansion into `aoe/`: the one that holds `Data`, `empires2.exe` and `age2_x1`. The result goes to `build/OpenAoC-data`:

```sh
python tools/evolved/prepare_conquerors.py
```

This step takes the fonts from step 1's data. It also gives each game its original icon (`icon.png`) and the picture of its menu (`art.png`), taken from your copy.

**3. Build, install and copy the data** with the phone connected. It copies whichever games you have prepared:

```sh
python tools/evolved/build_game_android.py --install --push-data
```

**4. Open OpenAoK Evolved.** The first time, it checks the data. With both games there, it asks which one to play.

#### Copying the data by hand

The installed game or the CD, copied as they are, will not work: copy the folders prepared in steps 1 and 2.

| Game | Copy everything inside | Into this folder on the phone's storage |
|---|---|---|
| *The Age of Kings* | `build/OpenAoK-data` | `aokandroidevolved` |
| *The Conquerors* | `build/OpenAoC-data` | `aokandroidevolved/aoc` |

It should look like this:

```text
aokandroidevolved/
├── assets/  build/  fonts/  original_game_1999/
├── manifest.txt  version.txt  icon.png  art.png
└── aoc/
    ├── assets/  build/  fonts/  original_game_1999/
    └── manifest.txt  version.txt  icon.png  art.png  edition.txt
```

- Each game works without the other. Do not mix their files.
- Saved games are kept in `SaveGame` and `aoc/SaveGame`. Do not delete those folders when you update the data.
- The app will ask for permission to read the folder, and leaves a `README.txt` in it with these instructions.

#### Other languages

The texts and voices are files of the game, so each language comes from a copy in that language. Once the data is ready, run:

```sh
python tools/evolved/add_language.py FOLDER
```

`FOLDER` is the game installed in that language. For the texts, its `language.dll`, `language_x1.dll` and `language_x1_p1.dll` are enough. Then copy the data to the phone again and choose the language in the app.

There is more in the [Android game guide](docs/evolved/GAME_PORT.md) (in Spanish).

### Touch controls

| Gesture | Action |
|---|---|
| Tap | Select; with the order button on and your own units selected, give an order |
| Hold | Right click |
| Drag one finger | Select several units |
| Drag two fingers | Scroll the map |
| Pinch | Zoom in or out |
| Tap a group / hold it | Select the group / assign it |

### Contributing

Testing on other phones is the most useful help right now. If something fails, tap **Report a problem** in the app: it opens an [issue](https://github.com/codepdbh/openaok-android-evolved/issues) already written, with the model, the version and the log. Attach the file it leaves in Downloads. Never upload game files.

### Credits and license

The engine is the work of [Zaydme and contributors](https://github.com/Zaydme/openaok), under the [MIT license](LICENSE). See also the [third-party notices](THIRD_PARTY_NOTICES.md). *Age of Empires II* belongs to its owners; this project is not affiliated with them.
