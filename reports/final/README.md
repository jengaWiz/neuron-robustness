# Final paper and presentation

`CSS486_Final_Report.pdf` is the final ACM-format paper; `CSS486_Final_Report.tex` is its editable source. The ACM class, bibliography style, references, and print figures are included so the PDF can be rebuilt from this directory:

```bash
tectonic -X compile CSS486_Final_Report.tex
```

Figures and values come from the saved clean predictions, Stage 5 robustness evaluation, and Stage 6 paired/failure analysis. Raw recordings and model checkpoints are excluded from the public repository.

`CSS486_Final_Presentation.pptx` is the full editable class presentation, with a PDF viewing copy beside it. It has 12 slides and presenter notes. `CSS486_Final_Presentation_Short.pptx` is a nine-slide version for a roughly five-minute slot. The [presentation guide](PRESENTATION_GUIDE.md) gives a timed talk route and likely question responses. Rebuild both decks from the committed metric CSV and figure images with Node.js:

```bash
cd reports/final
npm install
npm run build
npm run build:short
```

The native line and bar charts are generated from `../stage5_robustness_summary.csv`; the slide images are derived from real saved held-out predictions. The PowerPoint file was validated and every slide was visually inspected after PDF rendering.
