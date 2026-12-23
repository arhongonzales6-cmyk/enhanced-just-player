import re
import sys

RUTA = "app/src/main/java/com/brouken/player/PlayerActivity.java"

with open(RUTA, encoding="utf-8") as f:
    codigo = f.read()

# Hora actual, justo antes de "Termina a las ..." y con el mismo color
codigo, n = re.subn(
    r'text\.append\("Termina a las "\)',
    lambda m: 'text.append(android.text.format.DateFormat.getTimeFormat(this).format(new java.util.Date())).append("     Termina a las ")',
    codigo,
    count=1,
)

if n == 0:
    print("ERROR: no se encontro el texto Termina a las")
    sys.exit(1)

print("OK: hora actual junto a Termina a las")

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)
