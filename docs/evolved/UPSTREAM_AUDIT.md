# Auditoría de OpenAoK

Se fijó `v0.7.1` al commit `3dc1c63ed82e382354f951720b1e800c0f575f91`, la etiqueta de versión más reciente devuelta por Git al consultar el remoto. El código de referencia vive en `upstream/` como checkout independiente y conserva su licencia MIT y sus avisos. [Releases de OpenAoK](https://github.com/Zaydme/openaok/releases)

| Área | Evidencia en v0.7.1 | Verificación local |
|---|---|---|
| Simulación | `core/FixedPoint.h`, `ecs/Simulation.cpp`, `core/CommandQueue.h`. C++20, EnTT 3.12.2, punto fijo 32.32 y simulación a 60 Hz. | Inspección de fuentes y documentación. |
| Entrada | `core/InputManager.cpp`, `core/Hotkeys.cpp`, `hal/Touch.cpp`. Selección, cámara, grupos, hotkeys y eventos SDL2. Las órdenes pasan por `ecs/Orders`. | Inspección de fuentes y documentación. |
| Renderizado | `src/rendering/` mantiene sprites, composición del mapa y UI. `UIRenderer` construye la cuadrícula de comandos y deriva disponibilidad y costes de la selección y los datos. | Inspección de fuentes. |
| IA y movimiento | `src/ai/` interpreta scripts y `src/pathfinding/Pathfinder.cpp` implementa la búsqueda de caminos. La hoja de ruta señala margen de mejora en persecución y economía naval de la IA. | Inspección de fuentes y documentación. |
| Datos | `tools/data/prepare_data.py` valida `VER 5.7`. `dump_dat.cpp` selecciona `genie::GV_AoK` y consume genieutils vendorizado. El manifiesto de datos usa versión 4. | Comparación con el marcador local de versión 3. |
| Campañas y editor | `src/scenario/`, `src/screens/Campaigns.cpp`, `src/editor/` y `src/save/Save.cpp`. Upstream documenta escenarios, campañas, editor, guardado y partidas grabadas. | Inspección documental y de fuentes. |
| Red | `src/net/Lockstep.cpp`, `src/net/Lobby.cpp`, `src/screens/Multiplayer.cpp`. Upstream documenta LAN y conexión por dirección con chat y sala. | Inspección documental y de fuentes. |
| Android | Gradle con SDK 36, NDK 28.2.13676358 y CMake 3.31.6. JNI empaqueta `libmain.so` para ARM64 a partir del mismo árbol C++, SDL2 2.32.10 y FreeType 2.13.3. | Inventario de SDK local e inspección de la configuración. |
| Pruebas | `tools/check_determinism.sh` compila y lanza `--verify 3000` contra escenarios y un hash esperado. Upstream documenta la preparación previa desde el CD. | Sin ejecución local de la suite del motor. |

La documentación de la etiqueta ubica The Conquerors en la hoja de ruta y enumera trabajo sobre DAT, archivos, escenarios, reglas y campañas. [Hoja de ruta de v0.7.1](https://github.com/Zaydme/openaok/blob/v0.7.1/docs/development/roadmap.md)

Referencias consultadas para situar las dependencias, el flujo de datos y el patrón de un proyecto Android Evolved. El kit usa su propia cadena de generación y un proyecto Android independiente. [openage](https://github.com/SFTtech/openage) · [genieutils](https://github.com/sandsmark/genieutils) · [EnTT](https://github.com/skypjack/entt) · [SDL](https://github.com/libsdl-org/SDL) · [HOTD2RE Android Evolved](https://github.com/codepdbh/hotd2re-android-evolved)
