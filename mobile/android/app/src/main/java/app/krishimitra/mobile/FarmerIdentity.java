package app.krishimitra.mobile;

import android.os.CancellationSignal;
import androidx.core.content.ContextCompat;
import androidx.credentials.CredentialManager;
import androidx.credentials.CredentialManagerCallback;
import androidx.credentials.GetCredentialRequest;
import androidx.credentials.GetCredentialResponse;
import androidx.credentials.exceptions.GetCredentialException;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption;
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential;

/** The server verifies the ID token, audience and single-use nonce before issuing a session. */
@CapacitorPlugin(name = "FarmerIdentity")
public class FarmerIdentity extends Plugin {
    @PluginMethod
    public void signIn(PluginCall call) {
        String clientId = call.getString("clientId");
        String nonce = call.getString("nonce");
        if (clientId == null || nonce == null || nonce.isEmpty()) {
            call.reject("Missing sign-in configuration");
            return;
        }
        GetSignInWithGoogleOption option = new GetSignInWithGoogleOption.Builder(clientId)
            .setNonce(nonce).build();
        GetCredentialRequest request = new GetCredentialRequest.Builder()
            .addCredentialOption(option).build();
        CredentialManager.create(getActivity()).getCredentialAsync(getActivity(), request,
            new CancellationSignal(), ContextCompat.getMainExecutor(getActivity()),
            new CredentialManagerCallback<GetCredentialResponse, GetCredentialException>() {
                @Override public void onResult(GetCredentialResponse result) {
                    try {
                        GoogleIdTokenCredential token = GoogleIdTokenCredential.createFrom(result.getCredential().getData());
                        JSObject data = new JSObject();
                        data.put("credential", token.getIdToken());
                        call.resolve(data);
                    } catch (Exception e) {
                        call.reject("Invalid sign-in response");
                    }
                }
                @Override public void onError(GetCredentialException error) {
                    if (error instanceof androidx.credentials.exceptions.GetCredentialCancellationException) {
                        call.reject("Sign-in cancelled", "CANCELLED");
                    } else {
                        call.reject("Google sign-in unavailable", "UNAVAILABLE");
                    }
                }
            });
    }
}
