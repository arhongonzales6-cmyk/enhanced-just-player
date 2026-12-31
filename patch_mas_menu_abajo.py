import re
import sys

RUTA = "app/src/main/java/com/brouken/player/PlayerActivity.java"

with open(RUTA, encoding="utf-8") as f:
    codigo = f.read()

codigo, n = re.subn(
    r'// Back closes an open menu first, returning to its icon',
    lambda m: '''// JPM: mantener presionado "abajo" no saca de la lista al llegar a la ultima opcion
        if (popover != null && popover.getVisibility() == View.VISIBLE
                && event.getKeyCode() == KeyEvent.KEYCODE_DPAD_DOWN && event.getRepeatCount() > 0) {
            final View enfocado = getCurrentFocus();
            if (enfocado != null && popoverList != null && enfocado.getParent() == popoverList
                    && popoverList.indexOfChild(enfocado) == popoverList.getChildCount() - 1) {
                return true;
            }
        }

        // Back closes an open menu first, returning to its icon''',
    codigo,
    count=1,
)

if n == 0:
    print("ERROR: no se encontro el lugar para el arreglo")
    sys.exit(1)

print("OK: abajo mantenido no sale de la lista")

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)
