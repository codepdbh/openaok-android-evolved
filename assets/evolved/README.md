# Recursos visuales Evolved

Los SVG usan una cuadrícula de 48 unidades y se generan a partir de geometría original en `tools/evolved/control_catalog.py`. El catálogo asocia cada identificador a sus archivos y conserva alias para las acciones compartidas. Las vistas previas usan terreno esquemático generado.

- `controls/source/svg/` contiene los SVG editables por categoría.
- `controls/png/` contiene exportaciones RGBA de 64, 128, 256 y 512 px. Las variantes de contraste alto y de estado se exportan a 128 px.
- `controls/atlas/` contiene un atlas RGBA de celdas de 128 px, con margen transparente de 2 px y coordenadas en píxeles.
- `controls/layouts/` contiene 18 perfiles de vista en unidades dp. El manifiesto usa `art_only` para indicar que el icono carece de enlace al motor.
- `controls/themes/` y `controls/previews/` contienen paletas y vistas de referencia.

El editor copia al APK el manifiesto, los layouts y dos juegos de iconos de 128 px. Para cambiar la geometría exportada de forma reproducible, edita el catálogo fuente y ejecuta nuevamente el generador.
