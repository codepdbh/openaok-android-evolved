# Resultados de verificación

| Componente | Entorno | Resultado |
|---|---|---|
| Generación y validación gráfica | Windows, Python 3.14, Pillow 12.3, resvg-py 0.5 | 167 controles, atlas, 18 layouts y vistas previas verificados. Se compararon SVG y PNG y se revisaron transparencia, duplicados, margen y solapamientos. |
| Inventario | Fixture sintético en Windows | Se verificaron rutas Unicode, espacios y paréntesis, exclusión de assets y lectura del marcador de versión. |
| Compilación del editor | JDK 26, SDK 35, Build Tools 36.0.0 | APK de depuración firmada con clave local y APK sin firma. La verificación de firma de depuración pasó. |
| Instalación y arranque | Samsung SM-S938B, ARM64, Android 17/API 37 | ADB confirmó instalación y arranque. Se observó el tablero y se abrió el diálogo para reasignar un acceso. |
| Persistencia | Mismo dispositivo Android | Confirmado a través de preferencias tras detener y volver a abrir la aplicación. Se conservó el intercambio de alimento y madera, el modo zurdo y el contraste alto. |
| Storage Access Framework | Mismo dispositivo Android | Se abrió el selector de exportación. La escritura y la reimportación del archivo quedan sin verificación integral. |
| Motor OpenAoK | Checkout v0.7.1 | Auditoría estática. Sin compilación local del motor ni ejecución de `--verify`, partidas o campañas. |

Validar los gráficos tarda aproximadamente un segundo en este escritorio. Este resultado corresponde a archivos y layouts. Los APK, sumas y metadatos están en `dist/`.
