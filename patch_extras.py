import re
import sys

CARPETA = "app/src/main/java/com/brouken/player/"
PREFS = CARPETA + "Prefs.java"
PLAYER = CARPETA + "PlayerActivity.java"
BARRA = CARPETA + "CustomDefaultTimeBar.java"

codigo = ""
errores = []


def abrir(ruta):
    global codigo
    with open(ruta, encoding="utf-8") as f:
        codigo = f.read()


def guardar(ruta):
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(codigo)


def cambiar(nombre, patron, nuevo):
    global codigo
    codigo, veces = re.subn(
        patron, lambda m: nuevo(m) if callable(nuevo) else nuevo, codigo, count=1
    )
    if veces == 0:
        print("NO SE ENCONTRO: " + nombre)
        errores.append(nombre)
    else:
        print("OK: " + nombre)


# =====================================================================
# 1) Prefs.java: al abrir la app, no reanudar el ultimo video visto
# =====================================================================
abrir(PREFS)
cambiar(
    "No reanudar ultimo video",
    r'if \(mSharedPreferences\.contains\(PREF_KEY_MEDIA_URI\)\)\s*mediaUri = Uri\.parse\(mSharedPreferences\.getString\(PREF_KEY_MEDIA_URI, null\)\);',
    '// JPM: no reanudar el ultimo video al abrir la app',
)
cambiar(
    "No reanudar tipo del ultimo video",
    r'if \(mSharedPreferences\.contains\(PREF_KEY_MEDIA_TYPE\)\)\s*mediaType = mSharedPreferences\.getString\(PREF_KEY_MEDIA_TYPE, null\);',
    '// JPM: tampoco el tipo del ultimo video',
)
guardar(PREFS)

# =====================================================================
# 2) Barra de progreso: mostrar la parte ya cargada (buffer)
# =====================================================================
abrir(BARRA)
cambiar(
    "Campo del buffer",
    r'private long duration;',
    'private long duration;\n    private long bufferedPositionMs;',
)
cambiar(
    "Posicion del buffer",
    r'(final float playheadX = Math\.max\(progressBar\.left, Math\.min\(scrubberBar\.right, progressBar\.right\)\);)',
    lambda m: m.group(1)
    + '''
        final float bufferedX = duration > 0
                ? progressBar.left + progressBar.width() * Math.min(1f, bufferedPositionMs / (float) duration)
                : progressBar.left;''',
)
cambiar(
    "Dibujar el buffer",
    r'(canvas\.drawRoundRect\(start, top, end, bottom, radius, radius, paint\);)(\s*)(if \(playheadX > start\) \{)',
    lambda m: m.group(1)
    + '''
            final float bufStart = Math.max(start, playheadX - radius);
            final float bufEnd = Math.min(end, bufferedX);
            if (bufEnd > bufStart) {
                paint.setColor(focused ? 0xA6FFFFFF : 0x80FFFFFF);
                canvas.drawRoundRect(bufStart, top, bufEnd, bottom, radius, radius, paint);
            }'''
    + m.group(2)
    + m.group(3),
)
cambiar(
    "Recibir el buffer",
    r'public void setProgressListener\(ProgressListener progressListener\) \{',
    lambda m: '''@Override
    public void setBufferedPosition(long bufferedPosition) {
        super.setBufferedPosition(bufferedPosition);
        this.bufferedPositionMs = bufferedPosition;
        invalidate();
    }

    public void setProgressListener(ProgressListener progressListener) {''',
)
guardar(BARRA)

# =====================================================================
# 3) PlayerActivity.java: informacion completa del video + cuadro del buffer
# =====================================================================
AYUDAS = r'''private androidx.media3.exoplayer.DefaultLoadControl bufferLoadControl;
    private TextView bufferBadge;
    private final Runnable bufferTicker = new Runnable() {
        @Override
        public void run() {
            actualizarBufer();
            if (player != null) {
                playerView.postDelayed(this, 1000);
            }
        }
    };

    private androidx.media3.exoplayer.DefaultLoadControl crearControlDeBufer() {
        bufferLoadControl = new androidx.media3.exoplayer.DefaultLoadControl.Builder().build();
        return bufferLoadControl;
    }

    // Memoria que ocupa el buffer en este momento (-1 si no se puede leer)
    private long bytesEnBufer() {
        if (bufferLoadControl == null) {
            return -1;
        }
        try {
            Object allocator = null;
            for (java.lang.reflect.Method m : bufferLoadControl.getClass().getMethods()) {
                if (m.getName().equals("getAllocator") && m.getParameterTypes().length == 0) {
                    allocator = m.invoke(bufferLoadControl);
                    break;
                }
            }
            if (allocator == null) {
                final java.lang.reflect.Field f = bufferLoadControl.getClass().getDeclaredField("allocator");
                f.setAccessible(true);
                allocator = f.get(bufferLoadControl);
            }
            if (allocator == null) {
                return -1;
            }
            final java.lang.reflect.Method total = allocator.getClass().getMethod("getTotalBytesAllocated");
            return ((Number) total.invoke(allocator)).longValue();
        } catch (Throwable t) {
            return -1;
        }
    }

    private void actualizarBufer() {
        if (bufferBadge == null || player == null) {
            return;
        }
        final float segundos = player.getTotalBufferedDuration() / 1000f;
        final long bytes = bytesEnBufer();
        final StringBuilder texto = new StringBuilder(String.format(java.util.Locale.US, "%.1fS", segundos));
        if (bytes >= 0) {
            texto.append(String.format(java.util.Locale.US, " | %.1fMB", bytes / 1048576f));
        }
        bufferBadge.setText(texto.toString());
    }

    private void agregarCuadroBufer() {
        if (player == null || badgeRow == null) {
            bufferBadge = null;
            return;
        }
        final TextView view = new TextView(this);
        view.setTextColor(0xE6FFFFFF);
        view.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11);
        view.setLetterSpacing(0.08f);
        view.setTypeface(ResourcesCompat.getFont(this, R.font.outfit_semibold));
        view.setBackgroundResource(R.drawable.tv_badge_background);
        view.setIncludeFontPadding(false);
        view.setPadding(Utils.dpToPx(6), Utils.dpToPx(3), Utils.dpToPx(6), Utils.dpToPx(3));
        final LinearLayout.LayoutParams layoutParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        layoutParams.setMarginEnd(Utils.dpToPx(8));
        badgeRow.addView(view, layoutParams);
        bufferBadge = view;
        actualizarBufer();
        playerView.removeCallbacks(bufferTicker);
        playerView.postDelayed(bufferTicker, 1000);
    }

    private static boolean jpmContiene(String texto, String patron) {
        return java.util.regex.Pattern
                .compile("(?<![A-Z0-9])(" + patron + ")(?![A-Z0-9])")
                .matcher(texto).find();
    }

    // FHD/HD/4K, medida exacta, formato, origen, codec, fps y decodificador
    private void agregarInfoVideo(final List<String> badges, final Format video) {
        final int w = video.width;
        final int h = video.height;
        String clase = "SD";
        if (w >= 7000 || h >= 4000) {
            clase = "8K";
        } else if (w >= 3200 || h >= 2000) {
            clase = "4K";
        } else if (w >= 2400 || h >= 1400) {
            clase = "2K";
        } else if (w >= 1800 || h >= 1000) {
            clase = "FHD";
        } else if (w >= 1200 || h >= 700) {
            clase = "HD";
        }
        badges.add(clase);
        if (w > 0 && h > 0) {
            badges.add(w + "X" + h);
        }

        // El nombre del archivo es de donde salen formato, REMUX, WEB-DL, IMAX...
        String nombre = "";
        if (mPrefs != null && mPrefs.mediaUri != null) {
            nombre = android.net.Uri.decode(mPrefs.mediaUri.toString());
        }
        if (titleView != null && titleView.getText() != null) {
            nombre = nombre + " " + titleView.getText();
        }
        final String n = nombre.toUpperCase(java.util.Locale.ROOT);

        String contenedor = null;
        final String mime = video.containerMimeType;
        if (mime != null) {
            switch (mime) {
                case "video/x-matroska": contenedor = "MKV"; break;
                case "video/webm": contenedor = "WEBM"; break;
                case "video/mp4": contenedor = "MP4"; break;
                case "video/x-msvideo":
                case "video/avi": contenedor = "AVI"; break;
                case "video/mp2t": contenedor = "TS"; break;
                case "video/quicktime": contenedor = "MOV"; break;
                case "video/x-flv": contenedor = "FLV"; break;
                default: break;
            }
        }
        if (contenedor == null) {
            final java.util.regex.Matcher m = java.util.regex.Pattern
                    .compile("\\.(MKV|MP4|M4V|AVI|MOV|M2TS|TS|WEBM|FLV|WMV|MPG|MPEG|3GP)(?![A-Z0-9])")
                    .matcher(n);
            while (m.find()) {
                contenedor = m.group(1);
            }
        }
        if (contenedor != null) {
            badges.add(contenedor);
        }

        if (jpmContiene(n, "REMUX")) {
            badges.add("REMUX");
        } else if (jpmContiene(n, "WEB[-. _]?DL")) {
            badges.add("WEB-DL");
        } else if (jpmContiene(n, "WEB[-. _]?RIP")) {
            badges.add("WEBRIP");
        } else if (jpmContiene(n, "BLU[-. _]?RAY|BDRIP|BRRIP|BD25|BD50")) {
            badges.add("BLU-RAY");
        }
        if (jpmContiene(n, "IMAX")) {
            badges.add("IMAX");
        }

        String codec = null;
        final String sm = video.sampleMimeType;
        if (sm != null) {
            switch (sm) {
                case "video/avc": codec = "AVC"; break;
                case "video/hevc": codec = "HEVC"; break;
                case "video/av01": codec = "AV1"; break;
                case "video/x-vnd.on2.vp9": codec = "VP9"; break;
                case "video/x-vnd.on2.vp8": codec = "VP8"; break;
                case "video/mpeg2": codec = "MPEG2"; break;
                case "video/mp4v-es": codec = "MPEG4"; break;
                case "video/dolby-vision":
                    codec = (video.codecs != null && video.codecs.startsWith("dva")) ? "AVC" : "HEVC";
                    break;
                default: break;
            }
        }
        if (codec != null) {
            badges.add(codec);
        }

        if (video.frameRate > 0) {
            badges.add(Math.round(video.frameRate) + " FPS");
        }
        if (videoDecoderName != null) {
            badges.add(isSoftwareDecoder(videoDecoderName) ? "SW" : "HW");
        }
    }

    '''

abrir(PLAYER)
cambiar(
    "Resolucion y datos del video",
    r'if \(video\.width >= 3200 \|\| video\.height >= 2000\) \{\s*badges\.add\("4K"\);\s*\} else if \(video\.width >= 1800 \|\| video\.height >= 1000\) \{\s*badges\.add\("HD"\);\s*\}',
    'agregarInfoVideo(badges, video);',
)
cambiar(
    "Cuadro del buffer al final de la fila",
    r'(badgeRow\.addView\(view, layoutParams\);\s*\})',
    lambda m: m.group(1) + '\n        agregarCuadroBufer();',
)
cambiar(
    "Control de buffer del reproductor",
    r'\.setTrackSelector\(trackSelector\)(\s*)\.setMediaSourceFactory\(new DefaultMediaSourceFactory\(this, extractorsFactory\)\);',
    lambda m: '.setTrackSelector(trackSelector)'
    + m.group(1)
    + '.setLoadControl(crearControlDeBufer())'
    + m.group(1)
    + '.setMediaSourceFactory(new DefaultMediaSourceFactory(this, extractorsFactory));',
)
cambiar(
    "Funciones de informacion y buffer",
    r'private void updateBadges\(',
    lambda m: AYUDAS + 'private void updateBadges(',
)
guardar(PLAYER)

# Reglas para que la version compilada pueda leer el tamano del buffer
with open("app/proguard-rules.pro", "a", encoding="utf-8") as f:
    f.write("\n-keep class androidx.media3.exoplayer.DefaultLoadControl { *; }\n")
    f.write("-keep class androidx.media3.exoplayer.upstream.DefaultAllocator { *; }\n")
    f.write("-keep interface androidx.media3.exoplayer.upstream.Allocator { *; }\n")
    f.write("-keep interface androidx.media3.exoplayer.LoadControl { *; }\n")

if errores:
    print("ERROR, falto aplicar: " + ", ".join(errores))
    sys.exit(1)
