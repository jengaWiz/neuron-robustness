# CSS 486 presentation guide

## Which deck to use

For the confirmed **three-minute limit**, use the [six-slide deck](CSS486_Final_Presentation_3min.pptx). Its speaking notes target about two minutes and forty seconds, leaving about twenty seconds for a question or transitions. The [nine-slide deck](CSS486_Final_Presentation_Short.pptx) is for a roughly five-minute slot; the [full deck](CSS486_Final_Presentation.pptx) has twelve slides for a longer slot or backup examples.

## Three-minute talk

| Slide | Target | Main point |
| --- | ---: | --- |
| 1. Question | 10 s | Ask whether computers can find neurons in difficult calcium images. |
| 2. Task | 25 s | Show a real image and the annotated neuron outlines; explain why one outline per cell matters. |
| 3. Methods | 30 s | Give the 12/3/4 recording split and explain the brightness rule, decision trees, and neural network in one sentence each. |
| 4. First result | 30 s | Show real predictions. The best method matched only 107 of 1,296 annotated neurons, about 8%. |
| 5. Stress tests | 40 s | Show original, noisy, and low-contrast images. Explain that forest cell detection looked stable under noise while outline overlap worsened. |
| 6. Takeaway | 25 s | The simple method led, all methods missed most cells, and one score hid worse outlines. Note the four-recording limit. |

Total: **2:40**. Practice the notes aloud once with a timer. Explain “brightness rule” as looking for pixels brighter than nearby background and “outline overlap” as how closely a predicted boundary matches an annotated one. Do not read the numeric values on slide 5 word for word. If the talk runs long, shorten the related-work names before speaking faster.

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
- In the three-minute deck, explain the two slide-5 scores as “how many whole cells counted as found” and “how closely the drawn outlines overlap.” Give their formal F1 and Dice names only if asked.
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
