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
