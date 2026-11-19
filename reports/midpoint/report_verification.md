# CSS 486 midpoint report verification

## Source and experiment audit

- Repository: `/Users/ayaanali/neuron-robustness`, branch `docs/css486-midpoint-report`.
- Data and split: `README.md`, `data/splits/neurofinder_v1.json`, `src/data/{preprocessing,roi_masks,splits}.py`, 19 processed recording directories and their saved metadata/masks/ROI JSON.
- Methods: `src/models/{threshold_baseline,random_forest,unet,postprocessing}.py`, `configs/{threshold_baseline_selected,random_forest,random_forest_selected,unet,unet_selected}.yaml`, `scripts/{train_random_forest,train_unet,tune_baseline,tune_probability_maps,evaluate_clean,evaluate_learned}.py`.
- Evaluation: `src/evaluation/{matching,metrics}.py`; `results/{baseline,random_forest,unet}/clean_test/{summary.json,per_recording.csv}`; saved prediction labels, checkpoints, and U-Net training history.
- No Stage 5 noise or contrast results were present at the time of writing. The report labels these as planned experiments.

## Confirmed clean-test results

All means average the four held-out recordings equally. Matching uses one-to-one assignment and ROI IoU **strictly greater than 0.5**. The common ground truth contains 1,296 ROIs.

| Method | Mean neuron F1 | Mean pixel Dice | Matched ROIs | Pooled recall |
| --- | ---: | ---: | ---: | ---: |
| Threshold baseline | 0.1619310186 | 0.2051567181 | 107 | 0.0825617284 |
| Random forest | 0.0882409677 | 0.1770551721 | 61 | 0.0470679012 |
| U-Net | 0.1306994327 | 0.1718487721 | 86 | 0.0663580247 |

Figure 1 uses the same 192×192 crop (rows and columns 112–303) from held-out `neurofinder.02.01` for all five panels. `figures/make_comparison.py` reads the saved normalized image, annotation mask, and model label arrays; it does not fabricate an example or rerun training. Magenta contours are drawn as vector lines over the real image crop. Figure 2 is a five-box TikZ workflow; its final robustness stage is explicitly marked as planned.

The matching and component path was checked separately: `instance_scores` uses a Hungarian one-to-one assignment over pairs with IoU **> 0.5**, never `>= 0.5`. The new boundary test confirms that exact 0.5 is rejected and 0.5 with a lower cutoff is accepted. The baseline converts its residual image to a binary mask, while the forest and U-Net threshold probability maps; all three then call `components_from_binary`, which applies the same four-connected opening, closing, and component labeling. Validation-selected cutoffs and area bounds differ. All 12 saved test label arrays have contiguous nonzero IDs and four-connected components; recomputing matches reproduced the saved TP/FP/FN totals (baseline 107/125/1189, forest 61/192/1235, U-Net 86/91/1210).

## Commands executed

From the repository root:

```sh
.venv/bin/python -m unittest discover -s tests -q
.venv/bin/python -m scripts.validate_data
OMP_NUM_THREADS=2 MPLBACKEND=Agg .venv/bin/python -m scripts.evaluate_clean --results-root /private/tmp/css486-verification/baseline
OMP_NUM_THREADS=2 MPLBACKEND=Agg .venv/bin/python -m scripts.evaluate_learned random_forest --results-root /private/tmp/css486-verification
OMP_NUM_THREADS=2 MPLBACKEND=Agg .venv/bin/python -m scripts.evaluate_learned unet --results-root /private/tmp/css486-verification
.venv/bin/python reports/midpoint/figures/make_comparison.py
```

All 18 tests passed, including the strict-IoU boundary test; the validator confirmed all 12 train, 3 validation, and 4 test masks against ROI coordinates and split metadata. Fresh evaluation summaries exactly matched the saved mean F1, mean Dice, true-positive, false-positive, and false-negative fields for every method.

From `reports/midpoint/`:

```sh
tectonic CSS486_Midpoint_Report.tex --keep-intermediates --keep-logs
pdfinfo CSS486_Midpoint_Report.pdf
pdftoppm -png -r 135 CSS486_Midpoint_Report.pdf /private/tmp/css486-final-revision-page
```

The final PDF was rendered and each page visually inspected for readable labels, clipping, and overlap. All six in-text citations resolved in the ACM numeric bibliography.

## Template and references

The report uses the **official `acmart` conference class** (`sigconf`, `nonacm`), version 2.21 dated 2026-11-01. `acmart.dtx`, `acmart.ins`, the generated `acmart.cls`, and `ACM-Reference-Format.bst` were obtained from the [CTAN acmart package](https://ctan.org/pkg/acmart), which identifies itself as the ACM publication class. The project report is not presented as an ACM-published paper.

Bibliographic details in `references.bib` were checked against the [U-Net publisher page](https://link.springer.com/chapter/10.1007/978-3-319-24574-4_28), [Suite2p bioRxiv record](https://www.biorxiv.org/content/10.1101/061507v2), [CaImAn journal page](https://elifesciences.org/articles/38173), [Klibisz arXiv record](https://arxiv.org/abs/1707.06314), [PNAS article DOI](https://doi.org/10.1073/pnas.1812995116), and [ICLR 2019 paper](https://web.engr.oregonstate.edu/~tgd/publications/hendrycks-dietterich-benchmarking-neural-network-robustness-to-common-corruptions-and-perturbations-iclr2019.pdf).

## Limits and final checks

- **Final PDF page count: 2**, including references; US Letter, two-column ACM conference format.
- No unresolved numerical discrepancy was found. Validation-selected postprocessing differs among methods and was retained as implemented.
- The 128-frame mean loses temporal activity information; labeled training data comprise only 12 recordings. Four held-out recordings support a preliminary comparison, not a broad statistical conclusion.
- No relative robustness finding can be claimed until fixed-model Gaussian-noise and contrast experiments are run. Synthetic degradation will not fully reproduce real microscope noise.
