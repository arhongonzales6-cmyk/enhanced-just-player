import re
import sys

RUTA = "app/src/main/java/com/brouken/player/PlayerActivity.java"

with open(RUTA, encoding="utf-8") as f:
    codigo = f.read()

errores = []

# 1) El cuadro del peso va justo antes del cuadro del buffer
codigo, n1 = re.subn(
    r'agregarCuadroBufer\(\);',
    lambda m: 'agregarCuadroPeso();\n        agregarCuadroBufer();',
    codigo,
    count=1,
)
if n1 == 0:
    errores.append("No se encontro donde se agrega el cuadro del buffer")
else:
    print("OK: cuadro del peso antes del buffer")

# 2) Funciones para leer y mostrar el peso
codigo, n2 = re.subn(
    r'private void actualizarBufer\(\) \{',
    lambda m: r'''private android.net.Uri pesoUri;
    private long pesoBytes = -1;
    private android.net.Uri pesoConsultando;

    private static String textoPeso(long bytes) {
        if (bytes >= 1073741824L) {
            return String.format(java.util.Locale.US, "%.1fGB", bytes / 1073741824.0);
        }
        return String.format(java.util.Locale.US, "%.1fMB", bytes / 1048576.0);
    }

    // Peso de archivos del telefono o del TV box (-1 si no se puede saber)
    private long consultarPesoLocal(android.net.Uri uri) {
        try {
            final String esquema = uri.getScheme();
            if ("file".equals(esquema) && uri.getPath() != null) {
                return new java.io.File(uri.getPath()).length();
            }
            if ("content".equals(esquema)) {
                try (android.database.Cursor c = getContentResolver().query(
                        uri, new String[]{android.provider.OpenableColumns.SIZE}, null, null, null)) {
                    if (c != null && c.moveToFirst() && !c.isNull(0)) {
                        return c.getLong(0);
                    }
                }
                try (android.content.res.AssetFileDescriptor fd = getContentResolver().openAssetFileDescriptor(uri, "r")) {
                    if (fd != null) {
                        return fd.getLength();
                    }
                }
            }
        } catch (Throwable ignorado) {
        }
        return -1;
    }

    // Peso de enlaces http/https: se le pregunta al servidor en segundo plano
    private void consultarPesoRed(final android.net.Uri uri) {
        if (pesoConsultando != null && pesoConsultando.equals(uri)) {
            return;
        }
        pesoConsultando = uri;
        background.execute(() -> {
            long tam = -1;
            java.net.HttpURLConnection con = null;
            try {
                con = (java.net.HttpURLConnection) new java.net.URL(uri.toString()).openConnection();
                final String info = uri.getUserInfo();
                if (info != null && info.contains(":")) {
                    con.setRequestProperty("Authorization", "Basic "
                            + android.util.Base64.encodeToString(info.getBytes(), android.util.Base64.NO_WRAP));
                }
                con.setRequestMethod("HEAD");
                con.setRequestProperty("Accept-Encoding", "identity");
                con.setConnectTimeout(6000);
                con.setReadTimeout(6000);
                final int codigoHttp = con.getResponseCode();
                if (codigoHttp >= 200 && codigoHttp < 300) {
                    tam = con.getContentLengthLong();
                }
            } catch (Throwable ignorado) {
            } finally {
                if (con != null) {
                    con.disconnect();
                }
            }
            final long resultado = tam;
            runOnUiThread(() -> {
                if (mPrefs != null && uri.equals(mPrefs.mediaUri)) {
                    pesoUri = uri;
                    pesoBytes = resultado;
                    refreshPanels();
                }
            });
        });
    }

    private void agregarCuadroPeso() {
        if (player == null || badgeRow == null || mPrefs == null || mPrefs.mediaUri == null) {
            return;
        }
        final android.net.Uri uri = mPrefs.mediaUri;
        if (!uri.equals(pesoUri)) {
            final String esquema = uri.getScheme();
            if ("http".equalsIgnoreCase(esquema) || "https".equalsIgnoreCase(esquema)) {
                consultarPesoRed(uri);
                return;
            }
            pesoUri = uri;
            pesoBytes = consultarPesoLocal(uri);
        }
        if (pesoBytes <= 0) {
            return;
        }
        final TextView view = new TextView(this);
        view.setText(textoPeso(pesoBytes));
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
    }

    private void actualizarBufer() {''',
    codigo,
    count=1,
)
if n2 == 0:
    errores.append("No se encontro actualizarBufer")
else:
    print("OK: funciones del peso")

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)
