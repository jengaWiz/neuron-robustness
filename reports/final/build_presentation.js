/** Build the CSS 486 final research presentation from committed metrics and figures. */
const fs = require('fs');
const path = require('path');
const pptxgen = require('pptxgenjs');
const pptx = new pptxgen();
const shortMode = process.argv.includes('--short');
const threeMinuteMode = process.argv.includes('--three-minute');
if (shortMode && threeMinuteMode) throw new Error('Choose one presentation length');
let slideNumber = 0;
pptx.layout = 'LAYOUT_WIDE';
pptx.author = 'Ayaan Ali';
pptx.subject = 'CSS 486 final research presentation';
pptx.title = 'Robustness of neuron segmentation methods';
pptx.lang = 'en-US';
const S = pptx.ShapeType;
const C = { ink:'14262D', muted:'4B6269', cyan:'00B7D5', magenta:'C90069', gold:'D39B00', white:'FFFFFF', pale:'EFF6F7', grid:'DDE7E9', forest:'E16B45', unet:'18959B', base:'374B83' };
const W=13.333, H=7.5;
const root=__dirname;
const fig=n=>path.join(root,'figures',n);
function text(slide,t,x,y,w,h,size=18,color=C.ink,bold=false,extra={}) {
  slide.addText(t,{x,y,w,h,fontFace:'Arial',fontSize:size,color,bold,margin:0,breakLine:false,isTextBox:true,fit:'shrink',...extra});
}
function rect(slide,x,y,w,h,fill,line=fill,radius=0) {
  slide.addShape(radius?S.roundRect:S.rect,{x,y,w,h,rectRadius:radius,fill:{color:fill},line:{color:line,width:0.5}});
}
function base(title,number,dark=false) {
  slideNumber += 1;
  const s=pptx.addSlide(); s.background={color:dark?C.ink:C.white};
  if(title) text(s,title,.62,.42,12.05,.64,32,dark?C.white:C.ink,true);
  text(s,String(slideNumber).padStart(2,'0'),12.18,7.05,.48,.23,10,dark?'B9CDD1':C.muted,false,{align:'right'});
  return s;
}
function image(slide,file,x,y,w,h,alt) { slide.addImage({path:file,x,y,w,h,altText:alt}); }
function note(slide,t) { slide.addNotes(t); }
function chart(slide,series,x,y,w,h,max=0.23) {
  slide.addChart(pptx.ChartType.line,series,{x,y,w,h,showTitle:false,showLegend:true,legendPos:'b',legendFontFace:'Arial',legendFontSize:12,
    showMarker:true,markerSize:6,lineSize:2.5,chartColors:[C.base,C.forest,C.unet],showValue:false,
    showCatName:false,showValAxisTitle:false,showCatAxisTitle:false,
    catAxisLabelFontFace:'Arial',catAxisLabelFontSize:11,catAxisLabelColor:C.muted,
    valAxisLabelFontFace:'Arial',valAxisLabelFontSize:11,valAxisLabelColor:C.muted,
    valAxisMinVal:0,valAxisMaxVal:max,valGridLine:{color:C.grid,size:0.5},
    showBorder:false,showShadow:false,showLine:true,showMarker:true,showBlankAs:'gap'});
}
const csv=fs.readFileSync(path.join(root,'..','stage5_robustness_summary.csv'),'utf8').trim().split(/\r?\n/);
const head=csv.shift().split(',');
const rows=csv.map(line=>Object.fromEntries(line.split(',').map((v,i)=>[head[i],v])));
function data(mode,metric,levels) {return ['baseline','random_forest','unet'].map((model,i)=>({name:['Threshold','Random forest','U-Net'][i],labels:levels.map(String),values:levels.map(level=>Number(rows.find(r=>r.model===model&&r.mode===mode&&Number(r.level)===level)[metric]))}));}
// 1 Cover.
{
 const s=base('',1,true); text(s,'Robustness of neuron\nsegmentation methods',.68,1.00,6.25,1.55,42,C.white,true);
 text(s,'Noise and reduced contrast in calcium imaging',.72,3.08,5.72,.78,22,'B9D5DA');
 text(s,'Ayaan Ali  |  CSS 486 Machine Intelligence',.72,6.48,6.4,.4,15,C.white);
 image(s,fig('degradation_examples.png'),7.1,1.4,5.55,4.4,'Real test image with clean, noisy, and reduced-contrast predictions');
 note(s,threeMinuteMode ? 'About 10 seconds. “I compared three ways to find neurons when calcium images get noisy or lose contrast.” Start at a calm pace and speak toward the back of the room.' : 'This project compares three segmentation methods on labeled Neurofinder recordings. The cover visual uses actual held-out predictions and controlled synthetic degradation.');
}
// 2 Brief goal and prior work.
{
 if (threeMinuteMode) {
  const s=base('Research idea at a glance',2);
  text(s,'Can we still outline the same neurons when an image gets noisy or dim?',.70,1.39,11.91,.70,27,C.ink,true);
  const stages=[
   ['Input','Calcium movie → 128-frame mean image'],
   ['Output','Predicted outlines of individual neurons'],
   ['Test','Add noise or lower contrast; compare 3 detectors to labels']
  ];
  stages.forEach((a,i)=>{const x=.72+i*4.20;rect(s,x,2.52,3.84,1.84,C.pale,C.grid,.08);text(s,a[0],x+.18,2.76,3.45,.39,22,C.magenta,true);text(s,a[1],x+.18,3.30,3.45,.72,19,C.ink);if(i<2)text(s,'→',x+3.90,3.18,.24,.39,21,C.magenta,true);});
  text(s,'Why it matters: missed or merged cells can distort later per-neuron activity analysis.',.77,4.89,11.76,.59,20,C.ink,true);
  text(s,'Existing work: Suite2p and CaImAn analyze movies; U-Net-inspired models learn segmentation.',.77,5.75,11.76,.56,18,C.muted);
  text(s,'Our contribution: one fixed split and scoring rule for a controlled robustness comparison.',.77,6.40,11.75,.39,17,C.muted);
  text(s,'Pachitariu et al. (2017) · Giovannucci et al. (2019) · Ronneberger et al. (2015)',.78,6.93,11.72,.20,10,C.muted);
  note(s,'About 20 seconds. “Calcium movies contain faint neurons. We average frames and ask three methods to outline each cell. Then we add noise or reduce contrast and compare predictions with labeled regions. Suite2p, CaImAn, and U-Net are related approaches.” Pause briefly after the question.');
 } else {
  const s=base('Goal and related work',2);
  text(s,'When image quality falls, which method still finds individual neurons?',.71,1.44,11.83,.72,27,C.ink,true);
  rect(s,.73,2.60,5.75,2.42,C.pale,C.grid,.08);
  text(s,'Existing work',.96,2.84,5.23,.38,20,C.magenta,true);
  text(s,'Suite2p and CaImAn analyze calcium movies. U-Net and later CNNs segment biomedical and calcium images.',.96,3.40,5.19,1.27,19,C.ink);
  rect(s,6.78,2.60,5.75,2.42,C.pale,C.grid,.08);
  text(s,'Our objective',7.01,2.84,5.22,.38,20,C.magenta,true);
  text(s,'Compare a threshold baseline, a random forest, and a U-Net on the same held-out recordings under fixed noise and contrast tests.',7.01,3.40,5.16,1.30,19,C.ink);
  text(s,'Published scores use different movies, inputs, and splits, so we compare methods within one shared protocol.',.77,5.67,11.75,.71,18,C.muted);
  text(s,'Pachitariu et al. (2017) · Giovannucci et al. (2019) · Ronneberger et al. (2015) · Soltanian-Zadeh et al. (2019)',.78,6.77,11.73,.25,11,C.muted);
  note(s,'Open with the problem: a neuron may be hard to see in noisy calcium imaging. Existing systems include Suite2p (Pachitariu et al., 2017), CaImAn (Giovannucci et al., 2019), U-Net (Ronneberger et al., 2015), and calcium-imaging CNNs (Klibisz et al., 2017; Soltanian-Zadeh et al., 2019). We are not claiming a new architecture. Our contribution is a controlled comparison on the same split and degradations. Speak slowly and pause after the question.');
 }
}
if (!threeMinuteMode) {
// 3 Reproducible data and evaluation flow.
{
 const s=base('From raw movie to held-out score',3);
 const cards=[['12','train'],['3','validation'],['4','test'],['1,296','test ROIs']];
 cards.forEach((c,i)=>{const x=.73+i*3.13;rect(s,x,1.41,2.79,1.17,C.pale,C.grid,.08);text(s,c[0],x+.15,1.57,1.50,.54,32,i===3?C.magenta:C.ink,true);text(s,c[1],x+1.42,1.73,1.19,.37,16,C.muted);});
 const boxes=[['Neurofinder','labeled movies'],['Sample','128 frames'],['Normalize','mean image'],['Detect','three methods'],['Score','IoU > 0.5']];
 boxes.forEach((b,i)=>{let x=.72+i*2.54;rect(s,x,3.37,2.24,1.45,C.pale,C.grid,.08);text(s,b[0],x+.13,3.58,1.98,.34,19,C.ink,true);text(s,b[1],x+.13,4.09,1.98,.47,15,C.muted);if(i<4)text(s,'→',x+2.29,3.84,.24,.35,20,C.magenta,true,{align:'center'});});
 text(s,'Split by recording. Choose settings on validation data. Keep test annotations and models fixed.',.77,5.65,11.72,.83,20,C.ink,true);
 note(s,'Each recording contributes 128 evenly spaced frames. We average and normalize to a 0-to-1 image, keeping ROI coordinates as ground truth. The four held-out recordings have 1,296 ROIs. Training and validation choose models and settings; test recordings are only scored. IoU strictly greater than 0.5 determines one-to-one matches. A recording, not a frame or a pixel, is the evaluation unit.');
}
// 4 Essential algorithm details.
{
 const s=base('Three methods, one scoring rule',4);
 const methods=[
  ['Threshold','Local brightness above the 95th percentile','Gaussian background subtraction, morphology, components'],
  ['Random forest','100 trees classify pixels from 7 image features','Intensity, local contrast, variation, gradient; cutoff 0.7'],
  ['U-Net','Small encoder–decoder predicts pixel probabilities','128 × 128 training patches, 16 base channels; cutoff 0.7']
 ];
 methods.forEach((a,i)=>{const x=.7+i*4.20;rect(s,x,1.53,3.84,3.53,C.pale,C.grid,.08);text(s,a[0],x+.19,1.80,3.42,.42,24,C.magenta,true);text(s,a[1],x+.19,2.55,3.42,.93,20,C.ink,true);text(s,a[2],x+.19,3.78,3.42,.95,16,C.muted);});
 rect(s,.73,5.49,11.84,.85,'E7F1F3','E7F1F3',.06);
 text(s,'All methods: connected components → one-to-one ROI match at IoU > 0.5 → F1 and Dice',.98,5.72,11.26,.47,18,C.ink,true);
 note(s,'Threshold is a hand-designed local-brightness rule. The forest classifies each pixel from seven local image features. U-Net learns spatial patterns from image patches. Validation selects thresholds and area ranges, then all settings are frozen. All three use the same morphology and connected-component implementation; a prediction counts as a found neuron only when one-to-one IoU is strictly greater than 0.5. Briefly point to each column, then the common scoring rule.');
}
// 5 Real clean comparison.
{
 const s=base('Clean predictions miss many annotated ROIs',5);
 image(s,path.join(root,'..','midpoint','figures','clean_comparison.png'),.7,1.54,11.95,4.26,'Same held-out crop showing image, ground truth, threshold, forest, and U-Net predictions');
 text(s,'Held-out recording 02.01 · same 192 × 192 crop in every panel',.75,6.18,11.8,.34,15,C.muted);
 note(s,'These are real saved predictions. Magenta outlines on the ground-truth panel show annotated ROI pixels; on the model panels they show predicted regions.');
}
// 6 Clean quantitative result.
{
 const s=base('The threshold baseline leads on clean images',6);
 const names=['Threshold','Random forest','U-Net'];
 const values=[.1619,.0882,.1307];
 s.addChart(pptx.ChartType.bar,[{name:'Neuron F1',labels:names,values}],{x:.8,y:1.55,w:7.1,h:4.95,catAxisLabelFontFace:'Arial',catAxisLabelFontSize:15,valAxisLabelFontFace:'Arial',valAxisLabelFontSize:12,valAxisMaxVal:.2,valAxisMinVal:0,valGridLine:{color:C.grid,size:.5},showLegend:false,showValue:true,dataLabelPosition:'outEnd',dataLabelColor:C.ink,dataLabelFormatCode:'0.000',chartColors:[C.magenta],showTitle:false,showBorder:false});
 rect(s,8.55,1.71,3.96,3.78,C.pale,C.grid,.08);text(s,'107 / 1,296',8.84,2.06,3.32,.72,35,C.magenta,true);text(s,'ROIs matched by the best method',8.84,3.04,3.24,.83,19,C.ink);text(s,'Recall is low for all three methods.',8.84,4.38,3.27,.63,17,C.muted);
 note(s,'The clean mean neuron F1 values are 0.1619 for threshold, 0.0882 for forest, and 0.1307 for U-Net. The baseline also leads mean pixel Dice at 0.2052.');
}
// 7 Degradation examples (full deck).
if (!shortMode) {
 const s=base('The same test image under controlled degradation',7);
 image(s,fig('degradation_examples.png'),.67,1.18,11.98,5.63,'Clean, Gaussian-noise, and 0.2 contrast examples with real predictions from all three models');
 text(s,'Gaussian σ = 0.15 uses one seeded draw here · contrast factor = 0.2 is deterministic',.7,6.9,11.7,.28,13,C.muted);
 note(s,'All images are normalized first. Synthetic degradation is applied afterward with no renormalization. The models and ROI annotations remain fixed.');
}
// 8 Noise charts.
{
 const s=base('Noise lowers pixel overlap on every recording',8);
 text(s,'Neuron F1',.8,1.34,5.1,.42,20,C.ink,true);text(s,'Pixel Dice',7.0,1.34,5.1,.42,20,C.ink,true);
 const lv=[0,.03,.06,.1,.15];chart(s,data('gaussian_noise','mean_instance_f1',lv),.55,1.84,6.05,4.61,.2);chart(s,data('gaussian_noise','mean_pixel_dice',lv),6.77,1.84,6.05,4.61,.23);
 text(s,'At σ = 0.15, Dice falls on all 4 recordings for every method.',.77,6.66,11.86,.38,17,C.magenta,true);
 note(s,'Three seeded noise draws were averaged within each recording before the four-recording mean. Forest F1 rises slightly at the strongest noise even though its pixel Dice falls on every recording.');
}
// 9 Contrast charts.
{
 const s=base('Severe contrast loss harms the learned methods',9);
 text(s,'Neuron F1',.8,1.34,5.1,.42,20,C.ink,true);text(s,'Pixel Dice',7.0,1.34,5.1,.42,20,C.ink,true);
 const lv=[1,.8,.6,.4,.2];chart(s,data('contrast','mean_instance_f1',lv),.55,1.84,6.05,4.61,.2);chart(s,data('contrast','mean_pixel_dice',lv),6.77,1.84,6.05,4.61,.23);
 text(s,'At factor 0.2, forest and U-Net F1 fall on all 4 recordings.',.77,6.66,11.86,.38,17,C.magenta,true);
 note(s,'Contrast is scaled around each image median. The baseline is exactly invariant to this isolated positive scaling because its Gaussian difference and percentile threshold scale together. This is not a real-world low-light guarantee.');
}
// 10 Failure cases (full deck).
if (!shortMode) {
 const s=base('Three errors in real saved predictions',10);
 image(s,fig('failure_examples.png'),.64,1.32,12.04,4.66,'Missed U-Net ROI, forest false positive, and possible U-Net merge; cyan annotations, magenta predictions, orange selected cases');
 text(s,'Cyan: annotated ROI    Magenta: prediction    Orange: selected case',.8,6.23,11.65,.34,16,C.muted);
 note(s,'Left: U-Net misses annotated ROI 22 under one-to-one IoU matching. Middle: forest component 34 has zero annotated-pixel overlap. Right: U-Net component 38 covers at least 25 percent of two annotated ROIs, making it a possible merge. These are examples, not prevalence estimates.');
}
// 11 Conclusion and next experiments.
{
 const s=base('',11,true);text(s,'What we can conclude',.7,.67,11.95,.68,36,C.white,true);
 const items=[['Clean','Threshold has the highest mean F1 and Dice.'],['Noise','All three lose pixel Dice on every recording at σ = 0.15.'],['Contrast','Forest and U-Net lose F1 on every recording at factor 0.2.']];
 items.forEach((a,i)=>{let y=1.65+i*1.28;rect(s,.71,y,11.9,1.03,'203841','203841',.08);text(s,a[0],.94,y+.2,2.0,.43,21,C.cyan,true);text(s,a[1],3.05,y+.2,9.17,.51,20,C.white);});
 text(s,'Next: audit misses and possible merges across recordings; test combined noise and contrast.',.74,5.82,11.62,.74,19,'D3E4E6');
 note(s,'The held-out set has four recordings. The contrast test does not preserve an independent noise floor, and the 128-frame mean loses temporal information. Further choices should use training and validation data before new held-out evaluation.');
}
// 12 Data and research sources (full deck).
if (!shortMode) {
 const s=base('Data, code, and research sources',12);
 const sources=[
  ['Project code and results','github.com/jengaWiz/neuron-robustness'],
  ['Neurofinder benchmark','github.com/codeneuro/neurofinder'],
  ['Segmentation context','Ronneberger et al. (2015) · Pachitariu et al. (2017) · Giovannucci et al. (2019)']
 ];
 sources.forEach((a,i)=>{const y=1.55+i*1.35;rect(s,.7,y,11.9,1.07,C.pale,C.grid,.08);text(s,a[0],.94,y+.16,3.38,.33,18,C.magenta,true);text(s,a[1],4.1,y+.17,8.17,.64,17,C.ink);});
 text(s,'Full methods, limitations, and bibliography are in the final ACM paper.',.79,6.12,11.82,.47,18,C.muted);
 note(s,'The public repository contains source code, aggregate metrics, figures, the paper, and this presentation. Raw recordings and trained checkpoints are intentionally excluded.');
}
}
if (threeMinuteMode) {
 // 3 Method: data, models, and one scoring rule.
 {
  const s=base('How the comparison works',3);
  text(s,'19 labeled recordings: 12 train · 3 validation · 4 held-out test',.78,1.40,11.75,.55,23,C.ink,true);
  const steps=[['Prepare','Average 128 frames; normalize to 0–1'],['Detect','Threshold · forest · U-Net'],['Score','One-to-one ROI IoU > 0.5']];
  steps.forEach((a,i)=>{const x=.72+i*4.20;rect(s,x,2.40,3.84,1.88,C.pale,C.grid,.08);text(s,a[0],x+.19,2.66,3.43,.39,22,C.magenta,true);text(s,a[1],x+.19,3.30,3.41,.63,19,C.ink);if(i<2)text(s,'→',x+3.90,3.05,.24,.38,20,C.magenta,true);});
  text(s,'The baseline uses local brightness; the forest uses 7 image features; U-Net learns from patches.',.78,5.00,11.72,.85,20,C.ink,true);
  text(s,'Validation chooses settings. The same fixed models and annotations are used at every severity.',.78,6.13,11.70,.46,17,C.muted);
  note(s,'About 35 seconds. “I split 19 labeled recordings by recording. For each, I averaged 128 movie frames and normalized the mean image. The baseline detects local brightness, the forest uses seven image features, and U-Net learns from patches. I selected settings on validation data, then kept the methods fixed. A neuron counts only if one predicted component matches one annotated ROI with IoU above 0.5.”');
 }
 // 4 A real clean comparison and the key clean result.
 {
  const s=base('Clean test: many annotated cells are missed',4);
  image(s,path.join(root,'..','midpoint','figures','clean_comparison.png'),.71,1.27,11.91,3.70,'Real held-out crop with mean image, ground truth, and three method predictions');
  text(s,'Mean neuron F1',.79,5.37,2.22,.39,18,C.ink,true);
  const scores=[['Threshold','0.162'],['Forest','0.088'],['U-Net','0.131']];
  scores.forEach((a,i)=>{const x=3.04+i*3.16;rect(s,x,5.24,2.77,.92,C.pale,C.grid,.06);text(s,a[0],x+.13,5.42,1.52,.37,17,C.muted);text(s,a[1],x+1.57,5.37,1.00,.43,22,i===0?C.magenta:C.ink,true);});
  text(s,'Best method matched 107 of 1,296 test ROIs.',.79,6.48,11.73,.38,18,C.magenta,true);
  note(s,'About 30 seconds. “Here are real predictions on one held-out crop. The magenta outlines in ground truth are annotated cells; the next panels show predicted regions. All methods miss many cells. Across four test recordings the threshold baseline has the highest mean F1, 0.162, yet it matched only 107 of 1,296 annotated ROIs.”');
 }
 // 5 Two decisive robustness results, each with a native chart.
 {
  const s=base('Noise and contrast change the result differently',5);
  text(s,'Noise: pixel Dice',.80,1.28,5.54,.41,20,C.ink,true);
  text(s,'Contrast: neuron F1',7.00,1.28,5.54,.41,20,C.ink,true);
  chart(s,data('gaussian_noise','mean_pixel_dice',[0,.03,.06,.1,.15]),.58,1.78,6.03,4.67,.23);
  chart(s,data('contrast','mean_instance_f1',[1,.8,.6,.4,.2]),6.77,1.78,6.03,4.67,.20);
  text(s,'At strongest noise: Dice falls for all 3 methods on all 4 recordings.',.73,6.63,5.86,.54,16,C.magenta,true);
  text(s,'At factor 0.2: forest and U-Net F1 fall on all 4 recordings.',6.91,6.63,5.84,.54,16,C.magenta,true);
  note(s,'About 35 seconds. “The left chart shows pixel overlap as Gaussian noise rises. At the strongest level, Dice fell for every method on every held-out recording. The right chart shows neuron F1 as contrast falls. Forest and U-Net declined on all four recordings. The flat threshold line reflects this particular percentile rule and synthetic scaling; it is not a guarantee for real dim recordings.” Point to the axis direction and one key line on each chart.');
 }
 // 6 One final answer and the main limitation.
 {
  const s=base('',6,true);
  text(s,'What the measured outcomes show',.69,.64,11.96,.67,36,C.white,true);
  const conclusions=[
   ['Clean','Mean neuron F1: threshold .162, U-Net .131, forest .088','Best method matched only 107 / 1,296 annotated ROIs'],
   ['Noise','At σ = .15, mean pixel Dice: .205 → .180 / .177 → .150 / .172 → .159','Threshold / forest / U-Net each fell on all 4 test recordings'],
   ['Contrast','At factor .2, mean F1: forest .088 → .001; U-Net .131 → .072','Threshold stayed .162 under this isolated synthetic transform']
  ];
  conclusions.forEach((a,i)=>{const y=1.49+i*1.27;rect(s,.72,y,11.88,1.13,'203841','203841',.07);text(s,a[0],.96,y+.25,1.89,.43,21,C.cyan,true);text(s,a[1],2.81,y+.15,9.39,.38,18,C.white,true);text(s,a[2],2.81,y+.65,9.40,.30,15,'BFD4D8');});
  text(s,'Limit: 19 labeled recordings, only four held out; degradations are synthetic.',.76,5.55,11.62,.43,18,'D3E4E6');
  text(s,'Next: audit misses and test combined noise plus contrast.',.76,6.17,11.62,.43,18,'D3E4E6');
  note(s,'About 30 seconds. “Clean mean F1 was .162 for threshold, .131 for U-Net, and .088 for forest; even the best method matched only 107 of 1,296 ROIs. Under strong noise, pixel Dice fell for every method on every test recording. With contrast factor .2, forest F1 fell nearly to zero and U-Net to .072. The baseline stayed flat only for this synthetic transform. We tested four recordings.” Pause for a question.');
 }
}
(async()=>{
  const filename = threeMinuteMode ? 'CSS486_Final_Presentation_3min.pptx' : shortMode ? 'CSS486_Final_Presentation_Short.pptx' : 'CSS486_Final_Presentation.pptx';
  await pptx.writeFile({fileName:path.join(root,filename)});
  console.log(`Wrote ${slideNumber}-slide presentation: ${filename}`);
})().catch(e=>{console.error(e);process.exit(1)});
