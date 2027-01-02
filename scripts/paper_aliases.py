"""Serve real PDFs at legacy addresses on GitHub Pages, which lacks HTTP redirects."""
from pathlib import Path
import shutil
import sys

ALIASES = {
    "s/ConductAndScaleEconomies_Manuscript-1.pdf": "ConductAndScale.pdf",
    "s/CompetitiveConductCoop_DuarteMagnolfiRoncoroni_Jan2020.pdf": "Cooperatives.pdf",
    "files/papers/ConductAndScaleEconomies.pdf": "ConductAndScale.pdf",
    "files/papers/ConductAndScale_DMQSS_Mar2026.pdf": "ConductAndScale.pdf",
    "files/papers/MktCounterfactuals_CollisonEtal_2_26.pdf": "MarketCounterfactuals.pdf",
    "files/papers/MarketCounterfactuals_CCMS_Dec2026.pdf": "MarketCounterfactuals.pdf",
}

if __name__ == "__main__":
    root = Path(sys.argv[1])
    for path, filename in ALIASES.items():
        current = root / "files/papers" / filename
        alias = root / path
        alias.parent.mkdir(exist_ok=True, parents=True)
        if alias.exists() and alias.read_bytes() != current.read_bytes():
            raise ValueError(f"Refusing to overwrite {alias}")
        shutil.copyfile(current, alias)
