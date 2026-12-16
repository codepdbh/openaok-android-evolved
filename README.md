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
- **App en español e inglés.** El idioma del juego depende de tu copia.

### Estado

| | |
|---|---|
| ✅ Funciona | Instalación, menús y partida en mapa aleatorio, en un Galaxy S25 Ultra y un Redmi Note 8 (a 60 fps al empezar la partida). |
| 🚧 *The Conquerors* | En marcha: civilizaciones, mapas, jugadores del ordenador y campañas. En el Redmi se han probado una partida nueva, el primer escenario de Atila y el autoguardado. |
| 🧪 Falta probar | Cada botón por separado, campañas completas, partidas largas, multijugador y otros teléfonos. |
| 🔜 Pendiente | Usar en el juego los perfiles del [editor de controles](docs/evolved/ANDROID_BUILD.md). |

Detalle en los [resultados de verificación](docs/evolved/BASELINE_TEST_RESULTS.md).

### Instalar

Todavía no hay un APK publicado: se compila desde el código. Necesitas:

- Un teléfono ARM64 con Android 10 o posterior y la depuración USB activada.
- Python 3, Git y JDK 21.
- Android SDK con plataforma 36, NDK 28.2.13676358 y CMake 3.31.6.

**1. Prepara los datos**, según lo que tengas:

```sh
# El CD completo, copiado en original_game_1999/
python android/package.py --out build

# Datos v3 ya preparados, en game/
python tools/evolved/migrate_game_data.py
```

La preparación desde el CD necesita además las herramientas que indica la [guía de Android](android/README.md).

Para *The Conquerors*, copia en `aoe/` el juego instalado con la expansión y, con los datos anteriores ya preparados, ejecuta:

```sh
python tools/evolved/prepare_conquerors.py
```

Copia después el contenido de `build/OpenAoC-data` en `aokandroidevolved/aoc`, en la memoria interna del teléfono.

**2. Compila, instala y copia los datos** con el teléfono conectado:

```sh
python tools/evolved/build_game_android.py --install --push-data
```

**3. Abre OpenAoK Evolved.** La primera vez comprueba los datos y después inicia el juego.

También puedes copiar a mano el contenido de `OpenAoK-data` en la carpeta `aokandroidevolved` de la memoria interna. En ese caso, la app te pedirá permiso para leerla.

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

Lo más útil ahora es probarlo en otros teléfonos. Abre un [issue](https://github.com/codepdbh/openaok-android-evolved/issues) con el modelo, la versión de Android y lo que ocurrió. Nunca subas archivos del juego.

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
- **App in Spanish and English.** The game's own language depends on your copy.

### Status

| | |
|---|---|
| ✅ Works | Installation, menus and a random map game, on a Galaxy S25 Ultra and a Redmi Note 8 (60 fps at the start of a game). |
| 🚧 *The Conquerors* | Under way: civilizations, maps, computer players and campaigns. Tried on the Redmi: a new game, Attila's first scenario and the autosave. |
| 🧪 Not tested yet | Each button on its own, whole campaigns, long games, multiplayer and other phones. |
| 🔜 To do | Use the [controls editor](docs/evolved/ANDROID_BUILD.md)'s profiles in the game. |

See the [test results](docs/evolved/BASELINE_TEST_RESULTS.md) for details (in Spanish).

### Install

There is no published APK yet, so you build it from source. You need:

- An ARM64 phone with Android 10 or later and USB debugging turned on.
- Python 3, Git and JDK 21.
- The Android SDK with platform 36, NDK 28.2.13676358 and CMake 3.31.6.

**1. Prepare the data**, depending on what you have:

```sh
# The full CD, copied into original_game_1999/
python android/package.py --out build

# v3 data you already prepared, in game/
python tools/evolved/migrate_game_data.py
```

Preparing from the CD also needs the tools listed in the [Android guide](android/README.md).

For *The Conquerors*, copy the installed game with the expansion into `aoe/` and, once the data above is ready, run:

```sh
python tools/evolved/prepare_conquerors.py
```

Then copy what is inside `build/OpenAoC-data` into `aokandroidevolved/aoc` on the phone's storage.

**2. Build, install and copy the data** with the phone connected:

```sh
python tools/evolved/build_game_android.py --install --push-data
```

**3. Open OpenAoK Evolved.** The first time, it checks the data and then starts the game.

You can also copy what is inside `OpenAoK-data` into the `aokandroidevolved` folder on the phone's storage by hand. The app will then ask for permission to read it.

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

Testing on other phones is the most useful help right now. Open an [issue](https://github.com/codepdbh/openaok-android-evolved/issues) with the model, the Android version and what happened. Never upload game files.

### Credits and license

The engine is the work of [Zaydme and contributors](https://github.com/Zaydme/openaok), under the [MIT license](LICENSE). See also the [third-party notices](THIRD_PARTY_NOTICES.md). *Age of Empires II* belongs to its owners; this project is not affiliated with them.
