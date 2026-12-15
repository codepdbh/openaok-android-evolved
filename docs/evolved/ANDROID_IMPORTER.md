# Importación de perfiles y flujo upstream

El editor usa `ACTION_OPEN_DOCUMENT` y `ACTION_CREATE_DOCUMENT` del Storage Access Framework para perfiles JSON v1. La lectura tiene un límite de 32 KiB. Antes de sustituir el perfil, valida relación de aspecto, nombre de perfil, opciones, cantidad de posiciones, identificadores conocidos y ausencia de duplicados. La aplicación guarda el resultado en preferencias privadas.

Upstream ofrece un flujo diferente para datos de juego. `android/package.py` prepara los datos en el ordenador y genera un manifiesto y un marcador de versión. `CopyActivity` elige una carpeta mediante SAF, recorre documentos y comprueba los archivos frente al manifiesto antes de iniciar `GameActivity`. El checkout conserva esa implementación. [Guía Android de v0.7.1](https://github.com/Zaydme/openaok/blob/v0.7.1/android/README.md)
