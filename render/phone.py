"""Phone chassis and animated UI. A scripted prototype with invented demo values only."""
from geometry import *
from illustration import *
from scipy.interpolate import PchipInterpolator
from studio import save
def phone():
    b=Build('Phone')
    b.material('Edge · dark titanium','#727e7e',.84,.19)
    b.material('Button · silver','#98a0a1',.85,.28)
    b.material('Glass · ceramic','#061316',.34,.10,0,3)
    b.material('Display · live','#ffffff',0,.22,1,6)
    b.material('Sensor · deep blue','#092542',.28,.14)
    b.material('Screen · surround','#020609',.02,.4)
    b.material('Antenna · overmold','#2c3a3d',.18,.47)
    b.group='01   •   Phone body'
    b.block('Chassis','Edge · dark titanium',(0,0,0),(76.8,157.8,8.8),12.6,1.75,26,8,steps=3)
    b.block('Back shell','Glass · ceramic',(0,0,-3.85),(75.4,156.4,1.62),12.45,.73,24,8)
    b.block('Gasket','Screen · surround',(0,0,3.69),(76,157,1.44),12.4,.68,24,6)
    b.block('Screen glass','Glass · ceramic',(0,0,4.35),(74.9,155.9,1.03),11.8,.5,24,6,steps=5)
    b.block('Inner bezel','Screen · surround',(0,0,4.85),(73.22,154.22,.12),10.9,.04,24,3)
    for lr,y,h in ((-1,36,9),(-1,15,13),(-1,-3,13),(1,16,23)):
        b.block('Side button','Button · silver',(lr*38.63,y,.08),(2.85,h,1.04),1.411,.46,14,8,(0,90,0))
    for sg in (-1,1):
        for y in [-55.8,55.8]:
            b.block('RF break','Antenna · overmold',(sg*38.375,y,0),(5.95,1.4,.098),.52,.035,12,6,(0,90,0))
    b.group='02   •   Screen'
    b.block('Live UI','Display · live',(0,0,4.93),(71.72,152.72,.09),10.4,.04,30,3,uv=True)
    b.block('Camera aperture','Screen · surround',(0,70.4,5),(17.8,4.68,.21),2.33,.102,20,3)
    b.sphere('Camera bevel','Glass · ceramic',(5.88,70.4,5.1),(1.61,1.61,.13),30,14)
    b.sphere('Selfie cam','Sensor · deep blue',(5.88,70.4,5.22),(1.11,1.11,.05),28,10)
    b.block('Home · indicator','Screen · surround',(0,-73.56,5.01),(23.76,.86,.12),.423,.05,12,3)
    return b
paper='#f0f2ed';dark='#122E33';dim='#587174';teal='#006f6c';orange='#bf5816';faint='#caddd7'
days=['Jan','Feb','Mar','Apr','May','Jun']
ldls=[138,132,136,121,119,112];hdls=[48,51,49,54,56,58]
def screen(t,scale=2):
    d=Draw(round(390*scale),round(830*scale),390,830,color=paper)
    d.gradient(0,0,0,390,['#dcede5',paper],rect=(0,0,390,830))
    d.text('9:41',40,38,15,600,dark)
    for j in range(4):d.rect(296+j*4.15,36-j*2.8,2.7,3+j*2.8,1,dark)
    d.rect(320,27,24,11,3.3,dark,.85,1.3);d.rect(322,29,18.7,7,1.6,dark);d.rect(345.5,30.5,1.5,4,.7,dark,.7)
    d.logo(42,88,16,dark);d.text('Drift',65,97,27,'g800',dark,kern=-1.34)
    d.rect(223,74,141,29,14.5,'#c3dcd4');d.text('SIMULATED DATA',293.5,93.3,12.9,'m',dark,'c',kern=.46)
    d.text('Your cholesterol',25,167,40,500,dark,kern=-1.86)
    d.text('6 months',25,203,17,500,dim,kern=-.28)
    d.text('January – June',365,203,17,500,dim,align='r',kern=-.28)
    d.rect(20,228,350,382,28,'#ffffff')
    # Numeric tiles with separately labelled cholesterol-mass units
    d.line((196,254),(196,349),faint,1.2)
    for j,(xx,label,value,clr) in enumerate([(42,'LDL-C',112,orange),(217,'HDL-C',58,teal)]):
        d.circle(xx+5,268,5.5,clr);d.text(label,xx+19,276,22,600,dark,kern=-.34)
        width=d.text(str(value),xx,334,49,600,dark,kern=-2.5)
        d.text('mg/dL',xx+width+6,333,15,500,dim,kern=-.28)
    x0=78;x1=340;v0=553;v1=379;v=(v0-v1)/140
    XX=np.linspace(x0,x1,6)
    for n in (20,60,100,140):
        y=v0-(n-20)*v
        d.line((x0-2,y),(x1,y),faint,1)
        d.text(str(n),65,y+4.5,13.2,'mr',dim,align='r')
    for xp,s in zip(XX,days):d.text(s,xp,580,13.6,500,dim,align='c',kern=-.1)
    for j,(values,clr) in enumerate([(ldls,orange),(hdls,teal)]):
        a=out(t,.05+j*.16,2.12+j*.16)
        yy=v0-(np.array(values)-20)*v
        r=PchipInterpolator(XX,yy);x=np.linspace(x0,x1,156);y=r(x)
        d.linepath(np.stack([x,y],1),clr,3.2,1,a)
        for i,(xp,yp) in enumerate(zip(XX,yy)):
            f=smooth(a,i*.2-.012,i*.2+.025 if i<5 else 1)
            if i==5:d.circle(xp,yp,10.5,clr,.16*f)
            d.circle(xp,yp,(4.8 if i==5 else 3.55)*f,clr)
    d.circle(44,653,15,'#c2e3d6')
    d.poly([(38,653),(42,657),(50,648)],teal,2.4)
    d.text('Saved on this phone',70,659,19.5,500,dark,kern=-.48)
    d.text('Today',359,659,16,500,dim,align='r',kern=-.1)
    pp=max(0,1-abs(t-3.14)/.19)
    d.rect(22+pp*4,702+pp*2,346-pp*8,69-pp*4,34,dark)
    d.share(92,738,24,MINT)
    d.text('Share with doctor',119,745,21,600,TEXT,kern=-.52)
    d.text('Illustration only',195,797,12.7,500,dim,align='c',kern=.16)
    k=smooth(t,3.18,3.64)
    if k>0:
        d.rect(0,0,390,830,0,'#122d32',.28*k)
        d.c.save();d.c.translate(0,(1-k)*346)
        d.rect(5,475,380,374,34,'#fcfdfa')
        d.rect(169,490,52,4.5,3,'#b9c8c5')
        d.text('Share a report',32,550,29,600,dark,kern=-1.23)
        d.text('January – June   ·   LDL-C and HDL-C',32,587,17,500,dim,kern=-.35)
        d.rect(28,614,334,55,16,'#e3f0e8')
        d.text('Review before sharing',195,648,18.3,500,teal,'c',kern=-.39)
        d.rect(27,689,336,57,28,dark);d.text('Preview PDF',195,724,19.7,600,TEXT,'c',kern=-.43)
        d.text('Cancel',195,781,17,600,dim,'c',kern=-.32)
        d.c.restore()
    return d.pixels()
def tex(st,t,scale=2):
    # Convert to linear once, preserving antialiasing.
    px=screen(t,scale);lut=lin(np.arange(256)/255.).astype('f')
    st.texture(0,lut[px])
if __name__=='__main__':
    from studio import *
    phone().save()
    st=optics.Studio(4);k=addmodel(st,'Phone',ray=50,radius=6)
    for i,t in enumerate([.37,2.85,4.1]):
        px=screen(t,3)
        save(ROOT/'app'/('Screen-'+str(i+1)+'.png'),px)
        tex(st,t,3);arrange(st,[(k,mtx(angles=(88,0,0)))])
        info=sceneopts(cam=(82-35*i,-418,16),at=(0,0,-4),width=129,light=.32,shadow=0,top='#a5cbc5',bottom='#e9ece5')
        img,d=st.frame(730,914,info,4)
        save(str(ROOT/'work'/'previews')+'/phone'+str(i)+'.png',img)

