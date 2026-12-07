/** Build the CSS 486 final research presentation from committed metrics and figures. */
const fs = require('fs');
const path = require('path');
const pptxgen = require('pptxgenjs');
const pptx = new pptxgen();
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
  const s=pptx.addSlide(); s.background={color:dark?C.ink:C.white};
  if(title) text(s,title,.62,.42,12.05,.64,32,dark?C.white:C.ink,true);
  text(s,String(number).padStart(2,'0'),12.18,7.05,.48,.23,10,dark?'B9CDD1':C.muted,false,{align:'right'});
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
 note(s,'This project compares three segmentation methods on labeled Neurofinder recordings. The cover visual uses actual held-out predictions and controlled synthetic degradation.');
}
// 2 Research flow.
{
 const s=base('One experiment, three fixed methods',2); text(s,'Question',.67,1.33,1.3,.35,17,C.magenta,true);
 text(s,'How do neuron detections change as noise rises or contrast falls?',.67,1.79,11.5,.58,25,C.ink,true);
 const boxes=[['Dataset','19 labeled recordings'],['Preprocessing','128-frame means'],['Three methods','Threshold · forest · U-Net'],['Evaluation','One-to-one ROI IoU > 0.5'],['Robustness','Fixed-model degradation']];
 boxes.forEach((b,i)=>{let x=.7+i*2.54;rect(s,x,3.52,2.25,1.35,C.pale,C.grid,.1);text(s,b[0],x+.14,3.77,1.97,.34,20,C.ink,true);text(s,b[1],x+.14,4.17,1.97,.49,14,C.muted);if(i<4)text(s,'→',x+2.29,3.88,.24,.36,20,C.magenta,true,{align:'center'});});
 note(s,'The complete workflow uses recording-level splits. Only training and validation data choose settings. Every severity uses the same held-out images and annotations.');
}
// 3 Data and scoring.
{
 const s=base('The unit of evaluation is a recording',3); 
 const cards=[['12','train recordings'],['3','validation recordings'],['4','held-out test recordings'],['1,296','test ROIs']];
 cards.forEach((c,i)=>{const x=.68+i*3.17;rect(s,x,1.48,2.86,1.45,C.pale,C.grid,.08);text(s,c[0],x+.17,1.64,2.45,.57,34,i===3?C.magenta:C.ink,true);text(s,c[1],x+.17,2.32,2.45,.35,16,C.muted);});
 text(s,'A predicted component can match one annotated ROI only when IoU > 0.5.',.73,3.63,11.8,.62,23,C.ink,true);
 text(s,'Neuron F1 measures matched cells. Pixel Dice measures overlap of the complete masks.',.73,4.45,11.6,.8,19,C.muted);
 note(s,'The four held-out recordings contain 1,296 annotated ROIs. We average metrics across recordings, rather than treating all pixels or cells as independent test samples.');
}
// 4 Real clean comparison.
{
 const s=base('Clean predictions miss many annotated ROIs',4);
 image(s,path.join(root,'..','midpoint','figures','clean_comparison.png'),.7,1.54,11.95,4.26,'Same held-out crop showing image, ground truth, threshold, forest, and U-Net predictions');
 text(s,'Held-out recording 02.01 · same 192 × 192 crop in every panel',.75,6.18,11.8,.34,15,C.muted);
 note(s,'These are real saved predictions. Magenta outlines on the ground-truth panel show annotated ROI pixels; on the model panels they show predicted regions.');
}
// 5 Clean quantitative result.
{
 const s=base('The threshold baseline leads on clean images',5);
 const names=['Threshold','Random forest','U-Net'];
 const values=[.1619,.0882,.1307];
 s.addChart(pptx.ChartType.bar,[{name:'Neuron F1',labels:names,values}],{x:.8,y:1.55,w:7.1,h:4.95,catAxisLabelFontFace:'Arial',catAxisLabelFontSize:15,valAxisLabelFontFace:'Arial',valAxisLabelFontSize:12,valAxisMaxVal:.2,valAxisMinVal:0,valGridLine:{color:C.grid,size:.5},showLegend:false,showValue:true,dataLabelPosition:'outEnd',dataLabelColor:C.ink,dataLabelFormatCode:'0.000',chartColors:[C.magenta],showTitle:false,showBorder:false});
 rect(s,8.55,1.71,3.96,3.78,C.pale,C.grid,.08);text(s,'107 / 1,296',8.84,2.06,3.32,.72,35,C.magenta,true);text(s,'ROIs matched by the best method',8.84,3.04,3.24,.83,19,C.ink);text(s,'Recall is low for all three methods.',8.84,4.38,3.27,.63,17,C.muted);
 note(s,'The clean mean neuron F1 values are 0.1619 for threshold, 0.0882 for forest, and 0.1307 for U-Net. The baseline also leads mean pixel Dice at 0.2052.');
}
// 6 Degradation examples.
{
 const s=base('The same test image under controlled degradation',6);
 image(s,fig('degradation_examples.png'),.67,1.18,11.98,5.63,'Clean, Gaussian-noise, and 0.2 contrast examples with real predictions from all three models');
 text(s,'Gaussian σ = 0.15 uses one seeded draw here · contrast factor = 0.2 is deterministic',.7,6.9,11.7,.28,13,C.muted);
 note(s,'All images are normalized first. Synthetic degradation is applied afterward with no renormalization. The models and ROI annotations remain fixed.');
}
// 7 Noise charts.
{
 const s=base('Noise lowers pixel overlap on every recording',7);
 text(s,'Neuron F1',.8,1.34,5.1,.42,20,C.ink,true);text(s,'Pixel Dice',7.0,1.34,5.1,.42,20,C.ink,true);
 const lv=[0,.03,.06,.1,.15];chart(s,data('gaussian_noise','mean_instance_f1',lv),.55,1.84,6.05,4.61,.2);chart(s,data('gaussian_noise','mean_pixel_dice',lv),6.77,1.84,6.05,4.61,.23);
 text(s,'At σ = 0.15, Dice falls on all 4 recordings for every method.',.77,6.66,11.86,.38,17,C.magenta,true);
 note(s,'Three seeded noise draws were averaged within each recording before the four-recording mean. Forest F1 rises slightly at the strongest noise even though its pixel Dice falls on every recording.');
}
// 8 Contrast charts.
{
 const s=base('Severe contrast loss harms the learned methods',8);
 text(s,'Neuron F1',.8,1.34,5.1,.42,20,C.ink,true);text(s,'Pixel Dice',7.0,1.34,5.1,.42,20,C.ink,true);
 const lv=[1,.8,.6,.4,.2];chart(s,data('contrast','mean_instance_f1',lv),.55,1.84,6.05,4.61,.2);chart(s,data('contrast','mean_pixel_dice',lv),6.77,1.84,6.05,4.61,.23);
 text(s,'At factor 0.2, forest and U-Net F1 fall on all 4 recordings.',.77,6.66,11.86,.38,17,C.magenta,true);
 note(s,'Contrast is scaled around each image median. The baseline is exactly invariant to this isolated positive scaling because its Gaussian difference and percentile threshold scale together. This is not a real-world low-light guarantee.');
}
// 9 Failure cases.
{
 const s=base('Three errors in real saved predictions',9);
 image(s,fig('failure_examples.png'),.64,1.32,12.04,4.66,'Missed U-Net ROI, forest false positive, and possible U-Net merge; cyan annotations, magenta predictions, orange selected cases');
 text(s,'Cyan: annotated ROI    Magenta: prediction    Orange: selected case',.8,6.23,11.65,.34,16,C.muted);
 note(s,'Left: U-Net misses annotated ROI 22 under one-to-one IoU matching. Middle: forest component 34 has zero annotated-pixel overlap. Right: U-Net component 38 covers at least 25 percent of two annotated ROIs, making it a possible merge. These are examples, not prevalence estimates.');
}
// 10 Conclusion and next experiments.
{
 const s=base('',10,true);text(s,'What we can conclude',.7,.67,11.95,.68,36,C.white,true);
 const items=[['Clean','Threshold has the highest mean F1 and Dice.'],['Noise','All three lose pixel Dice on every recording at σ = 0.15.'],['Contrast','Forest and U-Net lose F1 on every recording at factor 0.2.']];
 items.forEach((a,i)=>{let y=1.65+i*1.28;rect(s,.71,y,11.9,1.03,'203841','203841',.08);text(s,a[0],.94,y+.2,2.0,.43,21,C.cyan,true);text(s,a[1],3.05,y+.2,9.17,.51,20,C.white);});
 text(s,'Next: audit misses and possible merges across recordings; test combined noise and contrast.',.74,5.82,11.62,.74,19,'D3E4E6');
 note(s,'The held-out set has four recordings. The contrast test does not preserve an independent noise floor, and the 128-frame mean loses temporal information. Further choices should use training and validation data before new held-out evaluation.');
}
// 11 Data and research sources.
{
 const s=base('Data, code, and research sources',11);
 const sources=[
  ['Project code and results','github.com/jengaWiz/neuron-robustness'],
  ['Neurofinder benchmark','github.com/codeneuro/neurofinder'],
  ['Segmentation context','Ronneberger et al. (2015) · Pachitariu et al. (2017) · Giovannucci et al. (2019)']
 ];
 sources.forEach((a,i)=>{const y=1.55+i*1.35;rect(s,.7,y,11.9,1.07,C.pale,C.grid,.08);text(s,a[0],.94,y+.16,3.38,.33,18,C.magenta,true);text(s,a[1],4.1,y+.17,8.17,.64,17,C.ink);});
 text(s,'Full methods, limitations, and bibliography are in the final ACM paper.',.79,6.12,11.82,.47,18,C.muted);
 note(s,'The public repository contains source code, aggregate metrics, figures, the paper, and this presentation. Raw recordings and trained checkpoints are intentionally excluded.');
}
(async()=>{await pptx.writeFile({fileName:path.join(root,'CSS486_Final_Presentation.pptx')});console.log('Wrote 11-slide presentation');})().catch(e=>{console.error(e);process.exit(1)});
