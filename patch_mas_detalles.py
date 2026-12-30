import os
import re
import sys

LAYOUT = "app/src/main/res/layout/exo_player_control_view.xml"
PLAYER = "app/src/main/java/com/brouken/player/PlayerActivity.java"
SCRIM = "app/src/main/res/drawable/top_scrim.xml"

errores = []

with open(LAYOUT, encoding="utf-8") as f:
    xml = f.read()

# =====================================================================
# 1) Las insignias pasan a la misma fila que los iconos
# =====================================================================
xml, n1 = re.subn(
    r'<LinearLayout android:id="@\+id/meta_row".*?</LinearLayout>\s*',
    "",
    xml,
    count=1,
    flags=re.DOTALL,
)
if n1 == 0:
    errores.append("No se encontro meta_row")

META = '''<LinearLayout android:id="@+id/meta_row"
          android:layout_width="wrap_content"
          android:layout_height="wrap_content"
          android:gravity="center_vertical"
          android:orientation="horizontal"
          android:visibility="gone"
          app:layout_constrainedWidth="true"
          app:layout_constraintHorizontal_bias="0"
          app:layout_constraintStart_toStartOf="parent"
          app:layout_constraintEnd_toStartOf="@id/icon_row"
          app:layout_constraintTop_toTopOf="parent"
          app:layout_constraintBottom_toBottomOf="parent">

        <LinearLayout android:id="@+id/badge_row"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:orientation="horizontal" />

        <TextView android:id="@+id/summary_status"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="4dp"
            android:fontFamily="@font/outfit_medium"
            android:textColor="#FFFFD60A"
            android:textSize="14sp"
            android:visibility="gone" />

      </LinearLayout>

      '''

xml, n2 = re.subn(
    r'<LinearLayout android:id="@\+id/icon_row"',
    lambda m: META + '<LinearLayout android:id="@+id/icon_row"',
    xml,
    count=1,
)
if n2 == 0:
    errores.append("No se encontro icon_row")

# =====================================================================
# 2) Degradado oscuro arriba
# =====================================================================
xml, n3 = re.subn(
    r'(<FrameLayout android:id="@\+id/exo_controls_background".*?</FrameLayout>)',
    lambda m: m.group(1) + '''

  <View android:id="@+id/top_scrim"
      android:layout_width="match_parent"
      android:layout_height="190dp"
      android:layout_gravity="top"
      android:background="@drawable/top_scrim" />''',
    xml,
    count=1,
    flags=re.DOTALL,
)
if n3 == 0:
    errores.append("No se encontro exo_controls_background")

os.makedirs(os.path.dirname(SCRIM), exist_ok=True)
with open(SCRIM, "w", encoding="utf-8") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient
        android:angle="270"
        android:startColor="#CC000000"
        android:centerColor="#66000000"
        android:endColor="#00000000" />
</shape>
''')

with open(LAYOUT, "w", encoding="utf-8") as f:
    f.write(xml)

# =====================================================================
# 3) El tiempo transcurrido se queda fijo a la izquierda
# =====================================================================
with open(PLAYER, encoding="utf-8") as f:
    codigo = f.read()

codigo, n4 = re.subn(
    r'exoTime\.setTranslationX\(\s*Math\.max\(0,\s*Math\.min\(x - exoTime\.getWidth\(\) / 2f,\s*maxX\)\)\s*\);',
    'exoTime.setTranslationX(0f);',
    codigo,
    count=1,
)
if n4 == 0:
    errores.append("No se encontro el movimiento del tiempo transcurrido")

with open(PLAYER, "w", encoding="utf-8") as f:
    f.write(codigo)

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

print("OK: insignias junto a los iconos, degradado arriba y tiempo fijo")
