import json
import shutil
from pathlib import Path

import pandas as pd

from medregeval.reporting.research_report import (
    generate_research_report,
)

report = Path("outputs/phase5_synthetic_report")

source = Path("outputs/phase5_montages")

destination = report / "figures" / "montages"

destination.mkdir(
    parents=True,
    exist_ok=True,
)

for image in source.glob("*.png"):
    shutil.copy2(
        image,
        destination / image.name,
    )

metadata = json.loads((report / "run_metadata.json").read_text(encoding="utf-8"))

tables = {
    path.stem.replace("_", " ").title(): pd.read_csv(path)
    for path in sorted((report / "tables").glob("*.csv"))
    if path.stem != "matched_case_ids"
}

figures = sorted((report / "figures").rglob("*.png"))

generate_research_report(
    output_directory=report,
    title=metadata["configuration"]["title"],
    metadata=metadata,
    tables=tables,
    figures=figures,
)
