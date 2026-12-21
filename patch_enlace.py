import re
import sys

RUTA = "app/src/main/java/com/brouken/player/PlayerActivity.java"

with open(RUTA, encoding="utf-8") as f:
    codigo = f.read()

errores = []

# 1) Opcion "Abrir enlace" en el menu Mas, debajo de "Abrir archivo"
codigo, n1 = re.subn(
    r'(items\.add\(new MenuItem\("Abrir archivo"[^;]*;)',
    lambda m: m.group(1)
    + '\n        items.add(new MenuItem("Abrir enlace", null, false, false, () -> showOpenUrlDialog()));',
    codigo,
    count=1,
)
if n1 == 0:
    errores.append("No se encontro el menu Abrir archivo")
else:
    print("OK: opcion Abrir enlace en el menu Mas")

# 2) Cajita para pegar el enlace y reproducirlo
codigo, n2 = re.subn(
    r'private void closePopover\(boolean restoreFocus\) \{',
    lambda m: r'''private void showOpenUrlDialog() {
        final android.widget.EditText input = new android.widget.EditText(this);
        input.setHint("https://ejemplo.com/video.mp4");
        input.setSingleLine(true);
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT
                | android.text.InputType.TYPE_TEXT_VARIATION_URI);
        final android.widget.FrameLayout box = new android.widget.FrameLayout(this);
        box.setPadding(Utils.dpToPx(20), Utils.dpToPx(8), Utils.dpToPx(20), 0);
        box.addView(input);
        new android.app.AlertDialog.Builder(this)
                .setTitle("Abrir enlace")
                .setView(box)
                .setPositiveButton("Reproducir", (dialog, which) -> {
                    String link = input.getText().toString().trim();
                    if (link.isEmpty()) {
                        return;
                    }
                    if (!link.contains("://")) {
                        link = "https://" + link;
                    }
                    final android.net.Uri uri = android.net.Uri.parse(link);
                    releasePlayer();
                    mPrefs.updateMedia(this, uri, null);
                    searchSubtitles();
                    initializePlayer();
                })
                .setNegativeButton("Cancelar", null)
                .show();
    }

    private void closePopover(boolean restoreFocus) {''',
    codigo,
    count=1,
)
if n2 == 0:
    errores.append("No se encontro closePopover")
else:
    print("OK: cajita de enlace")

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)
