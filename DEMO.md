# KrishiMitra AI competition demo

For the guest and Google sign-in preview run `python preview.py --setup` and open http://127.0.0.1:8775/. The steps below launch the separate seeded farm.

Use Python 3.11 and Node 24 or newer. Run these commands in the project directory on macOS or Linux before the event.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-ai.txt
.venv/bin/python setup_leaf.py
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python demo.py --check
.venv/bin/python demo.py
```

Run the check before presenting. It validates the built page and its linked assets, seeds a temporary farm, checks all three language summaries and verifies that rice ranks first among three suggestions. It exits without binding a port. It does not test live weather, microphone access or browser rendering. If the build check fails, rebuild the frontend and repeat the check.

Open http://127.0.0.1:8766 and leave the terminal running. Ctrl+C stops it. Each launch creates a temporary SQLite database with fictional records. Restart to reset. Use the regular backend for persistent records. Keep this demo on the presenter’s machine because all visitors would share the same editable farm.

## Two-minute walkthrough

1. Introduce Asha’s three-bigha farm near Barasat. Switch between English, Bengali and Hindi. Live weather needs internet. If the network is down, continue with the sample below.
2. Open **Crop Advisor**, select **Try an example**, then **Check Crop Suggestion**. The first example ranks rice first. Explain that the score measures model confidence. Farm context is evaluated separately. Show the other candidates and export the report.
3. Open **My Crops → Crop Journey** and show the wheat timeline. Open **Settings → Farming Budget** and show ₹6,800 spent from ₹24,000.
4. In **Mitra Help**, type “Show my farm and budget” to demonstrate local answers. Voice input depends on browser support and microphone permissions. For Leaf Check, choose a clear photo of one leaf and leave both text fields blank. Change information brings the original photo back.
5. Return Home. Avoid entering private information during the presentation.

To rerun tests, use `.venv/bin/python -m pytest -q`.

## Local AI setup for a new checkout

For optional local language search, run these commands from the project root after installing the main requirements and before starting the demo.

```sh
.venv/bin/python -m pip install -r requirements-ai.txt
.venv/bin/python setup_ai.py
```

The installer downloads approximately 130 MB of model files for [multilingual E5 small](https://huggingface.co/Xenova/multilingual-e5-small) and checks their hashes. On compatible Macs it also compiles the Swift helper using the Command Line Tools. English questions outside the local guide can use Apple Intelligence when available. Try “Why should I mulch garden beds?” The Bengali and Hindi experience uses local multilingual search, farm records and the farming guide. Low-confidence queries can return a fallback. The optional Google review can send questions, audio or photos to Google. Turn it off for local-only testing.

The home page arrow expands the weather panel. Use Location to search, or Settings → Weather to enter observations manually. Use in Crop Advisor transfers the values. The crop classifier uses a public dataset and its results do not establish crop suitability or profitability for a particular farm.

## Presentation checklist

- Run the build and preflight while online. Start the local demo and confirm Asha, the wheat journey and ₹17,200 remaining.
- Rehearse with external internet disconnected while keeping the local server running. After 12 seconds a stalled weather request falls back to manual entry. Use Settings → Weather or the dataset example. Never present those values as live readings.
- If the browser denies microphone access, type the question or symptoms. Verify the PDF and CSV downloads before presenting.
- Check the three language buttons and the bottom navigation at the presentation screen size. Use fictional data only.
- To recover, stop the demo with Ctrl+C, restart it and reload the page. The temporary farm resets. The browser may remember your language.

For account setup, data persistence and provider limits see [Operations](docs/OPERATIONS.md).
