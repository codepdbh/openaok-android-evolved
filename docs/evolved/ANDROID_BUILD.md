# Compilar el editor Android

Requiere Python 3.11 o posterior, JDK con `javac` y `keytool`, plataforma Android 35 y Build Tools 36.0.0. El editor utiliza API 30 como mínimo para consultar márgenes de barras del sistema y recortes de pantalla con WindowInsets.

```powershell
python -m pip install -r tools/evolved/requirements.txt
python tools/evolved/generate_control_assets.py
python tools/evolved/build_controls_android.py
```

El script usa `ANDROID_HOME`, `ANDROID_SDK_ROOT` o el SDK local de Windows. También admite `--sdk` y `--debug-keystore`. La salida está en `dist/` y contiene una compilación firmada con la clave de depuración local y una compilación sin firma. Los binarios contienen DEX y recursos originales. El editor funciona mediante Android Runtime.

```powershell
adb devices -l
adb -s SERIAL install -r dist/Evolved-Controls-debug.apk
adb -s SERIAL shell am start -W -n org.openaok.evolved.controls/.ControlsActivity
```
