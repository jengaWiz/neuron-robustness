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
 const s=base('',1,true);
 if (threeMinuteMode) {
  text(s,'Can computers find neurons\nin difficult images?',.68,1.07,6.35,1.69,40,C.white,true);
  text(s,'Three approaches to calcium imaging',.72,3.30,5.85,.68,22,'B9D5DA');
  text(s,'Ayaan Ali  |  CSS 486 Machine Intelligence',.72,6.47,6.5,.42,15,C.white);
  image(s,fig('audience_task.png'),7.10,1.64,5.57,3.00,'Real calcium summary image beside annotated neuron outlines');
  note(s,'About 10 seconds. “This project asks whether a computer can still identify neurons when microscope images are hard to see.” Speak toward the back of the room and pause briefly on the image.');
 } else {
  text(s,'Robustness of neuron\nsegmentation methods',.68,1.00,6.25,1.55,42,C.white,true);
  text(s,'Noise and reduced contrast in calcium imaging',.72,3.08,5.72,.78,22,'B9D5DA');
  text(s,'Ayaan Ali  |  CSS 486 Machine Intelligence',.72,6.48,6.4,.4,15,C.white);
  image(s,fig('degradation_examples.png'),7.1,1.4,5.55,4.4,'Real test image with clean, noisy, and reduced-contrast predictions');
  note(s,'This project compares three segmentation methods on labeled Neurofinder recordings. The cover visual uses actual held-out predictions and controlled synthetic degradation.');
 }
}
// 2 Brief goal and prior work.
{
 if (threeMinuteMode) {
  const s=base('The task: draw an outline around each neuron',2);
  image(s,fig('audience_task.png'),.71,1.44,7.00,3.66,'Same real calcium image without and with annotated neuron outlines');
  rect(s,8.04,1.50,4.53,3.58,C.pale,C.grid,.08);
  text(s,'Why?',8.33,1.79,3.89,.42,22,C.magenta,true);
  text(s,'Calcium imaging records cells glowing over time. We need one outline per neuron to study each cell separately.',8.33,2.39,3.89,1.30,20,C.ink);
  text(s,'Challenge: faint or touching cells can be missed or merged.',8.33,4.02,3.90,.78,18,C.ink,true);
  text(s,'Related work: Suite2p and CaImAn analyze calcium movies; U-Net is an image-segmentation model.',.80,5.64,11.81,.70,18,C.muted);
  text(s,'Pachitariu et al. (2017) · Giovannucci et al. (2019) · Ronneberger et al. (2015)',.80,6.78,11.80,.22,10,C.muted);
  note(s,'About 25 seconds. “This is a calcium image. The pink lines are neurons marked by researchers. We want a computer to draw those lines so we can study each cell separately. Some cells are faint or touch. Existing tools include Suite2p, CaImAn, and U-Net.”');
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
 // 3 Three methods and a fair test.
 {
  const s=base('I compared three ways to draw the outlines',3);
  text(s,'19 labeled recordings: 12 for training · 3 to choose settings · 4 for testing',.77,1.39,11.80,.52,21,C.ink,true);
  const methods=[
   ['Brightness rule','Marks spots brighter than their nearby background.'],
   ['Random forest','Many decision trees vote using pixel patterns.'],
   ['U-Net','A neural network learns likely cell shapes from examples.']
  ];
  methods.forEach((a,i)=>{const x=.71+i*4.20;rect(s,x,2.34,3.84,2.60,C.pale,C.grid,.08);text(s,a[0],x+.19,2.66,3.43,.43,22,C.magenta,true);text(s,a[1],x+.19,3.40,3.43,1.12,20,C.ink);});
  text(s,'After training, I added noise or lowered contrast in the same test images.',.79,5.49,11.68,.53,21,C.ink,true);
  text(s,'Each method was checked against the same hand-labeled neuron outlines.',.79,6.28,11.68,.41,18,C.muted);
  note(s,'About 30 seconds. “I used 19 recordings: twelve to train, three to choose settings, and four to test. I compared a brightness rule, a random forest that combines pixel clues, and U-Net, a neural network. All were tested on the same images after I added noise or lowered contrast.”');
 }
 // 4 Real predictions and an accessible count of matched cells.
 {
  const s=base('First result: the images were already hard',4);
  image(s,path.join(root,'..','midpoint','figures','clean_comparison.png'),.71,1.37,11.91,3.10,'Real held-out crop with image, annotated outlines, and three method predictions');
  text(s,'Annotated neurons correctly matched across four test recordings:',.79,4.72,11.68,.42,18,C.ink,true);
  const matched=[['Brightness rule','107'],['U-Net','86'],['Random forest','61']];
  matched.forEach((a,i)=>{const x=.73+i*4.20;rect(s,x,5.27,3.84,.92,C.pale,C.grid,.06);text(s,a[0],x+.17,5.48,2.35,.35,17,C.muted);text(s,a[1],x+2.72,5.40,.84,.46,26,i===0?C.magenta:C.ink,true,{align:'right'});});
  text(s,'Even without added damage, the best method matched only 8% of 1,296 annotated neurons.',.79,6.52,11.68,.41,18,C.magenta,true);
  note(s,'About 30 seconds. “These are predictions on one real test image. The second panel shows researcher annotations; the last three show the methods’ outlines. The simple rule matched 107 cells, U-Net 86, and forest 61, out of 1,296 annotated cells. Even without added damage, the best found only eight percent.”');
 }
 // 5 Illustrate the degradations and the unexpected metric disagreement.
 {
  const s=base('Second result: one score hid worse outlines',5);
  image(s,fig('audience_degradations.png'),.72,1.37,7.65,2.81,'Same real test crop shown normally, with added noise, and with lower contrast');
  rect(s,8.64,1.44,3.97,2.08,C.pale,C.grid,.07);
  text(s,'Added noise',8.86,1.65,3.51,.40,21,C.magenta,true);
  text(s,'Forest cell-detection score: 0.088 → 0.093',8.86,2.14,3.50,.60,17,C.ink);
  text(s,'But outline overlap: 0.177 → 0.150',8.86,2.91,3.50,.42,17,C.ink,true);
  rect(s,8.64,3.77,3.97,1.95,C.pale,C.grid,.07);
  text(s,'Lower contrast',8.86,3.98,3.51,.40,21,C.magenta,true);
  text(s,'Forest nearly stopped matching cells; U-Net also declined.',8.86,4.48,3.50,.77,18,C.ink);
  text(s,'The brightness rule stayed flat only in this artificial test.',.78,5.84,11.72,.52,18,C.muted);
  text(s,'Images: one real test crop with synthetic changes. Scores: mean across four test recordings.',.78,6.60,11.70,.31,13,C.muted);
  note(s,'About 40 seconds. “Here is the same image with added noise and reduced contrast. Under noise, the forest’s cell-detection score rose slightly, but the accuracy of its outlines fell. So one score hid a real problem. Low contrast hurt the trained models; the simple rule stayed flat only under this artificial change.”');
 }
 // 6 The nontrivial result, in words the audience can repeat.
 {
  const s=base('',6,true);
  text(s,'What I learned',.71,.65,11.93,.70,38,C.white,true);
  text(s,'The simplest method found more neurons, but no method found most of them.',.74,1.50,11.84,1.05,28,C.white,true);
  const findings=[
   ['Only 8%','The best method matched 107 of 1,296 annotated neurons.'],
   ['Simple won','The brightness rule beat the two trained models here.'],
   ['One score hid damage','Noise worsened outlines while the forest’s cell score rose slightly.']
  ];
  findings.forEach((a,i)=>{const y=2.93+i*1.02;rect(s,.74,y,11.82,.84,'203841','203841',.07);text(s,a[0],.95,y+.17,3.09,.42,20,C.cyan,true);text(s,a[1],4.09,y+.17,8.13,.43,18,C.white);});
  text(s,'Limit: only four held-out recordings; the image changes were synthetic.',.78,6.16,11.68,.43,18,'D3E4E6');
  note(s,'About 25 seconds. “None of the methods found most neurons, and the simplest did best in this setup. Also, one detection score missed worsening outlines under noise. This is based on four test recordings, so I would next inspect missed cells and use more of the movie instead of just a sampled average.” Pause for a question.');
 }
}
(async()=>{
  const filename = threeMinuteMode ? 'CSS486_Final_Presentation_3min.pptx' : shortMode ? 'CSS486_Final_Presentation_Short.pptx' : 'CSS486_Final_Presentation.pptx';
  await pptx.writeFile({fileName:path.join(root,filename)});
  console.log(`Wrote ${slideNumber}-slide presentation: ${filename}`);
})().catch(e=>{console.error(e);process.exit(1)});
