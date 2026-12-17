"""Refresh the executed Phase 1 notebook section from its reproducible EDA script."""
from __future__ import annotations

import base64
import contextlib
import io
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "GCI_World_Final_Assignment.ipynb"
EDA_SCRIPT = ROOT / "scripts" / "phase1_eda.py"
FIGURE_NAMES = [
    "fig1_data_audit_missingness.png",
    "fig2_churn_by_equipment_age.png",
    "fig3_churn_by_usage_and_care.png",
    "fig4_churn_by_overage_and_value.png",
]


def main() -> None:
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    notebook["cells"] = [
        cell for cell in notebook["cells"]
        if "phase1-generated" not in cell.get("metadata", {}).get("tags", [])
    ]

    markdown = {
        "cell_type": "markdown",
        "metadata": {"tags": ["phase1-generated"]},
        "source": [
            "## 2. Phase 1 — Data Integrity Audit & Business-Driven EDA\n",
            "\n",
            "The next cell runs the version-controlled analysis in `scripts/phase1_eda.py`. "
            "It verifies missingness and anomalies, quantifies the supplied sample's near-50/50 churn balance, "
            "reports group statistics and non-parametric/contingency tests, and saves the audit tables and four 300-DPI figures.\n",
            "\n",
            "Important: the observed churn share is a property of this supplied sample, not an estimate of real-world churn. "
            "Negative equipment-age values are isolated. Equipment-age quintile churn is non-monotonic in this sample; "
            "no monotonic trend is claimed. Overage values are zero-heavy, so the chart separates the zero group "
            "from quartiles of positive values."
        ],
    }
    source = [
        "from pathlib import Path\n",
        "from runpy import run_path\n",
        "from IPython.display import Image, display\n",
        "\n",
        "project_root = Path.cwd()\n",
        "while not (project_root / \"scripts\" / \"phase1_eda.py\").exists() and project_root != project_root.parent:\n",
        "    project_root = project_root.parent\n",
        "if not (project_root / \"scripts\" / \"phase1_eda.py\").exists():\n",
        "    raise FileNotFoundError(\"Could not locate scripts/phase1_eda.py from the notebook working directory.\")\n",
        "\n",
        "run_path(str(project_root / \"scripts\" / \"phase1_eda.py\"), run_name=\"__main__\")\n",
        "for figure_name in [\n",
        "    \"fig1_data_audit_missingness.png\",\n",
        "    \"fig2_churn_by_equipment_age.png\",\n",
        "    \"fig3_churn_by_usage_and_care.png\",\n",
        "    \"fig4_churn_by_overage_and_value.png\",\n",
        "]:\n",
        "    display(Image(filename=str(project_root / \"outputs\" / \"figures\" / figure_name)))"
    ]

    # Execute the analysis exactly once to capture reproducible textual output.
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        runpy.run_path(str(EDA_SCRIPT), run_name="__main__")

    outputs: list[dict] = [
        {
            "output_type": "stream",
            "name": "stdout",
            "text": stdout.getvalue().splitlines(keepends=True),
        }
    ]
    for name in FIGURE_NAMES:
        image_path = ROOT / "outputs" / "figures" / name
        if not image_path.exists():
            raise FileNotFoundError(image_path)
        outputs.append(
            {
                "output_type": "display_data",
                "data": {
                    "image/png": base64.b64encode(image_path.read_bytes()).decode("ascii"),
                    "text/plain": [f"<Figure: {name}>"],
                },
                "metadata": {},
            }
        )

    code = {
        "cell_type": "code",
        "execution_count": 2,
        "metadata": {"tags": ["phase1-generated"]},
        "outputs": outputs,
        "source": source,
    }
    notebook["cells"].extend([markdown, code])
    NOTEBOOK_PATH.write_text(
        json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"Updated {NOTEBOOK_PATH.name}: embedded executed EDA text and {len(FIGURE_NAMES)} figures.")


if __name__ == "__main__":
    main()
