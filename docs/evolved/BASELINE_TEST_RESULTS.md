# Resultados de verificación

| Componente | Entorno | Resultado |
|---|---|---|
| Generación y validación gráfica | Windows, Python 3.14, Pillow 12.3, resvg-py 0.5 | 167 controles, atlas, 18 layouts y vistas previas verificados. Se compararon SVG y PNG y se revisaron transparencia, duplicados, margen y solapamientos. |
| Inventario | Fixture sintético en Windows | Se verificaron rutas Unicode, espacios y paréntesis, exclusión de assets y lectura del marcador de versión. |
| Compilación del editor | JDK 26, SDK 35, Build Tools 36.0.0 | APK de depuración firmada con clave local y APK sin firma. La verificación de firma de depuración pasó. |
| Instalación y arranque | Samsung SM-S938B, ARM64, Android 17/API 37 | ADB confirmó instalación y arranque. Se observó el tablero y se abrió el diálogo para reasignar un acceso. |
| Persistencia | Mismo dispositivo Android | Confirmado a través de preferencias tras detener y volver a abrir la aplicación. Se conservó el intercambio de alimento y madera, el modo zurdo y el contraste alto. |
| Storage Access Framework | Mismo dispositivo Android | Se abrió el selector de exportación. La escritura y la reimportación del archivo quedan sin verificación integral. |
| Migración de datos v3 a v4 | Windows, Python 3.14 | 822 archivos de origen verificados por CRC. Resultado: 823 archivos, 371 MB. Cinco pruebas unitarias con datos sintéticos. |
| Motor OpenAoK | APK Release, NDK 28.2, Samsung SM-S938B | Compila. Instaló los datos sin intervención, abrió los menús e inició una partida en Arabia a 2340x1080. Se usaron la cámara, la selección y la construcción de un edificio. |
| Botones táctiles en partida | Mismo dispositivo | Se muestran en partida. Falta probar uno por uno las órdenes con un toque, Shift, la asignación de grupos, Cancelar y el diálogo del lápiz. |
| Versión con 5 filas de botones y filtro de touchpad | Mismo dispositivo | Compilada e instalada. Falta probarla en partida. |
| Suite `--verify` del motor | Ubuntu 24.04, GCC 13 | **Sin completar.** GCC 13 detiene la compilación por avisos `-Warray-bounds` tratados como errores, en archivos del original sin cambios. Este fork no modifica `src/ecs`, `src/ai`, `src/pathfinding` ni `src/physics`. Los datos migrados quedan sin contrastar con la suite. |
| Campañas, guardado, red y rendimiento | Android | Sin probar. |

Validar los gráficos tarda aproximadamente un segundo en este escritorio. Este resultado corresponde a archivos y layouts. Los APK, sumas y metadatos están en `dist/`.
