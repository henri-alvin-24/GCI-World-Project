"""Append executed Phase 2 modeling outputs and figures to the project notebook."""
from __future__ import annotations

import base64
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "GCI_World_Final_Assignment.ipynb"
MODELING_SCRIPT = ROOT / "scripts" / "phase2_modeling.py"
FIGURE_NAMES = [
    "fig5_model_comparison.png",
    "fig6_decile_lift_chart.png",
    "fig7_feature_importance_shap.png",
    "fig8_confusion_matrix_champion.png",
]


class Tee:
    """Write analysis progress both to the terminal and the notebook buffer."""

    def __init__(self, *streams) -> None:
        self.streams = streams

    def write(self, value: str) -> int:
        for stream in self.streams:
            stream.write(value)
        return len(value)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


def main() -> None:
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    notebook["cells"] = [
        cell for cell in notebook["cells"]
        if "phase2-generated" not in cell.get("metadata", {}).get("tags", [])
    ]

    markdown = {
        "cell_type": "markdown",
        "metadata": {"tags": ["phase2-generated"]},
        "source": [
            "## 3. Phase 2 — Leakage-Free Feature Engineering & Model Benchmark\n",
            "\n",
            "The reproducible script `scripts/phase2_modeling.py` engineers observation-period features, "
            "excludes `Customer_ID` and `churn` from predictors, and uses a stratified 70/30 split "
            "(`random_state=42`). Imputers, missingness indicators, scaling, and one-hot encoding are "
            "inside train-fitted pipelines. Hyperparameter searches use training folds only; the held-out "
            "test set is reserved for final evaluation.\n",
            "\n",
            "The comparison includes a most-frequent dummy baseline, L2 logistic regression, random forest, "
            "tuned XGBoost, and tuned LightGBM. The champion is selected using mean 5-fold stratified "
            "training CV ROC-AUC. Risk-decile capture is descriptive of the supplied near-50/50 sample; "
            "it is not a real-world churn prior or calibrated campaign probability. Feature gain and "
            "permutation AUC-drop are model diagnostics, not causal effects. Because the dummy baseline "
            "assigns tied scores, its Top-k precision and capture are reported as the expected random-"
            "targeting benchmark rather than as an arbitrary row-order ranking.\n",
            "\n",
            "The following cell executes the version-controlled analysis and embeds the verified tables/log "
            "and four 300-DPI figures."
        ],
    }
    source = [
        "from pathlib import Path\n",
        "from runpy import run_path\n",
        "from IPython.display import Image, display\n",
        "\n",
        "project_root = Path.cwd()\n",
        "while not (project_root / 'scripts' / 'phase2_modeling.py').exists() and project_root != project_root.parent:\n",
        "    project_root = project_root.parent\n",
        "if not (project_root / 'scripts' / 'phase2_modeling.py').exists():\n",
        "    raise FileNotFoundError('Could not locate scripts/phase2_modeling.py from the notebook working directory.')\n",
        "\n",
        "run_path(str(project_root / 'scripts' / 'phase2_modeling.py'), run_name='__main__')\n",
        "for figure_name in [\n",
        "    'fig5_model_comparison.png',\n",
        "    'fig6_decile_lift_chart.png',\n",
        "    'fig7_feature_importance_shap.png',\n",
        "    'fig8_confusion_matrix_champion.png',\n",
        "]: \n",
        "    display(Image(filename=str(project_root / 'outputs' / 'figures' / figure_name)))",
    ]

    # Execute the exact version-controlled analysis once and preserve its full stdout.
    stdout = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.stdout, stdout)):
        runpy.run_path(str(MODELING_SCRIPT), run_name="__main__")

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

    next_execution = max(
        (cell.get("execution_count") or 0 for cell in notebook["cells"]
         if cell.get("cell_type") == "code"),
        default=0,
    ) + 1
    code = {
        "cell_type": "code",
        "execution_count": next_execution,
        "metadata": {"tags": ["phase2-generated"]},
        "outputs": outputs,
        "source": source,
    }
    notebook["cells"].extend([markdown, code])
    NOTEBOOK_PATH.write_text(
        json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(
        f"Updated {NOTEBOOK_PATH.name}: embedded Phase 2 stdout and "
        f"{len(FIGURE_NAMES)} figures; execution_count={next_execution}."
    )


if __name__ == "__main__":
    main()
