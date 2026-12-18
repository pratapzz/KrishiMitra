# KrishiMitra

<img src="frontend/public/krishimitra-logo.png" width="125" align="right" alt="KrishiMitra farmer">

A mobile farming companion in **Bengali, Hindi and English**. Compare crops using soil readings and rainfall, check local weather, photograph a leaf, ask Mitra a question and keep a crop diary with expenses.

[Demo walkthrough](DEMO.md) · [Architecture](docs/ARCHITECTURE.md) · [Model card](docs/MODEL_CARD.md) · [Location sources](frontend/public/india/SOURCES.txt)

## Run locally

Install Python 3.11 or 3.12 and Node.js 24 with npm. The first launch downloads dependencies and verifies the leaf model.

```sh
git clone https://github.com/pratapzz/KrishiMitra.git
cd KrishiMitra
python3 preview.py --setup
```

Open http://127.0.0.1:8775 and choose guest access. For later runs use `python3 preview.py`. To enable multilingual semantic search locally run `.venv/bin/python setup_ai.py` before launch.

## Present the demo

Use fictional farm details. Start with My Crops → Crop Advisor and try the example. Compare three suggestions, then open Crop Journey. Show the weather location, switch languages, and try a clear leaf photo. For the separate offline rehearsal with a sample budget see [DEMO.md](DEMO.md).

## Project layout

| Directory | Purpose |
| --- | --- |
| frontend | React interface, illustrations, translations and Indian location lists |
| backend | FastAPI, voice routing, SMS verification and leaf screening |
| src | Crop advice, weather, storage, reports and training logic |
| data, models | Dataset, fitted crop pipeline and metadata |
| notebooks, reports | Model evaluation and reproducible analysis |
| tests | API, data, prediction and localization checks |

## Hosting

The Docker build serves the interface and API together. It downloads the checksum-verified leaf model. The free service uses multilingual guide and crop-name lookup to stay within 512 MB. The larger optional E5 search model runs locally. Deploy the Render blueprint in `render.yaml` or build locally with `docker build -t krishimitra .` and run `docker run --rm -p 10000:10000 krishimitra`. Verify `/api/health` and test a prediction after launch. Use HTTPS for camera, microphone and location.

The free demo uses temporary SQLite storage. Restarts or redeploys can erase records. Guest profiles are browser-specific. Use a persistent volume with KRISHIMITRA_DB_PATH and configure verified access before storing real farm records. See [SMS configuration](DEMO.md#sms-login). Keep credentials in host environment settings.

## Contributing

Create a branch from current main, run the checks below and open a pull request. Keep secrets, local databases and downloaded weights out of Git.

```sh
.venv/bin/python -m pytest -q -rs
npm --prefix frontend run lint
npm --prefix frontend run build
.venv/bin/python demo.py --check
```

## Limits

Educational decision support. The crop classifier covers 22 crops and 2,200 observations. Indian crop history adds regional context. Leaf screening covers 38 classes and cannot diagnose rice diseases. Confirm field decisions with a local agriculture specialist.

## Android testing

Run **Actions → Android test APK → Run workflow**. Extract the APK from the artifact on an Android 7+ device. The launcher opens the hosted site in a Custom Tab or the default browser. Internet access is required. Browser permissions control the camera, speech and location features. Each build uses a temporary test key, so uninstall an older APK before installing a new one. Keep production signing keys separate.

### Ask Mitra voice and retrieval

The animated farmer uses the male [Indic Tiny TTS Bengali voice](https://huggingface.co/sulabhkatiyar/indic-tiny-tts-bengali) trained on AI4Bharat Rasa. Install requirements-ai.txt and run `python setup_voice.py` for local playback. The Docker build includes this voice. See frontend/public/mitra for attribution and license. Device voices handle other languages.

With Google assistance enabled, the microphone sends up to 20 seconds of speech to Gemini for transcription and a farming answer in one request. Tap again to send early or discard before sending. Without consent or after the limit, the app uses browser speech recognition where available.

#### Optional legacy voice and retrieval

After installing the Python and AI dependencies, run `.venv/bin/python setup_ai.py --bengali-voice` before starting the server for a non-commercial preview. This installs multilingual E5 retrieval and a Bengali neural voice under `models/mitra`. Leave out the flag for retrieval alone. These downloads are optional and excluded from the small Docker image. The assistant selects localized farming guidance using semantic similarity and topic rules. Unsupported questions may require local extension advice.

The microphone uses browser speech recognition, which may use the browser vendor's speech service. Final transcripts are submitted automatically. Bengali playback uses the app server, with a matching browser voice as fallback. No external speech API key is needed. If autoplay is blocked, tap Listen. Microphone access requires HTTPS or localhost.

Bengali speech uses the [ONNX conversion](https://huggingface.co/PRAMSSS/mms-tts-bengali-webgpu) of Meta's [MMS Bengali model](https://huggingface.co/facebook/mms-tts-ben), licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). For commercial deployments omit the voice download and use an appropriately licensed voice.

## Google sign-in and storage

Create a Google Identity Services web client with the exact app origins, including the local preview port. Set `GOOGLE_CLIENT_ID` on the server and restart. Open `/?login=1&lang=bn`. First sign-in creates a separate KrishiMitra password. Returning users choose the same Google account and enter that app password. Guest access is separate. Use a single worker for in-memory login challenges and sessions.

For Supabase, apply the migration in `supabase/migrations` to a dedicated project. Store the PostgreSQL connection URI in the server secret `KRISHIMITRA_DATABASE_URL`. Use a trusted server connection with access to the private schema. Without the URI, back up the entire persistent SQLite directory containing `KRISHIMITRA_DB_PATH`, the accounts database and the profiles. Changing storage backends does not migrate existing accounts.

## Mandi and farm returns

Open the app and choose Mandi in the bottom navigation. The app reads the available state listing from data.gov.in when configured with `DATA_GOV_API_KEY`, with [ACROP](https://acrop.app/prices/potato/west-bengal) as a fallback. Coverage depends on the public HTML and can be incomplete. Check source terms before redistribution. Only dated rupees-per-quintal observations for the same commodity and state qualify. Successful requests are cached for 30 minutes. Failed fetches retain a marked last observation for five minutes before retry. Only a fresh observation dated today in India fills the sale price automatically.

Rebuild the state averages with `python prepare_yields.py crop_yield.csv` using [the state crop dataset](https://www.kaggle.com/datasets/akshatgupta7/crop-yield-in-indian-states-dataset). Divide total tonnes by total hectares over the last three to five available years and multiply by ten. These are historical benchmarks. Use local records when available. For paddy, divide rice yield by the editable milling fraction, initially 0.67. No rice price is used for paddy.

Estimated harvest in quintals equals hectares times yield. Saleable quantity excludes the entered loss percentage. Gross income equals saleable quintals times price. Net income subtracts all entered costs. Break-even price divides costs by saleable quintals. Check that any imported ledger total covers exactly this crop and plot. The calculator does not save scenarios or predict future prices.

## Shared Gemini access

Set `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey) only on the server. With consent, questions and leaf photos are sent to Google. Avoid personal data. Charges and availability depend on the Google project. Local guidance remains available.

Daily attempts reset at midnight in India. Defaults are `GEMINI_CHAT_LIMIT=10` and `GEMINI_LEAF_LIMIT=3` per account or guest IP, with `GEMINI_DAILY_CAP=60` across both features and all users. Failed requests also count.
