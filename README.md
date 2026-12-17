# KrishiMitra

<img src="frontend/public/meadow/farmer.svg" width="125" align="right" alt="KrishiMitra farmer">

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

After installing the Python and AI dependencies, run `.venv/bin/python setup_ai.py --bengali-voice` before starting the server for a non-commercial preview. This installs multilingual E5 retrieval and a Bengali neural voice under `models/mitra`. Leave out the flag for retrieval alone. These downloads are optional and excluded from the small Docker image. The assistant selects localized farming guidance using semantic similarity and topic rules. Unsupported questions may require local extension advice.

The microphone uses browser speech recognition, which may use the browser vendor's speech service. Final transcripts are submitted automatically. Bengali playback uses the app server, with a matching browser voice as fallback. No external speech API key is needed. If autoplay is blocked, tap Listen. Microphone access requires HTTPS or localhost.

Bengali speech uses the [ONNX conversion](https://huggingface.co/PRAMSSS/mms-tts-bengali-webgpu) of Meta's [MMS Bengali model](https://huggingface.co/facebook/mms-tts-ben), licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). For commercial deployments omit the voice download and use an appropriately licensed voice.

## Phone sign-in and storage

With SMS settings absent, open `/?login=1&lang=bn` on a supported phone. Register a passkey once, then enter the same Indian mobile number and unlock the saved passkey. Set `KRISHIMITRA_ORIGIN` to the exact public HTTPS origin, including any nonstandard port, and use a stable domain. Local preview origins are also supported. A passkey authenticates its holder. The number is an unverified label. Registering again makes a separate profile, even for the same number. Losing the passkey without a synchronized backup loses access. To require verified phone ownership instead, configure [Twilio Verify](DEMO.md#sms-login). The two account types are separate.

FastAPI uses SQLite. Set `KRISHIMITRA_DB_PATH` to a database file on a persistent volume. Back up the entire parent directory, including the sibling `.accounts.db` and `demo-profiles/` databases. Device PINs and biometrics stay on the device. The server stores the public key, credential ID, counter and salted phone digest. Sessions, challenges, rate limits and market cache use process memory. Run one worker. Restarting requires a new sign-in. For multi-instance production use a shared database and session store.

## Mandi and farm returns

Open `/?tab=mandi&lang=bn`. The app reads the available state listing from [Commodity Online](https://www.commodityonline.com/mandiprices/potato/west-bengal). Coverage depends on the public HTML and can be incomplete. Check source terms before redistribution. Only dated rupees-per-quintal observations for the same commodity and state qualify. Successful requests are cached for 30 minutes. Failed fetches retain a marked last observation for five minutes before retry. Only a fresh observation dated today in India fills the sale price automatically.

Rebuild the state averages with `python prepare_yields.py crop_yield.csv` using [the state crop dataset](https://www.kaggle.com/datasets/akshatgupta7/crop-yield-in-indian-states-dataset). Divide total tonnes by total hectares over the last three to five available years and multiply by ten. These are historical benchmarks. Use local records when available. For paddy, divide rice yield by the editable milling fraction, initially 0.67. No rice price is used for paddy.

Estimated harvest in quintals equals hectares times yield. Saleable quantity excludes the entered loss percentage. Gross income equals saleable quintals times price. Net income subtracts all entered costs. Break-even price divides costs by saleable quintals. Check that any imported ledger total covers exactly this crop and plot. The calculator does not save scenarios or predict future prices.

## Optional personal Gemini connection

Open Google Gemini in Ask Mitra or Leaf Check. Use your own [Google AI Studio](https://aistudio.google.com/apikey) key with the Gemini API enabled. Use a project with billing disabled if you only want free quota. Availability varies. This is a personal preview option. Never ship a shared key in browser code. The key stays in tab memory until disconnect or reload. Explicit submissions send the question or compressed photo with observations to Google directly. Free-tier inputs may be used to improve Google products. Avoid personal data. Farm records, navigation, weather and safety checks remain app-controlled. If generation fails, the app identifies the local fallback.
