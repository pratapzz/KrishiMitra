package app.krishimitra.fielddemo;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.widget.Toast;

/** Keep camera, GPS, speech and file downloads in the user's trusted browser. */
public final class MainActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse("https://krishimitra-india.onrender.com/"));
        Bundle options = new Bundle();
        options.putBinder("android.support.customtabs.extra.SESSION", null);
        options.putInt("android.support.customtabs.extra.TOOLBAR_COLOR", 0xffd5efe3);
        intent.putExtras(options);
        try {
            startActivity(intent);
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, "Install a web browser to use KrishiMitra.", Toast.LENGTH_LONG).show();
        }
        finish();
    }
}
