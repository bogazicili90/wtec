# When Tokenization Effects Cancel: reproducibility materials

This repository contains **only the data and code needed to verify the numerical results and reproduce the controlled experiments reported in** *When Tokenization Effects Cancel: Factorizing Representation and Position in Long-Context Retrieval*. It does not contain the original development repository or its commit history.

## 1. Reproduce the manuscript's numerical findings (CPU only)

From the repository root, with Python 3.10+:

```bash
python -m pip install -r requirements-analysis.txt
python analysis/reproduce_margins.py --write
python analysis/reproduce_accuracy.py .
python analysis/reproduce_paper_tables.py --write
python -m unittest discover -s tests -v
```

The scripts read the six frozen JSONL datasets and reproduce the paper's factorial and localization logit-margin contrasts, 10,000-replicate semantic-trial cluster-bootstrap confidence intervals, accuracy analyses, token-inflation statistics, cellwise means and leave-one-trial-out ranges. Tables 2–7 are written as CSV files under `results/`. To plot the two localization panels used in Figure 1, install `matplotlib` and run:

```bash
python analysis/reproduce_paper_tables.py --write --plot
```

The included data are the **recorded outputs of the original model runs**. These CPU commands verify numerical claims without GPUs, downloaded models, or API credentials. See `docs/RESULT_MAP.md` for the source of each table and the figure, and `docs/DATA_DICTIONARY.md` for column descriptions.

## 2. Inputs and model reruns (GPU / Colab)

Six notebooks contain the code for the experiments used in the manuscript:

| Experiment | Notebook | Recorded rows |
| --- | --- | ---: |
| Qwen3-4B factorial | `notebooks/factorial/qwen.ipynb` | 256 |
| Gemma 3 4B IT factorial | `notebooks/factorial/gemma.ipynb` | 256 |
| Phi-4-mini-instruct factorial | `notebooks/factorial/phi.ipynb` | 512 |
| Mistral-7B-Instruct-v0.3 factorial | `notebooks/factorial/mistral.ipynb` | 512 |
| Qwen3-4B six-condition localization | `notebooks/localization/qwen.ipynb` | 768 |
| Gemma 3 4B six-condition localization | `notebooks/localization/gemma.ipynb` | 768 |

The exact recorded frozen configurations and engineering audit fingerprints are provided under `configs/` and `audits/`. The two versioned model harnesses are included under `code/`; the Phi and Mistral factorial notebooks use harness 0.4.5, while Qwen/Gemma factorial notebooks use 0.5.1. The localization notebooks use the included `fragburden` 0.3.0 library.

To run a factorial notebook in Colab:

1. Extract this repository ZIP at `/content/tokenization_position_reproduction` (the directory must contain `code/`, `configs/`, and `notebooks/`).
2. Mount Google Drive, enter `/content/tokenization_position_reproduction` and run `python scripts/stage_colab_assets.py` to stage the two model harnesses and the Phi/Mistral audit files. The staging script verifies the version and audit hashes.
3. Open one factorial notebook in a **fresh** GPU runtime. Provide access to the model weights and enable its guarded execution flag after checking the printed settings. The recorded runs used an NVIDIA A100 40GB and the model-specific frozen configurations; Gemma requires permission to download its weights and a private `HF_TOKEN` secret.

For localization notebooks, mount Drive and open the notebook; `code/fragburden0.3.0.zip` is found in the extracted repository. Use the notebook's stored fixed seeds and parameters. Some runtime setup is Colab-specific.

**Scope of verification:** The CPU reproduction and archived source-package installation have been checked locally. Fresh, complete GPU runs on all models have **not** been independently executed in this review package. Exact logit values may vary across GPU kernels and environment versions. We do not redistribute model weights.

## Directory structure

- `analysis/`: scripts for the published numerical analyses and figure panels
- `data/`: six raw experimental inventories used in the manuscript
- `configs/`, `audits/`, `summaries/`: immutable experimental settings and expected numeric summaries
- `code/`: versioned inference harnesses and retokenization dependency, stripped of unrelated material
- `notebooks/`: six experiment notebooks (four factorial, two localization)
- `scripts/`: prerequisite-staging utility for Colab
- `tests/`: automated reproduction checks
- `docs/`: result map and data dictionary
- `CHECKSUMS.sha256`: integrity hashes for included files

Research notes, submission materials, and version-control history are excluded.
