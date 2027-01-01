import os
import re
import sys

LAYOUT = "app/src/main/res/layout/exo_player_control_view.xml"
SCRIMS = "app/src/main/res/drawable/jpm_scrims.xml"

errores = []

# Un solo dibujo con los dos degradados, iguales: arriba y abajo (30% de la pantalla cada uno)
os.makedirs(os.path.dirname(SCRIMS), exist_ok=True)
with open(SCRIMS, "w", encoding="utf-8") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item>
        <inset android:insetBottom="70%">
            <shape android:shape="rectangle">
                <gradient
                    android:angle="270"
                    android:startColor="#A6000000"
                    android:centerColor="#4D000000"
                    android:centerY="0.45"
                    android:endColor="#00000000" />
            </shape>
        </inset>
    </item>
    <item>
        <inset android:insetTop="70%">
            <shape android:shape="rectangle">
                <gradient
                    android:angle="90"
                    android:startColor="#A6000000"
                    android:centerColor="#4D000000"
                    android:centerY="0.45"
                    android:endColor="#00000000" />
            </shape>
        </inset>
    </item>
</layer-list>
''')

with open(LAYOUT, encoding="utf-8") as f:
    xml = f.read()

# El fondo de los controles usa el nuevo dibujo
xml, n = re.subn(
    r'(<FrameLayout android:id="@\+id/exo_controls_background".*?android:background=")@drawable/controls_scrim(")',
    lambda m: m.group(1) + "@drawable/jpm_scrims" + m.group(2),
    xml,
    count=1,
    flags=re.DOTALL,
)
if n == 0:
    errores.append("No se encontro el fondo de los controles")

# Se quita el degradado anterior de arriba (ya va dentro del nuevo dibujo)
xml = re.sub(r'<View android:id="@\+id/top_scrim".*?/>\s*', "", xml, count=1, flags=re.DOTALL)

with open(LAYOUT, "w", encoding="utf-8") as f:
    f.write(xml)

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

print("OK: degradados suaves y parejos arriba y abajo")
