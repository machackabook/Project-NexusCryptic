package org.cryptic.nexus;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.content.Intent;
import android.net.Uri;
import android.speech.tts.TextToSpeech;
import android.graphics.Color;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.ArrayAdapter;
import android.widget.TextView;
import org.json.JSONObject;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

/** Browser/ARC/Android bridge: SAF import/export only; never spawns a shell. */
public final class MainActivity extends Activity {
  private static final int CREATE_MANIFEST = 200;
  private static final int OPEN_MANIFEST = 201;
  private static final int OPEN_MIDI = 202;
  private static final String REPO = "https://github.com/machackabook/Project-NexusCryptic";
  private static final String[] ROLES = { "chromebook", "samsung", "home", "unknown" };
  private Spinner roleChoice;
  private EditText label;
  private TextView status;
  private TextToSpeech tts;

  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    ScrollView scroll = new ScrollView(this);
    LinearLayout layout = new LinearLayout(this);
    layout.setOrientation(LinearLayout.VERTICAL);
    layout.setPadding(30, 36, 30, 36);
    layout.setBackgroundColor(Color.rgb(7, 10, 22));
    scroll.addView(layout);
    TextView heading = new TextView(this);
    heading.setText("◈ CRYPTIC BRIDGE v6.0.1 — DEVELOPMENT");
    heading.setTextColor(Color.CYAN); heading.setTextSize(20);
    layout.addView(heading);
    TextView note = new TextView(this);
    note.setText("ChromeOS Android / Samsung exchange via SAF, Drive and Quick Share. No automatic Linux, SSH or Enclave access.");
    note.setTextColor(Color.WHITE);
    layout.addView(note);
    roleChoice = new Spinner(this);
    ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_dropdown_item, ROLES);
    roleChoice.setAdapter(adapter);
    String priorRole = getPreferences(MODE_PRIVATE).getString("role", "unknown");
    for (int i=0;i<ROLES.length;i++) if (ROLES[i].equals(priorRole)) roleChoice.setSelection(i);
    layout.addView(roleChoice);
    label = new EditText(this);
    label.setSingleLine(true); label.setHint("Device label (editable)");
    label.setText(getPreferences(MODE_PRIVATE).getString("label", "unnamed"));
    label.setTextColor(Color.WHITE); label.setHintTextColor(Color.LTGRAY);
    layout.addView(label);
    add(layout, "Save device identity", () -> {
      getPreferences(MODE_PRIVATE).edit().putString("role", role()).putString("label", deviceLabel()).apply();
      output("Saved identity: " + role() + " / " + deviceLabel());
    });
    add(layout, "Export route status JSON (Drive / Files)", () -> {
      Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
      intent.setType("application/json"); intent.addCategory(Intent.CATEGORY_OPENABLE);
      intent.putExtra(Intent.EXTRA_TITLE, "cryptic-device-v6.0.1.json");
      startActivityForResult(intent, CREATE_MANIFEST);
    });
    add(layout, "Review received route manifest", () -> open("application/json", OPEN_MANIFEST));
    add(layout, "Review .mid MIDI file", () -> open("*/*", OPEN_MIDI));
    add(layout, "Quick Share status (via share sheet)", () -> {
      Intent send = new Intent(Intent.ACTION_SEND);
      send.setType("text/plain");
      send.putExtra(Intent.EXTRA_TEXT, "CRYPTIC v6.0.1 device="+role()+"; status=operator_review_required; no remote session claimed");
      startActivity(Intent.createChooser(send, "Share status with an approved device"));
    });
    add(layout, "Open Cryptic GitHub workspace", () -> {
      Intent view = new Intent(Intent.ACTION_VIEW, Uri.parse(REPO));
      startActivity(view);
    });
    add(layout, "Speak device-assistance status", () -> {
      if (tts == null) {
        tts = new TextToSpeech(this, result -> {
          if (result == TextToSpeech.SUCCESS) {
            runOnUiThread(() -> {
              if (tts != null) {
                tts.setLanguage(Locale.getDefault());
                tts.speak("Cryptic bridge: local files available by permission. Remote execution disabled.", TextToSpeech.QUEUE_FLUSH, null, "cryptic-status");
              }
            });
          } else output("Speech service unavailable");
        });
      } else tts.speak("Cryptic bridge: device profile " + role(), TextToSpeech.QUEUE_FLUSH, null, "cryptic-status");
    });
    status = new TextView(this);
    status.setTextColor(Color.GREEN); status.setTextSize(13);
    status.setText("Native storage bridge READY FOR LOCAL FILE SELECTION. Remote channel NOT CONNECTED.");
    layout.addView(status);
    setContentView(scroll);
  }
  private void add(LinearLayout layout, String title, Runnable action) {
    Button button = new Button(this); button.setText(title);
    layout.addView(button, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
    button.setOnClickListener(v -> action.run());
  }
  private String role() { return roleChoice.getSelectedItem().toString(); }
  private String deviceLabel() {
    String s = label.getText().toString().replaceAll("[\\p{Cntrl}]", " ").trim();
    return s.length() > 80 ? s.substring(0, 80) : s;
  }
  private void output(String text) { status.setText(text); }
  private void open(String mime, int request) {
    Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
    i.addCategory(Intent.CATEGORY_OPENABLE); i.setType(mime);
    startActivityForResult(i, request);
  }
  private JSONObject manifest() throws Exception {
    JSONObject data = new JSONObject();
    data.put("schema", "cryptic.device.handoff.v6.0.1");
    data.put("version", "6.0.1");
    data.put("role", role());
    data.put("label", deviceLabel());
    data.put("android_api", Build.VERSION.SDK_INT);
    data.put("os", "android_runtime");
    data.put("runtime", "operator_must_verify_chromeos_arc_or_samsung");
    data.put("remote_connected", false);
    data.put("created_utc", new java.text.SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US) {{setTimeZone(java.util.TimeZone.getTimeZone("UTC"));}}.format(new java.util.Date()));
    return data;
  }
  private byte[] readLimited(Uri uri, int max) throws Exception {
    try (InputStream stream = getContentResolver().openInputStream(uri); ByteArrayOutputStream buffer = new ByteArrayOutputStream()) {
      if (stream == null) throw new Exception("Document unavailable");
      byte[] data = new byte[4096]; int n; int total=0;
      while ((n = stream.read(data)) != -1) {
        total += n; if (total > max) throw new Exception("Document too large");
        buffer.write(data, 0, n);
      }
      return buffer.toByteArray();
    }
  }
  @Override protected void onActivityResult(int request, int result, Intent data) {
    super.onActivityResult(request, result, data);
    if (result != RESULT_OK || data == null || data.getData() == null) return;
    try {
      Uri uri = data.getData();
      if (request == CREATE_MANIFEST) {
        try (OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
          if (out == null) throw new Exception("Cannot write selected location");
          out.write(manifest().toString(2).getBytes(StandardCharsets.UTF_8));
        }
        output("Manifest saved. Open in Drive/Quick Share explicitly; no automatic sync.");
      } else if (request == OPEN_MANIFEST) {
        JSONObject received = new JSONObject(new String(readLimited(uri, 65536), StandardCharsets.UTF_8));
        if (!"cryptic.device.handoff.v6.0.1".equals(received.optString("schema"))) throw new Exception("Unexpected schema");
        output("UNTRUSTED received manifest: role=" + received.optString("role") + "; label=" + received.optString("label") + ". Review manually; imported data never executes commands.");
      } else if (request == OPEN_MIDI) {
        byte[] input = readLimited(uri, 8 * 1024 * 1024);
        boolean header = input.length >= 4 && input[0]=='M' && input[1]=='T' && input[2]=='h' && input[3]=='d';
        output(header ? "MIDI header detected. Playback/device USB-MIDI routing not enabled." : "Not a standard MIDI file (missing MThd header).");
      }
    } catch (Exception e) { output("Document operation failed: " + e.getMessage()); }
  }
  @Override protected void onDestroy() {
    if (tts != null) { tts.stop(); tts.shutdown(); tts = null; }
    super.onDestroy();
  }
}