<div align="center">
  <img src="frontend/public/krishimitra-logo.png" width="96" alt="KrishiMitra farmer" />
  <h1>KrishiMitra · কৃষিমিত্র · कृषिमित्र</h1>
  <p>Farm planning, crop health and market prices for growers in India.</p>
  <p><strong>বাংলা · हिन्दी · English</strong> &nbsp; | &nbsp; Web and Android</p>
  <p><a href="https://krishimitra-india.onrender.com/"><strong>Open KrishiMitra</strong></a> · <a href="#run-locally">Local setup</a> · <a href="mobile/README.md">Android build</a> · <a href="docs/OPERATIONS.md">Configuration</a></p>
</div>

KrishiMitra helps farmers decide what to grow, track changes in their fields and estimate what a harvest could earn. A grower can compare crops against a soil report, record a leaf problem and revisit the observation alongside costs and market prices.

Choose **Explore as a guest** to get started without an account. Farm setup is optional. Sign in to keep farm records with your account. Select any screenshot below to open the full-size image.

## Plan a crop

| Welcome | Home | Local weather | Crop Advisor |
|:---:|:---:|:---:|:---:|
| [![Farmer illustration on the welcome screen](docs/screens/welcome.png)](docs/screens/welcome.png) | [![Home with farm shortcuts and Kolkata weather](docs/screens/home.png)](docs/screens/home.png) | [![Expanded forecast with humidity and wind](docs/screens/weather.png)](docs/screens/weather.png) | [![Rice ranks first for the example soil readings](docs/screens/advisor.png)](docs/screens/advisor.png) |

- **Weather** uses device location or a place you select. Expand the card to see the forecast, humidity and wind.
- **Crop Advisor** compares nitrogen, phosphorus, potassium, temperature, humidity, soil pH and rainfall. It ranks the three closest crops by how closely your readings match the five nearest samples for each crop. Each percentage measures similarity, not the likelihood of a successful harvest. Select **Edit readings** to change one value while keeping the other six.
- **My Farm** keeps land details and crop records together. Use the diary to track observations and the budget to record expenses.

## Follow up in the field

| Mitra Help | Leaf Check | Crop prices | Fertilizer costs |
|:---:|:---:|:---:|:---:|
| [![A Bengali conversation about waterlogged tomatoes](docs/screens/mitra.png)](docs/screens/mitra.png) | [![Apple leaf with possible scab and follow-up steps](docs/screens/apple.png)](docs/screens/apple.png) | [![Market prices and harvest return estimate](docs/screens/market.png)](docs/screens/market.png) | [![Two bags of urea with a total reference cost of ₹533](docs/screens/fertilizer.png)](docs/screens/fertilizer.png) |

**Mitra Help** accepts typed questions and supports voice input on compatible devices. For a leaf check, photograph one leaf in daylight. Crop and symptom notes are optional. Save the observation to a crop journey to track whether the problem spreads. The example above uses a labeled [PlantDoc apple scab photo](https://github.com/pratikkayal/PlantDoc-Dataset/tree/5467f6012d78d1c446145d5f582da6096f852ae8/test/Apple%20Scab%20Leaf).

**Market** shows the market, date and unit for available crop prices. Enter your own quote when local observations are missing. Adjust expected losses and costs to estimate net income and break-even price. Fertilizer calculations accept a shop quote in place of the national reference price. For example, two 45 kg bags at ₹280 each cost ₹560 for 90 kg.

## Data and reliability

| Data | Coverage and interpretation |
|---|---|
| [Crop recommendations](docs/MODEL_CARD.md) | The random forest compares 22 crops using 2,200 benchmark records. Its 99.55% accuracy on 440 held-out rows measures benchmark classification. Field results also depend on variety, season and water access. |
| [Leaf screening](models/leaf/README.md) | The base model covers 38 PlantVillage classes. A second classifier used 484 PlantDoc field photos across 27 labels. On 121 validation images, first-choice matches improved from 32 to 47. Confirm suspected disease with a local agricultural specialist before treatment. |
| [Locations](frontend/public/india/SOURCES.txt) | The locality directory is a snapshot. Market selection covers all 36 states and union territories. Historical yield estimates and recent prices are available only for some regions and crops. |

Market observations come from [AGMARKNET via data.gov.in](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) when configured, with [ACROP](https://acrop.app/prices/potato/west-bengal) as a fallback. Fertilizer reference prices come from a [dated Government of India bulletin](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2348836&lang=1&reg=3). Check the observation date before using a price. Screenshots illustrate example conditions.

**Photo privacy.** Leaf Check sends the image to the KrishiMitra server. If the first result is uncertain, optional further review can send the photo and notes to Google. You can disable this before submission. Keep faces and personal documents out of the frame.

## Run locally

Install Python 3.11 or 3.12, Node.js 24 and npm. The first setup downloads dependencies and verifies the leaf model checksum.

```sh
git clone https://github.com/pratapzz/KrishiMitra.git
cd KrishiMitra
python3 preview.py --setup
```

Open [localhost on port 8775](http://127.0.0.1:8775/). For subsequent starts, run `python3 preview.py`.

### Application structure

| Component | Responsibility |
|---|---|
| [React and TypeScript](frontend/src) | Shared screens, translations, device inputs and API client |
| [FastAPI](backend) | Accounts, farm records, weather, market data and optional Gemini requests |
| [Crop logic](src) and [models](models) | Crop ranking, historical data and leaf screening |
| [Capacitor](mobile) | Android 8+ app with a bundled interface and a remote API |
| [Database migrations](supabase/migrations) | Persistent PostgreSQL storage for hosted installations |

See the [architecture](docs/ARCHITECTURE.md) and [operations guide](docs/OPERATIONS.md) for Google sign-in, Gemini limits and storage configuration. Local installations can use SQLite. Configure persistent storage before saving farm records on a temporary host. Keep API keys and database credentials on the server.

### Development checks

```sh
.venv/bin/python -m pytest -q -rs
npm --prefix frontend run lint
node --test frontend/tests/*.mjs
npm --prefix frontend run build
```

For Android, follow the [build and device checklist](mobile/README.md) or run the [APK workflow](https://github.com/pratapzz/KrishiMitra/actions/workflows/android.yml). Android sign-in requires the package name and signing certificate to be registered with Google.

## Maintainers

Developed and maintained by **Sujay Paul** and **Pratap Paul**.

[Report an issue](https://github.com/pratapzz/KrishiMitra/issues) · [Voice credits](frontend/public/mitra/CREDITS.md) · [Dataset notes](data/raw/DATASET_README.md)
