"""Editable source for the Drift design brief. Requires reportlab and the supplied stills."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
import json, math
from math import exp
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
ART=ROOT/'design'/'stills'
NUM=json.loads((HERE/'bounds.json').read_text())
FN={'R':'InstrumentSans-400','S':'InstrumentSans-500','B':'InstrumentSans-600','L':'Manrope-500','LB':'Manrope-700','I':'InstrumentSerif-Italic','M':'IBMPlexMono-Medium','MR':'IBMPlexMono-Regular'}
for k,p in FN.items():
    pdfmetrics.registerFont(TTFont(k,str(ROOT/'fonts'/(p+'.ttf'))))
W=612;H=792
INK='#102F33';TEXT='#16383B';BODY='#254749';GREY='#436366';LIGHT='#8EACA9';RULE='#BBCECA';PAPER='#FBFCF7';TEAL='#006C68';ORANGE='#A44712';BLUE='#527585';MINT='#81ECD4';GOLD='#FFC271';DARK='#071D25';MIST='#E5F1EB'
C=Canvas(str(HERE/'Drift-Design.pdf'),pagesize=(W,H),pageCompression=1)
C.setTitle('Drift | Can a vein replace the test tube?')
C.setAuthor('Drift concept study')
C.setSubject('A proposed noninvasive MR experiment for LDL-C and HDL-C, its limits, and a validation plan')
def ink(x):return HexColor(x)
def width(t,fn,sz,cs=0):return pdfmetrics.stringWidth(t,fn,sz)+cs*max(len(t)-1,0)
def text(x,y,t,sz=11,fn='R',clr=INK,align='l',cs=0,limit=None):
    missing=[a for a in t if ord(a) not in pdfmetrics.getFont(fn).face.charToGlyph]
    if missing:raise ValueError((t,fn,missing))
    ww=width(t,fn,sz,cs)
    if limit and ww>limit+1:print('Overrun',y,round(ww-limit,1),t)
    if align=='c':x-=ww/2
    if align=='r':x-=ww
    if (x<0 or x+ww>W) and len(t)>1:print('Outside',x,x+ww,t)
    block=C.beginText(x,H-y);block.setFont(fn,sz);block.setCharSpace(cs);block.setFillColor(ink(clr));block.textOut(t);C.drawText(block)
    return ww
def wrap(s,w,sz,f,cs=0):
    lines=[];cur=''
    for word in s.split():
        t=(cur+' '+word).strip()
        if cur and width(t,f,sz,cs)>w:
            lines.append(cur);cur=word
        else:cur=t
    if cur:lines.append(cur)
    return lines
def para(x,y,w,s,sz=11.65,lead=15.4,fn='R',clr=BODY,upto=734,cs=-.08):
    parts=wrap(s,w,sz,fn,cs)
    for i,line in enumerate(parts):text(x,y+lead*i,line,sz,fn,clr,cs=cs,limit=w)
    last=y+(len(parts)-1)*lead
    if last>upto+.5:print('Tight',page,'y',last,'wanted',upto,s[:48])
    return last
def label(x,y,s,clr=TEAL,sz=8.65,align='l'):
    return text(x,y,s,sz,'M',clr,align,cs=.47)
def rule(y,x=42,x1=570,color=RULE,width=.68):
    C.setStrokeColor(ink(color));C.setLineWidth(width);C.line(x,H-y,x1,H-y)
def path(points,clr,stroke=.8,dash=False):
    C.saveState();C.setStrokeColor(ink(clr));C.setLineWidth(stroke);C.setLineJoin(1);C.setLineCap(1)
    if dash:C.setDash([4,3])
    p=C.beginPath();p.moveTo(points[0][0],H-points[0][1])
    for x,y in points[1:]:p.lineTo(x,H-y)
    C.drawPath(p,fill=0,stroke=1);C.restoreState()
def dot(x,y,r,color):
    C.setFillColor(ink(color));C.circle(x,H-y,r,fill=1,stroke=0)
def rect(x,y,w,h,c,r=0):
    C.setFillColor(ink(c));C.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def picture(name,x,y,w,h=None):
    im=ImageReader(str(ART/(name+'.png')))
    a,b=im.getSize()
    if h is None:h=w*b/a
    C.drawImage(im,x,H-y-h,w,h,mask='auto')
def logo(x,y,r=10,clr=INK):
    C.saveState();C.translate(x,H-y);C.rotate(32);C.setStrokeColor(ink(clr));C.setLineWidth(.106*r)
    for i in [-1,0,1]:C.ellipse((i*.4-.52)*r,-.86*r,(i*.4+.52)*r,.86*r,fill=0,stroke=1)
    C.restoreState()
def start(n,section,heading,word=None):
    global page
    page=n;rect(0,0,W,H,PAPER)
    C.bookmarkPage('sheet'+str(n));C.addOutlineEntry(section.title(),'sheet'+str(n))
    logo(52,36,10);text(67,41,'Drift',17,'LB',INK,cs=-.9)
    label(570,40,section,TEAL,9,'r')
    rule(59)
    if heading:
        w=text(41,104,heading,37,'S',INK,cs=-1.18)
        if word:text(49+w,104,word,41,'I',TEAL,cs=-.32)
def footer():
    rule(747);label(42,768,'DESIGN STUDY    /    NO CLINICAL VALIDATION',GREY,8.25)
    label(570,768,f'0{page}    /    06',GREY,8.25,'r')
    C.showPage()
def section(x,y,title,w=252):
    return text(x,y,title,16.5,'B',INK,cs=-.45,limit=w)
def pair(y,a,sa,b,sb,stop,sz=11.65,lead=15.4):
    for x,h,v in [(42,a,sa),(318,b,sb)]:
        section(x,y,h)
        para(x,y+23,251,v,sz,lead,upto=stop)
def first():
    start(1,'01     /     THE PROPOSAL',None)
    text(40,112,'Could a vein replace',44,'S',INK,cs=-1.76)
    text(40,164,'the test tube?',57,'I',TEAL,cs=-.78)
    picture('Hero',42,188,528)
    label(42,511,'THE QUESTION')
    text(42,541,'Can we separate LDL-C and HDL-C through intact skin?',21.1,'S',INK,cs=-.54,limit=531)
    para(42,565,528,'Drift would use a magnetic label to isolate the signal from moving blood. A second measurement would combine the motion of its lipoproteins with the chemistry of their cargo. The proposed output is the amount of cholesterol carried in each class, in mg/dL.',12.65,16.5,upto=621)
    rule(633)
    label(42,656,'TARGET')
    para(42,679,222,'A two-minute forearm scan with no puncture, dye or personal blood calibration. A paired phone would store trends and prepare a report.',11.65,15.4,upto=732)
    label(294,656,'CURRENT STATUS',ORANGE)
    para(294,679,276,'The film shows a design and simulated readings. No scanner has been built or tested. There is no evidence yet that it can meet the speed, safety or accuracy targets.',11.65,15.4,upto=732)
    footer()
def second():
    start(2,'02     /     THE INSTRUMENT','Isolate the','moving blood')
    picture('Mechanism',42,126,528)
    # Markers on the exploded drawing refer to component function, not field strength.
    for x,y,a,b,c,d in [(140,285,91,265,'A','Arm rest'),(254,223,157,164,'B','Gradient insert'),(307,206,253,151,'C','Coils'),(365,228,415,322,'D','Magnet')]:
        xx=a;yy=b
        pts=[(x,y),(xx,yy+8 if b<y else yy-13)]
        path(pts,GREY,.75);dot(x,y,2.45,INK)
        text(a,b,c+'   '+d,9.1,'M',INK,'c',cs=.15)
    para(42,372,528,'The shell measures 352 × 224 × 290 mm. The slide extends beyond it. The model reserves space for the magnet and gradient insert. Field uniformity, shielding, cooling and power could require a much larger installation.',10.4,13.6,fn='R',clr=GREY,upto=406)
    rule(414)
    pair(441,'1    Find the vein     /     15 s','A magnetic resonance (MR) survey would locate a shallow vein and use its water signal to measure flow speed, direction and variation. Reject a moving arm, a collapsed vein or a wide range of arrival times.',
         '2    Tag and read     /     90 s','One coil would invert magnetization in a thin upstream band, including lipid protons. A second, downstream coil would read the arriving spins. Subtract the tag scan from a matched control to suppress stationary tissue. [1]',555,11.45,15)
    rule(569)
    pair(596,'3    Qualify and sync     /     15 s','Report both estimates only if the flow, spectral fit and uncertainty checks pass. Pair the phone outside the magnetic safety zone. Encrypt transfer and local logs. Share only after the user previews and approves a report.',
         'Why two distances matter','The coil centers are 28 mm apart. Gradients would select narrower bands just 8 mm apart. At 20 mm/s, travel takes 0.40 s. With a 0.71 s relaxation proxy, 57% of the tag survives, versus 14% over 28 mm. [3]',710,11.45,15)
    label(42,727,'ILLUSTRATIVE TIME BUDGET    /    COIL SPACING ENLARGED IN THE FILM',GREY,7.95)
    footer()
def third():
    start(3,'03     /     FEASIBILITY','Can diffusion survive','the flow?')
    para(42,133,528,'An HDL particle is typically smaller than an LDL particle. In a simple fluid it spreads farther in the same time. A strong magnetic field gradient could make that difference visible as signal loss. [2]',12.4,16.4,upto=173)
    rect(42,188,528,181,DARK)
    picture('Pair',42,206,245)
    for x,s,v,c in [(116,'LDL','22 nm',GOLD),(222,'HDL','10 nm',MINT)]:
        text(x,347,s+'    '+v,10.5,'M',c,'c')
    label(312,215,'ILLUSTRATION    /    50 ms',MINT,8.45)
    for j,(s,v,c) in enumerate([('Blood traveling at 20 mm/s','1,000 µm',PAPER),('LDL diffusion','1.31 µm',GOLD),('HDL diffusion','1.95 µm',MINT)]):
        y=247+37*j
        text(312,y,s,10.65,'S',PAPER,cs=-.11,limit=150)
        text(551,y,v,13.15,'LB',c,'r',cs=-.12)
        if j<2:rule(y+13,312,551,'#315058')
    text(312,349,'Diffusion values show 1D RMS displacement.',9.1,'R','#B0CECA',cs=-.04)
    para(42,393,528,'The Stokes-Einstein estimate treats each carrier as a sphere in plasma at 310 K and viscosity 1.2 mPa s. Brownian displacement is random. Bulk flow is directed. The size of that gap illustrates the motion challenge. It cannot predict clinical error.',11.25,14.8,upto=433)
    text(42,460,'D = kT / (3πηd)       RMS = √(2Dt)       S(b) / S(0) = exp(-bD)',13.15,'L',TEAL,cs=.02)
    rule(481)
    pair(508,'Cancel steady motion','Encode across the vein on two axes. An ideal four-lobe effective gradient with signs +, -, -, + cancels constant velocity. At the same diffusion weighting b, compare 32 ms and 40 ms waveforms with matched echo times. Disagreement flags acceleration, shear or restricted motion.',
         'Can it fit in 90 seconds?','Try five b values on two axes at two timings, twice. That is 40 tag/control pairs, or 80 acquisitions at 1.125 s each. A 3 mm vein and 4 mm read band hold 28 microliters of blood, about 16 of plasma at 45% hematocrit. Can we detect the lipids in time?',645,11.35,14.8)
    rule(656)
    para(42,679,528,'At b = 38,000 s/mm², ideal 8 ms lobes require 0.88 T/m. A 50 ms echo with a 63 ms decay proxy leaves only 26% after transit and echo losses combined. Both relaxation constants are from serum fatty-acid methyl signals. In vivo cholesterol could behave differently. [3]',10.85,14.3,fn='L',clr=GREY,upto=730)
    footer()

def fourth():
    start(4,'04     /     ESTIMATION','A good fit can','still be wrong')
    para(42,135,528,'Cholesterol is the same molecule in both carriers. Diffusion gives a clue about particle size. Drift would need a second, independent signature of how much cholesterol each class carries.',12.4,16.4,upto=174)
    # B values are exact. Native vector chart with directly labelled curves.
    label(42,202,'IDEAL SIGNAL REMAINING',TEAL,8.75)
    x0,y0,x1,y1=69,340,302,224
    ax=lambda b:x0+(x1-x0)*b/58000
    ay=lambda v:y0-(y0-y1)*v
    for i in [0,.5,1]:
        y=ay(i);rule(y,x0,x1)
        text(62,y+3,f'{round(i*100)}%',8.1,'MR',GREY,'r')
    for b,v in [(0,'0'),(24000,'24k'),(38000,'38k'),(58000,'58k')]:
        text(ax(b),y0+14,v,8.5,'MR',GREY,'c')
    path([(ax(38000),y1),(ax(38000),y0)],LIGHT,.8,True)
    for j,(n,color) in enumerate([('LDL',ORANGE),('HDL',TEAL),('Other',BLUE)]):
        D=NUM['diffusion_only']['D_m2_s'][j]*1e6
        pts=[(ax(b),ay(exp(-b*D))) for b in range(0,58001,200)]
        path(pts,color,2.1,j==2)
        for b in [0,12000,24000,38000,58000]:dot(ax(b),ay(exp(-b*D)),2.4,color)
        text(310,pts[-1][1]+3,n,8.7,'B',color)
    text(182,374,'Diffusion weighting b (s/mm²)',9.35,'L',GREY,'c')
    section(356,214,'Where to listen',215)
    para(356,238,214,'In a two-size model, the signal gap peaks near b = 38,200. About 52% of the LDL signal and 24% of HDL remain before relaxation. A third class of larger particles retains 75%.',11.55,15.55,upto=323)
    para(356,340,214,'These are calculations for spheres of 22, 10 and 50 nm. They are independent of any clinical test results.',10.5,13.8,clr=GREY,upto=372)
    rule(392)
    pair(419,'What breaks the estimate','Across the five b values above, adding the third class takes the matrix condition number from 7.4 to 75. With equal independent input noise of one unit per reading, a least-squares fit amplifies that noise to 22.3 units in LDL and 10.9 in HDL.',
         'A deliberately misleading fit','Give sample A on page 5 a true LDL diameter of 20 nm. Fit it assuming 22 nm. The curve misses the input by just 0.018% in relative norm, yet HDL-C shifts from 40 to 46.4 mg/dL. Even noiseless data can hide a large error.',546,11.55,15.15)
    rule(558)
    section(42,586,'What the extra measurement must supply',527)
    para(42,610,528,'Jointly fit the cholesterol C-18 methyl region (0.62 to 0.78 ppm), fatty-acid and choline resonances across diffusion weights. Calibrate against fraction-specific cholesterol mass, including esterified cholesterol. Explicitly model triglycerides, VLDL, IDL, Lp(a), red cell membranes and tissue leakage. [2, 3]',11.5,15.05,upto=666)
    para(42,677,528,'Use a sealed signal reference and a separate estimate of plasma volume. Assuming a hematocrit of 45% when it is 40% creates a 9.1% scale error. Test the stability of the fit across plausible sizes, temperature and signal visibility. Withhold both values if multiple splits fit the same data.',11.5,15.05,upto=728)
    footer()
def fifth():
    start(5,'05     /     VALIDATION','What would count','as proof?')
    para(42,135,528,'The test has to follow the split even when the total stays fixed. Start with blinded samples under controlled flow. A failure here rules out a clinical claim regardless of how well the algorithm predicts population averages.',12.4,16.4,upto=172)
    label(42,211,'TWO INVENTED SAMPLES    /    SAME TOTAL CHOLESTEROL',TEAL,8.8)
    for j,(n,c) in enumerate([('LDL-C',GOLD),('HDL-C',MINT),('Other',RULE)]):
        x=[82,223,356][j];dot(x,235,4.2,c)
        text(x+10,238.5,n,10.7,'S',GREY)
    text(569,238.5,'Total (mg/dL)',10.2,'S',GREY,'r')
    for i,vs in enumerate([(130,40,20),(100,70,20)]):
        y=252+44*i;x=77
        text(44,y+23,'AB'[i],17.5,'B',INK)
        for v,c in zip(vs,[GOLD,MINT,RULE]):
            w=v*2.22;rect(x,y,w-1.2,33,c)
            text(x+w/2,y+22,str(v),13.1,'LB',INK,'c');x+=w
        text(566,y+23,'190',16.7,'B',INK,'r')
    para(42,351,528,'At b = 38,000 the two idealized signals differ by only 8.48 units on a 190-unit scale, even before relaxation. The model holds visibility and all other particles constant. It establishes no detection limit.',10.7,14.25,clr=GREY,upto=376)
    rule(389)
    for y,n,h,v,stop in [
        (416,'01','Bench test','Blind the labels and vary flow, tissue depth, size distributions, cholesterol per particle, triglycerides, temperature and hematocrit independently. Test a no-flow control, reverse the tag and run the time limit. Stop if the sign or size of the shift depends on nuisance factors.',476),
        (499,'02','Human safety','Before volunteers, establish field containment, implant screening, electrical safety, RF heating, gradient nerve stimulation, acoustics, emergency release and regulatory and ethics approval. Validate in a supervised setting first.',564),
        (581,'03','Lab comparison','Freeze the algorithm and thresholds. At independent sites, pair each scan with a routine clinical assay and traceable reference measurements for LDL-C and HDL-C from the same visit. Include dyslipidemia, different vein depths, medications and repeat visits. [4, 5]',652)]:
        label(42,y,n,TEAL,9.3);text(66,y,h,13.6,'B',INK,cs=-.23)
        para(190,y,380,v,11.1,14.2,upto=stop)
    rule(661)
    para(42,685,528,'For each analyte, require simultaneous one-sided 95% upper confidence bounds at or below zero for the device minus lab differences in mean and 95th-percentile absolute error versus reference, and repeatability SD. Predefine power, trend accuracy and a maximum failure rate. Count every attempt.',11.25,14.4,fn='S',clr=TEAL,upto=732)
    footer()
def sixth():
    start(6,'06     /     BOUNDARIES & SOURCES','What the phone','would show')
    picture('Monitor',42,127,157)
    section(224,146,'Two results, or a reason to retry',346)
    para(224,168,346,'Save dated LDL-C and HDL-C estimates in mg/dL with uncertainty and quality status. Keep rejected scans out of the trend. The film uses six invented monthly pairs. The app prototype uses the same example and only shares on request.',11.5,15.05,upto=236)
    section(224,259,'Why ApoB is withheld',346)
    para(224,282,346,'ApoB tracks the number of atherogenic particles. The amount of cholesterol per particle varies. An ApoB result would require a separate particle model covering the relevant classes, calibrated and tested against a standardized immunoassay. [6]',11.5,15.05,upto=350)
    label(224,374,'RESEARCH CONCEPT    /    SIMULATED DATA',ORANGE,8.1)
    rule(395)
    section(42,420,'What is established',520)
    para(42,443,528,'Venous spin tagging has isolated blood water for oxygenation studies. Liposcale used diffusion NMR on plasma at 14.1 T. Cholesterol visibility differs by carrier and temperature. Bench NMR research does not establish performance through a forearm. The proposed combination has no clinical validation or verified patent novelty. [1-3, 7]',11.35,14.4,upto=497)
    label(42,520,'SELECTED SOURCES    /    CLICK A ROW TO OPEN',TEAL,8.3)
    refs=[
        ('Lu & Ge, 2008','TRUST MRI and venous oxygenation','10.1002/mrm.21627'),
        ('Mallol et al., 2015','Liposcale in plasma','10.1194/jlr.D050120'),
        ('Baumstark et al., 2019','Lipid visibility, tables 3 and 5','10.1194/jlr.M092643'),
        ('Miller et al., 2010','Direct assays and reference methods','10.1373/clinchem.2009.142810'),
        ('CDC, 2024','CVD Reference Laboratory','https://www.cdc.gov/clinical-standardization-programs/php/cvd/cvd-reference-laboratory.html'),
        ('Soffer et al., 2024','National Lipid Association consensus','10.1016/j.jacl.2024.08.013'),
        ('Hill et al., 2026','Benchtop detection limits','10.1002/nbm.70215')]
    for j,(author,what,url) in enumerate(refs):
        y=543+21.7*j;rule(y-14,color='#D8E3DE',width=.5)
        label(42,y,f'[{j+1}]',GREY,8.3)
        text(65,y,author,9.55,'B',INK,cs=-.1,limit=112);text(183,y,what,9.65,'R',BODY,cs=-.11,limit=184)
        ident=url if url.startswith('10.') else 'cdc.gov  /  CVD reference methods'
        text(570,y,ident,8.6,'MR',TEAL,'r',cs=-.12)
        C.linkURL('https://doi.org/'+url if url.startswith('10.') else url,(42,H-y-5,570,H-y+13),relative=0,thickness=0)
    rule(687)
    para(42,705,528,'The editable kit includes the calculation script, inputs, model outputs and references. Estimates are thought experiments. No measurements in this project can guide care.',10.2,13.3,fn='S',clr=GREY,upto=735)
    footer()
if __name__=='__main__':
    first();second();third();fourth();fifth();sixth();C.save()
