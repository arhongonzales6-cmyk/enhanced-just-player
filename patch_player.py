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


def texto(nombre, viejo, nuevo, obligatorio=False):
    cambiar(nombre, re.escape(viejo), nuevo, obligatorio)


# ---------- Filas de audio, subtitulos y capitulos: hasta 3 lineas ----------
cambiar(
    "Filas hasta 3 lineas",
    r'(text\.setTypeface\(ResourcesCompat\.getFont\(this, R\.font\.outfit_medium\)\);\s*)text\.setSingleLine\(true\);',
    lambda m: m.group(1)
    + "text.setMaxLines(3);\n"
    + "        text.setEllipsize(android.text.TextUtils.TruncateAt.END);\n"
    + "        text.setMaxWidth(Utils.dpToPx(480));",
    True,
)

# ---------- Boton de relacion de aspecto: Ajustar -> Recortar -> Estirar ----------
cambiar(
    "Boton Estirar",
    r'\}\s*else\s*\{\s*//\s*Default mode\s*playerView\.setResizeMode\(AspectRatioFrameLayout\.RESIZE_MODE_FIT\);',
    '} else if (playerView.getResizeMode() == AspectRatioFrameLayout.RESIZE_MODE_ZOOM) {\n'
    '            playerView.setResizeMode(AspectRatioFrameLayout.RESIZE_MODE_FILL);\n'
    '            Utils.showText(playerView, "Estirar");\n'
    '        } else {\n'
    '            // Default mode\n'
    '            playerView.setResizeMode(AspectRatioFrameLayout.RESIZE_MODE_FIT);',
    True,
)
cambiar(
    "Icono de aspecto",
    r'if \(playerView\.getResizeMode\(\) == AspectRatioFrameLayout\.RESIZE_MODE_ZOOM\) \{(\s*)buttonAspectRatio\.setImageResource',
    lambda m: 'if (playerView.getResizeMode() != AspectRatioFrameLayout.RESIZE_MODE_FIT) {'
    + m.group(1)
    + 'buttonAspectRatio.setImageResource',
)
cambiar(
    "Detalle de relacion de aspecto",
    r'playerView\.getResizeMode\(\) == AspectRatioFrameLayout\.RESIZE_MODE_ZOOM\s*\?\s*"Zoom"\s*:\s*"Fit"',
    'playerView.getResizeMode() == AspectRatioFrameLayout.RESIZE_MODE_ZOOM ? "Recortar" : '
    'playerView.getResizeMode() == AspectRatioFrameLayout.RESIZE_MODE_FILL ? "Estirar" : "Ajustar"',
)

# ---------- Encabezados ----------
texto("Encabezado CAPITULOS", 'popoverHeader.setText("CHAPTERS")',
      'popoverHeader.setText("CAPÍTULOS")')
texto("Encabezado MAS", 'popoverHeader.setText("MORE")',
      'popoverHeader.setText("MÁS")')
texto("Encabezado INFORMACION", 'popoverHeader.setText("INFO")',
      'popoverHeader.setText("INFORMACIÓN")')
cambiar(
    "Encabezados de iconos",
    r'anchor\s*==\s*iconAbout\s*\?\s*"ABOUT"\s*:\s*anchor\s*==\s*iconSubtitles\s*\?\s*"SUBTITLES"\s*:\s*anchor\s*==\s*iconAudio\s*\?\s*"AUDIO"\s*:\s*"MORE"',
    'anchor == iconAbout ? "ACERCA DE" : anchor == iconSubtitles ? "SUBTÍTULOS" : anchor == iconAudio ? "AUDIO" : "MÁS"',
)
texto("Etiqueta MEJOR", 'best.setText("BEST")', 'best.setText("MEJOR")')
texto("Termina a las", '"Ends at "', '"Termina a las "')
texto("Capitulo N", '"Chapter " +', '"Capítulo " +')
texto("Sin pistas", 'new MenuItem("No tracks"', 'new MenuItem("Sin pistas"')

# ---------- Menu Mas ----------
texto("Menu Informacion", 'new MenuItem("Info", "video, audio, subtitles"',
      'new MenuItem("Información", "video, audio, subtítulos"')
texto("Menu Capitulos", 'new MenuItem("Chapters"', 'new MenuItem("Capítulos"')
texto("N capitulos", '" chapters"', '" capítulos"')
texto("Menu Relacion de aspecto", 'new MenuItem("Aspect ratio"',
      'new MenuItem("Relación de aspecto"')
texto("Menu Imagen en imagen", 'new MenuItem("Picture in picture"',
      'new MenuItem("Imagen en imagen"')
texto("Menu Abrir archivo", 'new MenuItem("Open file"',
      'new MenuItem("Abrir archivo"')
texto("Menu Ajustes", 'new MenuItem("Player settings"',
      'new MenuItem("Ajustes del reproductor"')
texto("Menu Desactivados", 'new MenuItem("Off"', 'new MenuItem("Desactivados"')
texto("Forzados", '"Forced"', '"Forzado"')
texto("No se puede reproducir", '"can\'t play"', '"no se puede reproducir"')

# ---------- Pantalla de informacion ----------
texto("Decodificacion software", '"Software decoding"',
      '"Decodificación por software"')
texto("Decodificacion hardware", '"Hardware decoding"',
      '"Decodificación por hardware"')
texto("Fps", '"%.3f fps on %.3f Hz %s"', '"%.3f fps a %.3f Hz %s"')
texto("TV a Hz", '"TV at %.3f Hz"', '"TV a %.3f Hz"')
texto("Sin video", '"No video"', '"Sin video"')
texto("Decodificado a PCM", '"Decoded to PCM"', '"Decodificado a PCM"')
texto("Salida directa", '"Passthrough ', '"Salida directa ')
texto("Pista N de M", '"track " + audioTrackNumber + " of " + audioTrackCount',
      '"pista " + audioTrackNumber + " de " + audioTrackCount')
texto("Mejor opcion", 'Better: "', 'Mejor opción: "')
texto("Lo mejor para", 'Best for "', 'Lo mejor para "')
texto("Audio desactivado", '"Audio is off"', '"Audio desactivado"')
texto("Sin audio", '"No audio"', '"Sin audio"')

# ---------- Nombres de capitulos que vienen en el video ----------
cambiar(
    "Traductor de capitulos",
    r'private static String chapterTitle\(',
    r'''private static String traducirCapitulo(String t) {
        final String l = t.toLowerCase(java.util.Locale.ROOT);
        switch (l) {
            case "prologue": return "Prólogo";
            case "opening": return "Apertura";
            case "episode": return "Episodio";
            case "credits": return "Créditos";
            case "ending": return "Cierre";
            case "preview": return "Avance";
            case "recap": return "Resumen";
            case "epilogue": return "Epílogo";
            default: break;
        }
        if (l.startsWith("part ")) {
            return "Parte " + t.substring(5);
        }
        if (l.startsWith("chapter ")) {
            return "Capítulo " + t.substring(8);
        }
        return t;
    }

    private static String chapterTitle(''',
)
cambiar(
    "Usar traductor de capitulos",
    r'\?\s*title\.value\.trim\(\)\s*:',
    '? traducirCapitulo(title.value.trim()) :',
)

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)

if faltan:
    print("ERROR, falto aplicar: " + ", ".join(faltan))
    sys.exit(1)
