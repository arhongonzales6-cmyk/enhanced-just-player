import os
import re
import sys

LAYOUT = "app/src/main/res/layout/exo_player_control_view.xml"
PLAYER = "app/src/main/java/com/brouken/player/PlayerActivity.java"
ICONO = "app/src/main/res/drawable/ic_tv_aspect.xml"

errores = []

# =====================================================================
# 1) Icono nuevo, del mismo estilo que los demas (linea fina)
# =====================================================================
os.makedirs(os.path.dirname(ICONO), exist_ok=True)
with open(ICONO, "w", encoding="utf-8") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:pathData="M5.5,5 H18.5 A2.5,2.5 0 0 1 21,7.5 V16.5 A2.5,2.5 0 0 1 18.5,19 H5.5 A2.5,2.5 0 0 1 3,16.5 V7.5 A2.5,2.5 0 0 1 5.5,5 Z"
        android:strokeColor="#FFFFFFFF"
        android:strokeWidth="1.8"
        android:strokeLineCap="round"
        android:strokeLineJoin="round" />
    <path
        android:pathData="M7,11 V9 H9"
        android:strokeColor="#FFFFFFFF"
        android:strokeWidth="1.8"
        android:strokeLineCap="round"
        android:strokeLineJoin="round" />
    <path
        android:pathData="M17,13 V15 H15"
        android:strokeColor="#FFFFFFFF"
        android:strokeWidth="1.8"
        android:strokeLineCap="round"
        android:strokeLineJoin="round" />
</vector>
''')

with open(LAYOUT, encoding="utf-8") as f:
    xml = f.read()

xml, n = re.subn(
    r'(<ImageButton android:id="@\+id/icon_aspecto".*?android:src=")@drawable/ic_aspect_ratio_24dp(")',
    lambda m: m.group(1) + "@drawable/ic_tv_aspect" + m.group(2),
    xml,
    count=1,
    flags=re.DOTALL,
)
if n == 0:
    errores.append("No se encontro el icono de relacion de aspecto")

with open(LAYOUT, "w", encoding="utf-8") as f:
    f.write(xml)

# =====================================================================
# 2) Quitar "Relacion de aspecto" del menu Mas
# =====================================================================
with open(PLAYER, encoding="utf-8") as f:
    codigo = f.read()

codigo, n = re.subn(
    r'items\.add\(new MenuItem\("Relación de aspecto".*?buttonAspectRatio\.performClick\(\)\)\);\s*',
    "",
    codigo,
    count=1,
    flags=re.DOTALL,
)
if n == 0:
    errores.append("No se encontro la opcion Relacion de aspecto del menu Mas")

with open(PLAYER, "w", encoding="utf-8") as f:
    f.write(codigo)

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

print("OK: icono nuevo y menu Mas sin relacion de aspecto")
