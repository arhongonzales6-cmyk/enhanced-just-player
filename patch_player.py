import re
import sys

RUTA = "app/src/main/java/com/brouken/player/PlayerActivity.java"

with open(RUTA, encoding="utf-8") as f:
    codigo = f.read()

faltan = []


def cambiar(nombre, patron, nuevo, obligatorio=False):
    global codigo
    codigo, veces = re.subn(
        patron, lambda m: nuevo(m) if callable(nuevo) else nuevo, codigo
    )
    if veces == 0:
        print("NO SE ENCONTRO: " + nombre)
        if obligatorio:
            faltan.append(nombre)
    else:
        print("OK: " + nombre + " (" + str(veces) + ")")


# Filas de audio, subtitulos y capitulos: hasta 3 lineas, automatico
cambiar(
    "Filas hasta 3 lineas",
    r'(text\.setTypeface\(ResourcesCompat\.getFont\(this, R\.font\.outfit_medium\)\);\s*)text\.setSingleLine\(true\);',
    lambda m: m.group(1)
    + "text.setMaxLines(3);\n"
    + "        text.setEllipsize(android.text.TextUtils.TruncateAt.END);\n"
    + "        text.setMaxWidth(Utils.dpToPx(480));",
    True,
)

# Traducciones
cambiar("Encabezado CAPITULOS", r'popoverHeader\.setText\("CHAPTERS"\)',
        'popoverHeader.setText("CAPÍTULOS")')
cambiar("Encabezado MAS", r'popoverHeader\.setText\("MORE"\)',
        'popoverHeader.setText("MÁS")')
cambiar("Encabezado INFORMACION", r'popoverHeader\.setText\("INFO"\)',
        'popoverHeader.setText("INFORMACIÓN")')
cambiar(
    "Encabezados de iconos",
    r'anchor\s*==\s*iconAbout\s*\?\s*"ABOUT"\s*:\s*anchor\s*==\s*iconSubtitles\s*\?\s*"SUBTITLES"\s*:\s*anchor\s*==\s*iconAudio\s*\?\s*"AUDIO"\s*:\s*"MORE"',
    'anchor == iconAbout ? "ACERCA DE" : anchor == iconSubtitles ? "SUBTÍTULOS" : anchor == iconAudio ? "AUDIO" : "MÁS"',
)
cambiar("Etiqueta MEJOR", r'best\.setText\("BEST"\)', 'best.setText("MEJOR")')
cambiar("Termina a las", r'"Ends at "', '"Termina a las "')
cambiar("Capitulo N", r'"Chapter " \+', '"Capítulo " +')
cambiar("Sin pistas", r'new MenuItem\("No tracks"', 'new MenuItem("Sin pistas"')

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)

if faltan:
    print("ERROR, falto aplicar: " + ", ".join(faltan))
    sys.exit(1)
