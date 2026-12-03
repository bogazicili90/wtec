# Manuscript result-to-file map

| Reported result | Source/data and command |
| --- | --- |
| Table 2: four-model factorial accuracy | Four files under `data/{qwen,gemma,phi,mistral}/`, `analysis/reproduce_accuracy.py` and `analysis/reproduce_paper_tables.py` |
| Table 3: logit-margin contrasts and bootstrap intervals | Four factorial files, `analysis/reproduce_margins.py` |
| Table 4: FE/CC realized token-count inflation | Four factorial files, `analysis/reproduce_paper_tables.py` |
| Figure 1: query/readout and filler-spreading localization | `data/qwen/v062_geometry_localization_4k8k.jsonl`, `data/gemma/v072_gemma_geometry_localization_4k8k.jsonl`, `analysis/reproduce_paper_tables.py --write --plot` |
| Table 5: localization contrasts and intervals | Two localization files, `analysis/reproduce_margins.py` |
| Table 6: language-by-length factorial effects | Four factorial files, `analysis/reproduce_paper_tables.py` |
| Table 7: leave-one-semantic-trial-out ranges | Four factorial files, `analysis/reproduce_paper_tables.py` |
| Gemma CE response concentration and accuracy contrasts | Gemma factorial file, `analysis/reproduce_accuracy.py` |

Each analysis reads the recorded observations, without creating new model outputs.
