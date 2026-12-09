# Three-minute presentation script

Read only the quoted paragraphs aloud. The explanations are for practice. Aim to finish by about 2:40 and leave a brief pause for a question.

## Slide 1 — Question (10 seconds)

> This project asks whether a computer can still identify neurons when microscope images are hard to see.

**Understand it:** The image at right is from a real test recording. The pink lines are annotated neuron boundaries.

## Slide 2 — What the task is (25 seconds)

> This is a calcium image. The pink lines are neurons marked by researchers. We want a computer to draw those lines so we can study each cell separately. Some cells are faint or touch. Existing tools include Suite2p, CaImAn, and U-Net.

**Understand it:** Calcium imaging records fluorescence that changes as cells become active. Finding each cell's region is a step toward measuring its activity over time. The pink outlines are annotations, not predictions.

## Slide 3 — What you did (30 seconds)

> I used 19 recordings: twelve to train, three to choose settings, and four to test. I compared a brightness rule, a random forest that combines pixel clues, and U-Net, a neural network. All were tested on the same images after I added noise or lowered contrast.

**Understand it:** The 19 units are movies/recordings, not 19 neurons. A random forest combines decisions from many trees; U-Net learns patterns from examples. Settings were chosen before the four test recordings were scored.

## Slide 4 — First result (30 seconds)

> These are predictions on one real test image. The second panel shows researcher annotations; the last three show the methods' outlines. The simple rule matched 107 cells, U-Net 86, and forest 61, out of 1,296 annotated cells. Even without added damage, the best found only eight percent.

**Understand it:** “Clean” means no extra synthetic noise or contrast change. It does not mean that every annotated cell is bright or obvious. The counts are across all four test recordings, while the image is one illustrative crop.

## Slide 5 — Second result (40 seconds)

> Here is the same image with added noise and reduced contrast. Under noise, the forest's cell-detection score rose slightly, but the accuracy of its outlines fell. So one score hid a real problem. Low contrast hurt the trained models; the simple rule stayed flat only under this artificial change.

**Understand it:** The cell-detection score is neuron F1: it asks whether a whole region counted as found. Outline overlap is pixel Dice: it asks how closely the predicted pixels matched. Forest F1 changed from 0.088 to 0.093 under strongest noise, while Dice fell from 0.177 to 0.150. The threshold rule's contrast invariance is specific to the isolated synthetic transform.

## Slide 6 — Takeaway (25 seconds)

> None of the methods found most neurons, and the simplest did best in this setup. Also, one detection score missed worsening outlines under noise. This is based on four test recordings, so I would next inspect missed cells and use more of the movie instead of just a sampled average.

**Understand it:** The result is a limitation of these three implementations and this evaluation setup. It does not prove that simple methods always beat neural networks. The test set is small, and the image changes were synthetic.

## Delivery

- Point to the pink boundaries on slide 2, then to the annotation and prediction panels on slide 4.
- On slide 5, pause after “one score hid a real problem.” That is the non-obvious research finding.
- Speak toward the back of the room. Do not speed up to fit the time; shorten a sentence if a timed rehearsal runs long.
