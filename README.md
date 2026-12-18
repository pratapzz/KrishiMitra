<div align="center">
  <img src="frontend/public/krishimitra-logo.png" width="108" alt="KrishiMitra farmer" />
  <h1>KrishiMitra · কৃষিমিত্র · कृषिमित्र</h1>
  <p><strong>Which crop fits my soil? What happened to this leaf? Can I cover my costs?</strong></p>
  <p>One farm companion for Bengali, Hindi and English speakers.</p>
  <p><a href="https://krishimitra-ciya.onrender.com/">Try the web demo</a> · <a href="DEMO.md">Presenter guide</a> · <a href="mobile/README.md">Android setup</a> · <a href="docs/MODEL_CARD.md">Model results</a></p>
</div>

**Doomsnight 2026 · GDG On Campus NSEC**<br>
AI-Based Smart Crop Recommendation System · Tier 1

A farmer deciding what to plant needs to connect a soil report with rainfall, crop health and local prices. KrishiMitra puts those decisions in one place. Start with a sample field, compare three crops, photograph a damaged leaf and calculate what a purchase or sale could cost.

**For a quick tour**, choose **Get started → Explore as a guest**, select a language and skip farm setup. The free web service may take a minute to wake up. The screenshots below show the latest local build with a sample Kolkata location. Tap any image to enlarge it.

| Start in your language | See today's field conditions | Compare crop suggestions |
|:---:|:---:|:---:|
| [![Welcome screen with KrishiMitra’s farmer](docs/screens/welcome.png)](docs/screens/welcome.png) | [![Home with Kolkata weather and farm shortcuts](docs/screens/home.png)](docs/screens/home.png) | [![Crop Advisor ranks rice first for the example readings](docs/screens/advisor.png)](docs/screens/advisor.png) |

## A two-minute demo for judges

| Time | What to do | What to look for |
|---|---|---|
| 0:00 | Open **Crop Advisor → Try an example → Check Crop Suggestion**. | Rice ranks first for the sample. **Edit readings** restores all seven inputs so you can change one and compare. |
| 0:30 | In **Mitra Help**, ask “বৃষ্টির পরে টমেটোর ক্ষেতে জল জমে থাকলে কী করব?” | The farmer asks what to do after rain leaves a tomato field waterlogged. Mitra replies in Bengali. Typing works without a microphone. |
| 0:55 | Select **Leaf check** and upload a close-up of one leaf. Leave crop and symptoms blank. | The result opens above the next steps. **Change information** brings the photo and notes back. Look for uncertainty when the evidence is weak. |
| 1:25 | Open **Market → Fertilizer cost**. Select urea and enter two bags. | At the displayed reference price of ₹266.50 per 45 kg bag, 90 kg costs ₹533. Enter a shop quote of ₹280 and the total changes to ₹560. |
| 1:45 | Switch to **Crop prices** and select West Bengal and potato. | Check the market name, observation date and unit before estimating returns. A missing price can be entered manually. |

## From a photo to a field note

| Ask in Bengali | Check an apple leaf | Expand the weather card |
|:---:|:---:|:---:|
| [![Bengali question and answer about a flooded tomato field](docs/screens/mitra.png)](docs/screens/mitra.png) | [![Apple photo with possible scab and three next steps](docs/screens/apple.png)](docs/screens/apple.png) | [![Expanded weather with humidity, wind and forecast](docs/screens/weather.png)](docs/screens/weather.png) |

The apple example uses a labeled [PlantDoc apple scab photo](https://github.com/pratikkayal/PlantDoc-Dataset/tree/5467f6012d78d1c446145d5f582da6096f852ae8/test/Apple%20Scab%20Leaf). The result is a possibility to investigate. Confirm the cause with a local agricultural specialist before treatment. With a farm and crop journey, you can save the observation, guidance and date for follow-up.

**Photo privacy.** The app sends the image to the KrishiMitra server. When identification is unclear, an optional automatic review can share the photo and notes with Google. You can turn this off before checking. Avoid faces, personal documents and location details. A failed review or exhausted quota leaves the first guidance available.

## Understand the cost before buying or selling

<table>
<tr><th>Crop prices</th><th>Fertilizer cost</th></tr>
<tr>
<td align="center"><a href="docs/screens/market.png"><img src="docs/screens/market.png" width="300" alt="West Bengal potato prices at Gajol APMC with the date and price per quintal"></a></td>
<td align="center"><a href="docs/screens/fertilizer.png"><img src="docs/screens/fertilizer.png" width="300" alt="Two bags of urea weighing 90 kg with a total reference cost of 533 rupees"></a></td>
</tr>
<tr><td>Choose a state, crop and market. Estimate saleable yield, net income and break-even price with your own loss and cost assumptions.</td><td>Compare urea and DAP by bag or kilogram. Enter a local quote to replace the national reference price in the calculation.</td></tr>
</table>

Market observations come from [AGMARKNET via data.gov.in](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) when configured, with [ACROP](https://acrop.app/prices/potato/west-bengal) as a fallback. Fertilizer reference prices come from a [dated Government of India bulletin](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2348836&lang=1&reg=3). The screenshots are examples. Prices, availability and weather change.

## What the models can tell us

| Feature | Evidence | Limit |
|---|---|---|
| Crop Advisor | A random forest compares nitrogen, phosphorus, potassium, temperature, humidity, pH and rainfall across 22 crops. The benchmark contains 2,200 rows. | The reported 99.55% accuracy is on 440 held-out benchmark rows. It does not measure field success or profit. Lab units, season and water access matter. [Evaluation details](docs/MODEL_CARD.md) |
| Leaf Check | MobileNet screens 38 PlantVillage classes. An additional classifier was trained using 484 distinct PlantDoc field photos across 27 labels. | In a 121-photo validation split, first-choice matches rose from 32 to 47. That is still limited. These counts evaluate the classifiers, not the complete app or Gemini. [Training notes](models/leaf/README.md) |
| Mitra Help | A multilingual farming guide supports typed questions. Optional voice and Gemini features depend on device support, server configuration and quota. | Answers can be incomplete. The assistant avoids chemical dosing and recommends local expertise for uncertain cases. |

**Next field trial.** Collect consented photos from local farms, particularly rice and jute. Have specialists label them, separate farms between training and evaluation, and report correct, incorrect and inconclusive results for each crop.

## Run it locally

Use Python 3.11 or 3.12, Node.js 24 and npm. The first run needs internet for dependencies and the checksum-verified leaf model.

```sh
git clone https://github.com/pratapzz/KrishiMitra.git
cd KrishiMitra
python3 preview.py --setup
```

Open [localhost on port 8775](http://127.0.0.1:8775/). For later launches use `python3 preview.py`. For a repeatable presentation with a fictional farm, budget and crop diary, follow the [seeded rehearsal](DEMO.md). Use fictional data on shared demo devices.

## Build and verify

The [React interface](frontend/src) runs in a browser and inside the [Capacitor Android app](mobile). [FastAPI](backend) connects the [crop and farm logic](src) to SQLite or a private PostgreSQL store. The Android app bundles the interface and still needs the service for analysis and saved records.

```sh
.venv/bin/python -m pytest -q -rs
npm --prefix frontend run lint
node --test frontend/tests/*.mjs
npm --prefix frontend run build
.venv/bin/python demo.py --check
```

- [Android test APK workflow](https://github.com/pratapzz/KrishiMitra/actions/workflows/android.yml) and [device checklist](mobile/README.md)
- [Architecture](docs/ARCHITECTURE.md), [hosting, sign-in, privacy and daily limits](docs/OPERATIONS.md), [database migrations](supabase/migrations)
- [Indian location data](frontend/public/india/SOURCES.txt), [Bengali voice credits](frontend/public/mitra/CREDITS.md), [leaf model sources](models/leaf/README.md)

**Storage and access.** Guest access is separate from verified accounts. Free hosting can lose temporary records on restart. Configure persistent storage before using real farm data. Keep keys and database credentials on the server.
