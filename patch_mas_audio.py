import re
import sys

RUTA = "app/src/main/java/com/brouken/player/PlayerActivity.java"

with open(RUTA, encoding="utf-8") as f:
    codigo = f.read()

errores = []

# Mostrar siempre los canales de audio: 1.0, 2.0, 2.1, 5.1, 7.1...
codigo, n1 = re.subn(
    r'\}\s*else if \(audio\.channelCount >= 6\) \{\s*audioBadge = audio\.channelCount >= 8 \? "7\.1" : "5\.1";\s*\}',
    lambda m: '''} else if (audio.channelCount > 0) {
                audioBadge = canalesTexto(audio.channelCount);
            }''',
    codigo,
    count=1,
)
if n1 == 0:
    errores.append("No se encontro donde se elige la insignia de audio")
else:
    print("OK: insignia de canales de audio")

codigo, n2 = re.subn(
    r'private void updateBadges\(',
    lambda m: r'''private static String canalesTexto(int canales) {
        switch (canales) {
            case 1: return "1.0";
            case 2: return "2.0";
            case 3: return "2.1";
            case 4: return "4.0";
            case 5: return "5.0";
            case 6: return "5.1";
            case 7: return "6.1";
            case 8: return "7.1";
            case 10: return "7.1.2";
            case 12: return "7.1.4";
            default: return canales + " CH";
        }
    }

    private void updateBadges(''',
    codigo,
    count=1,
)
if n2 == 0:
    errores.append("No se encontro updateBadges")
else:
    print("OK: funcion de canales")

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

with open(RUTA, "w", encoding="utf-8") as f:
    f.write(codigo)
