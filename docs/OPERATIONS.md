# Running KrishiMitra

## Hosting

The Docker build serves the interface and API together. It downloads the checksum-verified leaf model. The hosted guide uses topic rules and crop-name lookup. Monitor memory when running photo and speech inference together. The larger optional E5 search model runs locally. Deploy the Render blueprint in `render.yaml` or build locally with `docker build -t krishimitra .` and run `docker run --rm -p 10000:10000 krishimitra`. Verify `/api/health` and test a prediction after launch. Use HTTPS for camera, microphone and location.

The free demo uses temporary SQLite storage. Restarts or redeploys can erase records. Guest profiles are browser-specific. Use a persistent volume with KRISHIMITRA_DB_PATH and configure verified access before storing real farm records. Keep credentials in host environment settings.

### Ask Mitra voice and retrieval

The animated farmer uses the male [Indic Tiny TTS Bengali voice](https://huggingface.co/sulabhkatiyar/indic-tiny-tts-bengali) trained on AI4Bharat Rasa. Install requirements-ai.txt and run `python setup_voice.py` for local playback. The Docker build includes this voice. See frontend/public/mitra for attribution and license. Device voices handle other languages.

With Google assistance enabled, the microphone sends up to 20 seconds of speech to Gemini for transcription and a farming answer in one request. Tap again to send early or discard before sending. Without consent or after the limit, the app uses browser speech recognition where available.

#### Optional legacy voice and retrieval

After installing the Python and AI dependencies, run `.venv/bin/python setup_ai.py --bengali-voice` before starting the server for a non-commercial preview. This installs multilingual E5 retrieval and a Bengali neural voice under `models/mitra`. Leave out the flag for retrieval alone. These downloads are optional and excluded from the small Docker image. The assistant selects localized farming guidance using semantic similarity and topic rules. Unsupported questions may require local extension advice.

The microphone uses browser speech recognition, which may use the browser vendor's speech service. Final transcripts are submitted automatically. Bengali playback uses the app server, with a matching browser voice as fallback. No external speech API key is needed. If autoplay is blocked, tap Listen. Microphone access requires HTTPS or localhost.

Bengali speech uses the [ONNX conversion](https://huggingface.co/PRAMSSS/mms-tts-bengali-webgpu) of Meta's [MMS Bengali model](https://huggingface.co/facebook/mms-tts-ben), licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). For commercial deployments omit the voice download and use an appropriately licensed voice.

## Google sign-in and storage

Create a Google Identity Services web client with the exact app origins, including the local preview port. Set `GOOGLE_CLIENT_ID` on the server and restart. Open `/?login=1&lang=bn`. First sign-in creates a separate KrishiMitra password. Returning Google users select the same verified account and go straight to their farm. Email login uses the linked address and KrishiMitra password. Accounts created before email linking need one Google sign-in first. Remember Me lasts up to seven days and logout revokes it. Guest access is separate. Use a single worker for in-memory login challenges and sessions.

For Supabase, apply both migrations in `supabase/migrations` in filename order to a dedicated project. Store the PostgreSQL connection URI in the server secret `KRISHIMITRA_DATABASE_URL`. Use a trusted server connection with access to the private schema. Without the URI, back up the entire persistent SQLite directory containing `KRISHIMITRA_DB_PATH`, the accounts database and the profiles. Changing storage backends does not migrate existing accounts.

## Market and farm returns

Open the app and choose Market in the bottom navigation. The app reads the available state listing from data.gov.in when configured with `DATA_GOV_API_KEY`, with [ACROP](https://acrop.app/prices/potato/west-bengal) as a fallback. Coverage depends on the public HTML and can be incomplete. Check source terms before redistribution. Only dated rupees-per-quintal observations for the same commodity and state qualify. Successful requests are cached for 30 minutes. Failed fetches retain a marked last observation for five minutes before retry. Only a fresh observation dated today in India fills the sale price automatically.

Rebuild the state averages with `python prepare_yields.py crop_yield.csv` using [the state crop dataset](https://www.kaggle.com/datasets/akshatgupta7/crop-yield-in-indian-states-dataset). Divide total tonnes by total hectares over the last three to five available years and multiply by ten. These are historical benchmarks. Use local records when available. For paddy, divide rice yield by the editable milling fraction, initially 0.67. No rice price is used for paddy.

Estimated harvest in quintals equals hectares times yield. Saleable quantity excludes the entered loss percentage. Gross income equals saleable quintals times price. Net income subtracts all entered costs. Break-even price divides costs by saleable quintals. Check that any imported ledger total covers exactly this crop and plot. The calculator does not save scenarios or predict future prices.

## Shared Gemini access

Set `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey) only on the server. Chat and voice use a separate opt-in. If a photo match is unclear, additional review is enabled by default with a notice and an option to switch it off before submitting. It can send the image, crop name and symptoms to Google. Avoid personal data. Charges and availability depend on the Google project. Local guidance remains available.

Daily attempts reset at midnight in India. Defaults are `GEMINI_CHAT_LIMIT=10` and `GEMINI_LEAF_LIMIT=3` per account or guest IP, with `GEMINI_DAILY_CAP=60` across both features and all users. Failed requests also count.

### PostgreSQL TLS on Render

The Docker image includes the public Supabase Root 2021 CA at `/app/src/supabase-root-2021.crt` for the Supabase pooler. Keep `sslmode=verify-full` and set the connection URI's `sslrootcert` parameter to that container path. A path on the developer laptop will not resolve inside Docker. Use the CA provided by your own host if it differs. Never put the connection URI, a client private key or the database password in the repository.

After deployment, check `/api/health` and `/api/help/usage`. The latter reads the usage ledger and verifies that the application can reach the private tables. Keep the host's secrets out of build arguments and the Android bundle.
