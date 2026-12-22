import re
import sys

CARPETA = "app/src/main/java/com/brouken/player/"
PREFS = CARPETA + "Prefs.java"

errores = []

# =====================================================================
# Prefs.java: al abrir la app, no reanudar el ultimo video visto
# =====================================================================
with open(PREFS, encoding="utf-8") as f:
    codigo = f.read()

codigo, n1 = re.subn(
    r'if \(mSharedPreferences\.contains\(PREF_KEY_MEDIA_URI\)\)\s*mediaUri = Uri\.parse\(mSharedPreferences\.getString\(PREF_KEY_MEDIA_URI, null\)\);',
    '// JPM: no reanudar el ultimo video al abrir la app',
    codigo,
)
codigo, n2 = re.subn(
    r'if \(mSharedPreferences\.contains\(PREF_KEY_MEDIA_TYPE\)\)\s*mediaType = mSharedPreferences\.getString\(PREF_KEY_MEDIA_TYPE, null\);',
    '// JPM: tampoco el tipo del ultimo video',
    codigo,
)
if n1 == 0 or n2 == 0:
    errores.append("No se encontro donde se carga el ultimo video")
else:
    print("OK: la app abre sin reanudar el ultimo video")

with open(PREFS, "w", encoding="utf-8") as f:
    f.write(codigo)

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)
