import re
import sys

LAYOUT = "app/src/main/res/layout/exo_player_control_view.xml"
PLAYER = "app/src/main/java/com/brouken/player/PlayerActivity.java"

errores = []

# =====================================================================
# 1) Diseno: titulo, hora y "Termina a las" arriba
# =====================================================================
with open(LAYOUT, encoding="utf-8") as f:
    xml = f.read()

# El grupo de controles ocupa toda la altura (para tener una parte de arriba)
xml, n = re.subn(
    r'(<LinearLayout android:id="@\+id/control_group"\s+android:layout_width="match_parent"\s+android:layout_height=")wrap_content(")',
    lambda m: m.group(1) + "match_parent" + m.group(2),
    xml,
    count=1,
)
if n == 0:
    errores.append("No se encontro control_group")

# Se quitan el titulo y el episodio de la fila de abajo
xml, n1 = re.subn(
    r'<TextView android:id="@\+id/title_text".*?/>\s*', "", xml, count=1, flags=re.DOTALL
)
xml, n2 = re.subn(
    r'<TextView android:id="@\+id/episode_text".*?/>\s*', "", xml, count=1, flags=re.DOTALL
)
if n1 == 0 or n2 == 0:
    errores.append("No se encontraron el titulo o el episodio")

BARRA = '''<androidx.constraintlayout.widget.ConstraintLayout android:id="@+id/top_bar"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:paddingTop="40dp"
        android:layoutDirection="ltr">

      <TextView android:id="@+id/title_text"
          android:layout_width="wrap_content"
          android:layout_height="wrap_content"
          android:fontFamily="@font/outfit_semibold"
          android:textColor="#FFFFFFFF"
          android:textSize="28sp"
          android:maxLines="3"
          android:ellipsize="end"
          android:textDirection="locale"
          android:visibility="gone"
          app:layout_constrainedWidth="true"
          app:layout_constraintHorizontal_bias="0"
          app:layout_constraintHorizontal_chainStyle="packed"
          app:layout_constraintStart_toStartOf="parent"
          app:layout_constraintEnd_toStartOf="@id/episode_text"
          app:layout_constraintTop_toTopOf="parent" />

      <TextView android:id="@+id/episode_text"
          android:layout_width="wrap_content"
          android:layout_height="wrap_content"
          android:layout_marginStart="14dp"
          android:layout_marginEnd="24dp"
          android:fontFamily="@font/outfit_medium"
          android:maxLines="3"
          android:ellipsize="end"
          android:textColor="#B3FFFFFF"
          android:textSize="17sp"
          android:visibility="gone"
          app:layout_constrainedWidth="true"
          app:layout_goneMarginStart="0dp"
          app:layout_constraintStart_toEndOf="@id/title_text"
          app:layout_constraintEnd_toStartOf="@id/top_right"
          app:layout_constraintBaseline_toBaselineOf="@id/title_text" />

      <LinearLayout android:id="@+id/top_right"
          android:layout_width="wrap_content"
          android:layout_height="wrap_content"
          android:gravity="end"
          android:orientation="vertical"
          app:layout_constraintEnd_toEndOf="parent"
          app:layout_constraintTop_toTopOf="parent">

        <TextClock android:id="@+id/reloj_actual"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:fontFamily="@font/outfit_semibold"
            android:format12Hour="h:mm a"
            android:format24Hour="HH:mm"
            android:textColor="#FFFFFFFF"
            android:textSize="28sp" />

        <TextView android:id="@+id/termina_text"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:fontFamily="@font/outfit_medium"
            android:textColor="#B3FFFFFF"
            android:textSize="18sp" />

      </LinearLayout>

    </androidx.constraintlayout.widget.ConstraintLayout>

    <View
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1" />

    '''

xml, n3 = re.subn(
    r'<LinearLayout android:id="@\+id/popover"',
    lambda m: BARRA + '<LinearLayout android:id="@+id/popover"',
    xml,
    count=1,
)
if n3 == 0:
    errores.append("No se encontro el menu emergente (popover)")

with open(LAYOUT, "w", encoding="utf-8") as f:
    f.write(xml)

# =====================================================================
# 2) Codigo: "Termina a las" va a la barra de arriba
# =====================================================================
with open(PLAYER, encoding="utf-8") as f:
    codigo = f.read()

codigo, m1 = re.subn(
    r'private void updateTimeRemaining\(\) \{',
    lambda m: '''private void actualizarTerminaArriba(String texto) {
        final TextView termina = playerView.findViewById(R.id.termina_text);
        if (termina != null) {
            termina.setText(texto);
        }
    }

    private void updateTimeRemaining() {''',
    codigo,
    count=1,
)
codigo, m2 = re.subn(
    r'(player\.isCurrentMediaItemLive\(\)\) \{\s*)timeRemaining\.setText\(""\);',
    lambda m: m.group(1) + 'timeRemaining.setText("");\n            actualizarTerminaArriba("");',
    codigo,
    count=1,
)
codigo, m3 = re.subn(
    r'timeRemaining\.setText\(text\);',
    lambda m: '''timeRemaining.setText("-" + Utils.formatMilis(remainingMs));
        actualizarTerminaArriba(remainingMs > 0
                ? "Termina a las " + android.text.format.DateFormat.getTimeFormat(this).format(new java.util.Date(endsAt))
                : "");''',
    codigo,
    count=1,
)
if m1 == 0 or m2 == 0 or m3 == 0:
    errores.append("No se encontro updateTimeRemaining")

with open(PLAYER, "w", encoding="utf-8") as f:
    f.write(codigo)

if errores:
    print("ERROR: " + ", ".join(errores))
    sys.exit(1)

print("OK: titulo, hora y Termina a las arriba")
