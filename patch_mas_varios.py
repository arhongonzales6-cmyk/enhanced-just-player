import os
import re
import sys

LAYOUT = "app/src/main/res/layout/exo_player_control_view.xml"
PLAYER = "app/src/main/java/com/brouken/player/PlayerActivity.java"
AUDIO = "app/src/main/java/com/brouken/player/BestAudioTrackSelector.java"
SCRIM = "app/src/main/res/drawable/top_scrim.xml"

errores = []

# =====================================================================
# 1) Iconos: Audio, Subtitulos, Relacion de aspecto, Mas
# =====================================================================
with open(LAYOUT, encoding="utf-8") as f:
    xml = f.read()

m = re.search(r'<ImageButton android:id="@\+id/icon_audio".*?/>\s*', xml, flags=re.DOTALL)
if m is None:
    errores.append("No se encontro icon_audio")
else:
    bloque_audio = m.group(0)
    xml = xml.replace(bloque_audio, "", 1)
    xml, n = re.subn(
        r'<ImageButton android:id="@\+id/icon_subtitles"',
        lambda x: bloque_audio + '<ImageButton android:id="@+id/icon_subtitles"',
        xml,
        count=1,
    )
    if n == 0:
        errores.append("No se encontro icon_subtitles")

ASPECTO = '''<ImageButton android:id="@+id/icon_aspecto"
            style="@style/TvIconButton"
            android:contentDescription="@string/button_crop"
            android:nextFocusUp="@id/icon_aspecto"
            android:nextFocusDown="@id/exo_progress"
            android:src="@drawable/ic_aspect_ratio_24dp"
            android:tint="@color/tv_icon_tint" />

        '''
xml, n = re.subn(
    r'<ImageButton android:id="@\+id/icon_more"',
    lambda x: ASPECTO + '<ImageButton android:id="@+id/icon_more"',
    xml,
    count=1,
)
if n == 0:
    errores.append("No se encontro icon_more")

# Desde la barra de progreso, hacia arriba se va al primer icono (Audio)
xml = re.sub(
    r'(<com\.brouken\.player\.CustomDefaultTimeBar android:id="@\+id/exo_progress".*?android:nextFocusUp=")@id/icon_subtitles(")',
    lambda x: x.group(1) + "@id/icon_audio" + x.group(2),
    xml,
    count=1,
    flags=re.DOTALL,
)

# =====================================================================
# 2) Degradado de arriba: igual de oscuro en el borde, hasta la mitad
# =====================================================================
xml, n = re.subn(
    r'(<View android:id="@\+id/top_scrim"\s+android:layout_width="match_parent"\s+android:layout_height=")190dp(")',
    lambda x: x.group(1) + "match_parent" + x.group(2),
    xml,
    count=1,
)
if n == 0:
    errores.append("No se encontro top_scrim")

os.makedirs(os.path.dirname(SCRIM), exist_ok=True)
with open(SCRIM, "w", encoding="utf-8") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient
        android:angle="270"
        android:startColor="#E6000000"
        android:centerColor="#00000000"
        android:endColor="#00000000" />
</shape>
''')

with open(LAYOUT, "w", encoding="utf-8") as f:
    f.write(xml)

# =====================================================================
# 3) Tocar el icono de relacion de aspecto cambia el modo
# =====================================================================
with open(PLAYER, encoding="utf-8") as f:
    codigo = f.read()

codigo, n = re.subn(
    r'iconMore\.setOnClickListener\(view -> openPopover\(view\)\);',
    lambda x: '''iconMore.setOnClickListener(view -> openPopover(view));
        final View iconAspecto = playerView.findViewById(R.id.icon_aspecto);
        if (iconAspecto != null) {
            iconAspecto.setOnClickListener(ignorado -> buttonAspectRatio.performClick());
        }''',
    codigo,
    count=1,
)
if n == 0:
    errores.append("No se encontro iconMore")

with open(PLAYER, "w", encoding="utf-8") as f:
    f.write(codigo)

# =====================================================================
# 4) Pistas sin idioma: usar el nombre de la pista (por ejemplo Latino)
# =====================================================================
with open(AUDIO, encoding="utf-8") as f:
    pistas = f.read()

pistas, n = re.subn(
    r'if \(language == null\) \{\s*return "Idioma desconocido";\s*\}',
    lambda x: '''if (language == null) {
            if (format.label != null && !format.label.trim().isEmpty()) {
                final String etiqueta = format.label.trim();
                if (etiqueta.toLowerCase(Locale.ROOT).contains("latino")) {
                    return "Español latino";
                }
                return etiqueta;
            }
            return "Idioma desconocido";
        }''',
    pistas,
    count=1,
)
if n == 0:
    errores.append("No se encontro Idioma desconocido")

with open(AUDIO, "w", encoding="utf-8") as f:
    f.write(pistas)

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

print("OK: iconos, degradado, idioma")
