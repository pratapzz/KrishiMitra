"""Build state benchmarks from Kaggle akshatgupta7/crop-yield-in-indian-states-dataset."""
from pathlib import Path
import json
import sys
import pandas as pd

CROPS = {"Potato":"potato","Rice":"rice","Maize":"maize","Wheat":"wheat","Rapeseed &Mustard":"mustard",
         "Onion":"onion","Garlic":"garlic","Groundnut":"groundnut","Soyabean":"soyabean","Bajra":"bajra"}
if __name__ == "__main__":
    df = pd.read_csv(sys.argv[1])
    df["crop"] = df.Crop.str.strip().map(CROPS)
    df = df[(df.Area > 0) & (df.Production > 0)]
    annual = df.groupby(["State","crop","Crop_Year"])[["Production","Area"]].sum().reset_index()
    result = {}
    for (state, crop), group in annual.groupby(["State","crop"]):
        rows = group.sort_values("Crop_Year").tail(5)
        if len(rows) < 3:
            continue
        # Production in tonnes, area in hectares, 10 quintals per tonne.
        rate = round(10 * rows.Production.sum()/rows.Area.sum(), 2)
        if 0 < rate < (900 if crop in ("potato","onion") else 200):
            result.setdefault(state.strip(), {})[crop] = [rate, *map(int,rows.Crop_Year)]
    Path("data/raw/state_yields.json").write_text(json.dumps(result, indent=1)+"\n")
