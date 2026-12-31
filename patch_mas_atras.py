import re
import sys

RUTA = "app/src/main/java/com/brouken/player/PlayerActivity.java"

with open(RUTA, encoding="utf-8") as f:
    codigo = f.read()

# Atras: si el menu de reproduccion esta visible, se oculta (aunque este en pausa)
codigo, n = re.subn(
    r'(case KeyEvent\.KEYCODE_BACK:\s*if \(isTvBox\) \{\s*if \(controllerVisible && player != null) && player\.isPlaying\(\)\) \{',
    lambda m: m.group(1) + ') {',
    codigo,
    count=1,
)

if n == 0:
    print("ERROR: no se encontro el codigo del boton atras")
    sys.exit(1)

print("OK: atras oculta el menu de reproduccion tambien en pausa")

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)
