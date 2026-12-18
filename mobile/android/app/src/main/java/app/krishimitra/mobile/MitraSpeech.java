package app.krishimitra.mobile;

import android.os.Handler;
import android.os.Looper;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.Locale;

@CapacitorPlugin(name = "MitraSpeech")
public class MitraSpeech extends Plugin {
    private final Handler main = new Handler(Looper.getMainLooper());
    private TextToSpeech engine;
    private PluginCall pending;
    private boolean ready;

    @PluginMethod public void speak(PluginCall call) {
        main.post(() -> {
            cancel();
            pending = call;
            if (ready) { play(); return; }
            if (engine != null) return;
            engine = new TextToSpeech(getContext(), status -> main.post(() -> {
                if (engine == null) return;
                if (status != TextToSpeech.SUCCESS) {
                    engine.shutdown();
                    engine = null;
                    if (pending != null) finish(pending.getCallbackId(), false);
                    return;
                }
                ready = true;
                engine.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                    public void onStart(String id) {}
                    public void onDone(String id) { main.post(() -> finish(id, true)); }
                    public void onError(String id) { main.post(() -> finish(id, false)); }
                });
                if (pending != null) play();
            }));
        });
    }

    private void play() {
        Locale locale = Locale.forLanguageTag(pending.getString("locale", "en-IN"));
        String id = pending.getCallbackId();
        String text = pending.getString("text", "");
        if (engine.setLanguage(locale) < 0 || text.isEmpty()) { finish(id, false); return; }
        boolean male = false;
        if (engine.getVoices() != null) {
            for (Voice voice : engine.getVoices()) {
                if (voice.getLocale().equals(locale) && !voice.isNetworkConnectionRequired()
                    && voice.getName().toLowerCase(Locale.ROOT).matches(".*[-_](male|[a-z]+-m[0-9]+)([-_].*)?")) {
                    male = engine.setVoice(voice) == TextToSpeech.SUCCESS;
                    if (male) break;
                }
            }
        }
        engine.setPitch(male ? 1f : .91f);
        engine.setSpeechRate(.95f);
        if (engine.speak(text, TextToSpeech.QUEUE_FLUSH, null, id) == TextToSpeech.ERROR)
            finish(id, false);
    }

    private void finish(String id, boolean ok) {
        if (pending == null || !pending.getCallbackId().equals(id)) return;
        if (ok) pending.resolve(); else pending.reject("Speech unavailable");
        pending = null;
    }

    private void cancel() {
        if (ready) engine.stop();
        if (pending != null) finish(pending.getCallbackId(), true);
    }

    @PluginMethod public void stop(PluginCall call) { main.post(() -> { cancel(); call.resolve(); }); }
    @Override protected void handleOnDestroy() {
        cancel();
        if (engine != null) engine.shutdown();
        engine = null;
        ready = false;
    }
}
