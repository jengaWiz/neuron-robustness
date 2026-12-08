# CSS 486 presentation guide

## Which deck to use

For the confirmed **three-minute limit**, use the [six-slide deck](CSS486_Final_Presentation_3min.pptx). Its speaking notes target about two minutes and forty seconds, leaving about twenty seconds for a question or transitions. The [nine-slide deck](CSS486_Final_Presentation_Short.pptx) is for a roughly five-minute slot; the [full deck](CSS486_Final_Presentation.pptx) has twelve slides for a longer slot or backup examples.

## Three-minute talk

| Slide | Target | Main point |
| --- | ---: | --- |
| 1. Title | 10 s | Three neuron detectors are tested as image quality falls. |
| 2. Research idea | 20 s | A calcium movie becomes a summary image; methods predict neuron outlines; controlled degradation tests whether they still match labels. State why missed cells matter. |
| 3. Method | 35 s | Explain the 12/3/4 recording split, 128-frame mean, three detectors, fixed settings, and one-to-one IoU matching. |
| 4. Clean example | 30 s | Show real annotations and predictions; report threshold F1 0.162 and 107/1,296 matched ROIs. |
| 5. Robustness | 35 s | Point to Dice falling with noise and forest/U-Net F1 falling with contrast. Qualify the flat threshold line. |
| 6. Measured outcomes | 30 s | Give clean F1 and matched-ROI counts, then the severe noise and contrast outcomes. Name the four-recording limit. |

Total: **2:40**. Practice the notes aloud once with a timer. If they run longer than 2:40, shorten the related-work sentence before speaking faster. On the last slide, speak the main outcomes and let the audience read the exact Dice values. Do not attempt a live code demo in this three-minute slot; the real predictions and charts already demonstrate the result.

## Four-minute core talk (short deck)

| Slide | Target | Main point to say |
| --- | ---: | --- |
| 1. Title | 10 s | “I tested how three neuron detectors behave when calcium images become noisier or lower contrast.” |
| 2. Goal and related work | 25 s | “Suite2p and CaImAn analyze calcium movies; CNN work includes U-Net. My contribution is a controlled comparison on the same held-out images, not a new architecture.” |
| 3. Data flow | 30 s | “Nineteen labeled recordings were split 12/3/4 by recording. I averaged 128 frames, normalized the image, then scored one-to-one ROI matches above IoU 0.5.” |
| 4. Three methods | 30 s | “The baseline uses local brightness; the forest uses seven image features; U-Net learns from image patches. Validation chose settings before test.” |
| 5. Real clean crop | 20 s | “These are real predictions on the same test crop. Many annotated cells are missed.” |
| 6. Clean scores | 30 s | “The threshold method had the highest mean neuron F1, 0.162, but matched only 107 of 1,296 test ROIs.” |
| 7. Noise | 35 s | “At the strongest tested Gaussian noise, all three lost pixel Dice on every test recording. A small forest F1 rise did not mean its masks improved.” |
| 8. Contrast | 35 s | “Severe isolated contrast reduction lowered F1 on all four recordings for forest and U-Net. The percentile baseline was mathematically invariant to this particular transform.” |
| 9. Conclusion | 25 s | “The simple method led here, yet every method had low recall. More recordings and combined noise with contrast are the next tests.” |

Total: about **4 minutes**, leaving about **1 minute** in a five-minute slot for a question and slide transitions. In a shorter assigned slot, use the instructor's limit and trim the clean-image crop and individual chart explanations first. In a longer slot, use the full deck and spend extra time on the degradation and failure-case images.

## Delivery cues

- Rehearse aloud with a timer. The table is a route, not text to read word for word.
- Speak toward the back of the room at a steady volume. Pause after the research question and after each chart's headline finding.
- Point to the axes and one key line before giving a number. Explain “F1” as matched neurons and “Dice” as mask overlap once, on slide 3 or 4.
- Let the audience inspect the clean crop for a few seconds. Identify magenta outlines as labels in the ground-truth panel and predictions in the method panels.
- End on the conclusion slide. Open the full deck's failure examples or source slide only if a question calls for them.

## Likely questions and concise answers

**Why did the simple method beat U-Net?** The held-out mean F1 was higher for the threshold method under this fixed, small-recording summary-image setup. The test does not identify a single cause; limited training recordings, faint labels, and the 128-frame mean are plausible contributors.

**Why is the baseline unchanged under contrast reduction?** The isolated transform scales its Gaussian-difference signal and its 95th-percentile cutoff by the same positive factor. It is a mathematical property of this test, not a guarantee for real dim recordings with independent noise.

**How were predictions counted as neurons?** Connected predicted regions were assigned one-to-one to annotated ROIs. A match counted only when pixel IoU was strictly greater than 0.5. The same rule was used for all methods and severities.

**Why are the F1 scores low?** All three methods missed many annotated ROIs under strict matching. Some annotations are faint in a sampled mean, but the failure gallery does not establish a single cause. Temporal data and a broader error audit are sensible next steps.

**How do these results compare with Suite2p or CaImAn?** Their published results use different movies, inputs, and evaluation protocols. A numeric comparison would be misleading; this project compares three methods under one shared split and metric.

**Were methods retrained after degradation?** No. The learned models, probability cutoffs, and area rules were selected using training and validation recordings and kept fixed for all held-out conditions.

**Can people reproduce it?** The public repository has the source, split/configuration files, summary metrics, and instructions. Raw Neurofinder data and model checkpoints are not bundled. A clean-checkout full rerun has not yet been verified end-to-end.
