"""Motion graphics primitives. All paths, lettering and texture coordinates remain editable."""
from geometry import *
import skia, cv2
from functools import lru_cache
import math
BG='#071921';INK='#102d31';TEXT='#f7fbf4';MINT='#82f3da';GOLD='#ffc46e';PALE='#B1CBCE';GRAY='#486265';STONE='#e1e4da';CORAL='#ff9779'
WIDTH=1080;HEIGHT=1350
FACES={**{str(i):'InstrumentSans-'+str(i)+'.ttf' for i in (400,500,600,700)},'m':'IBMPlexMono-Medium.ttf','mr':'IBMPlexMono-Regular.ttf','i':'InstrumentSerif-Italic.ttf','r':'InstrumentSerif-Regular.ttf',**{'g'+str(i):'Manrope-'+str(i)+'.ttf' for i in (400,500,600,700,800)}}
def bound(t):return max(0,min(1,t))
def ramp(t,a=0,b=1):return bound((t-a)/(b-a))
def smooth(t,a=0,b=1):
    q=ramp(t,a,b);return q*q*(3-2*q)
def ease(t,a=0,b=1):
    q=ramp(t,a,b);return q*q*q*(10-15*q+6*q*q)
def out(t,a=0,b=1):return 1-(1-ramp(t,a,b))**3.5
def interp(t,a,b):return a+(b-a)*t
def track(t,times,vs):return float(np.interp(t,times,vs))
def col(hexcode,alpha=1):
    if isinstance(hexcode,int):return hexcode
    return (round(255*bound(alpha))<<24)|int(hexcode.lstrip('#'),16)
@lru_cache(None)
def face(f):
    return skia.FontMgr.RefDefault().makeFromFile(str(ROOT/'fonts'/FACES[str(f)]))
@lru_cache(400)
def font(size,style='500'):
    f=skia.Font(face(style),size);f.setSubpixel(True);f.setHinting(skia.FontHinting.kNone);f.setEdging(skia.Font.Edging.kAntiAlias);f.setLinearMetrics(True)
    return f
def paint(clr=TEXT,op=1,width=0,blur=0):
    p=skia.Paint(AntiAlias=True,Color=col(clr,op))
    if width:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join);p.setStrokeWidth(width)
    if blur:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.BlurStyle.kNormal_BlurStyle,blur))
    return p
def measure(text,size,f=500,kern=0):
    return font(size,str(f)).measureText(text)+max(0,len(text)-1)*kern
def pathpoly(pts,closed=False):
    return skia.Path.Polygon([tuple(x) for x in pts],isClosed=closed)
class Draw:
    def __init__(self,w,h,logicalw=WIDTH,logicalh=HEIGHT,src=None,color=None):
        self.w=w;self.h=h;self.sx=w/logicalw;self.sy=h/logicalh
        self.rgba=np.empty((h,w,4),'uint8')
        if src is None:self.rgba.fill(0)
        else:
            self.rgba[:,:,:3]=src;self.rgba[:,:,3]=255
        info=skia.ImageInfo.Make(w,h,skia.ColorType.kRGBA_8888_ColorType,skia.AlphaType.kPremul_AlphaType)
        self.surface=skia.Surface.MakeRasterDirect(info,self.rgba)
        self.c=self.surface.getCanvas();self.c.scale(self.sx,self.sy)
        if color:self.c.clear(col(color))
    def pixels(self):
        self.c.flush();return np.ascontiguousarray(self.rgba[:,:,:3])
    def text(self,s,x,y,size,style=500,color=TEXT,align='l',op=1,kern=None,shadow=0):
        if op<.004:return 0
        sty=str(style)
        if kern is None:kern=size*(-.038 if sty.isnumeric() or sty.startswith('g') else (-.011 if sty in ('i','r') else 0))
        f=font(size,sty)
        dis=measure(s,size,sty,kern)
        if align=='c':x-=dis*.5
        if align=='r':x-=dis
        p=paint(color,op)
        if not kern:
            blob=skia.TextBlob.MakeFromText(s,f)
        else:
            ids=f.textToGlyphs(s);adv=f.getWidths(ids)
            builder=skia.TextBlobBuilder()
            b=np.cumsum(np.r_[0,adv[:-1]])+np.arange(len(adv))*kern
            builder.allocRunPosH(f,ids,b.tolist(),0)
            blob=builder.make()
        if not blob:return 0
        if shadow:self.c.drawTextBlob(blob,x,y+shadow*.22,paint('#03090b',.82*op,blur=shadow))
        self.c.drawTextBlob(blob,x,y,p);return dis
    def line(self,p1,p2,color=TEXT,width=2,op=1,blur=0):
        if op>.003:self.c.drawLine(*p1,*p2,paint(color,op,width,blur))
    def rect(self,x,y,w,h,r=0,color=TEXT,op=1,stroke=0,blur=0):
        if op>.003:self.c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,paint(color,op,stroke,blur))
    def circle(self,x,y,r,color=TEXT,op=1,stroke=0,blur=0):
        if op>.003 and r>.001:self.c.drawCircle(float(x),float(y),float(r),paint(color,op,stroke,blur))
    def ellipse(self,x,y,w,h,color=TEXT,op=1,stroke=0,blur=0):
        if op>.003 and min(w,h)>.001:self.c.drawOval(skia.Rect.MakeXYWH(x-w*.5,y-h*.5,w,h),paint(color,op,stroke,blur))
    def poly(self,p,c=TEXT,w=1.5,op=1,fill=False,blur=0):
        if op>.003 and len(p)>1:self.c.drawPath(pathpoly(p,fill),paint(c,op,0 if fill else w,blur))
    def linepath(self,p,c=TEXT,w=2,op=1,portion=1):
        p=np.array(p);n=len(p)
        if n<2 or portion<=.0001:return
        l=np.cumsum(np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1)])
        l=l/l[-1]
        if portion>=1:self.poly(p,c,w,op);return
        i=np.searchsorted(l,portion)
        q=p[i-1]+(p[i]-p[i-1])*(portion-l[i-1])/(l[i]-l[i-1])
        self.poly([*p[:i],q],c,w,op)
    def gradient(self,x1,y1,x2,y2,clrs,alphas=None,rect=(0,0,WIDTH,HEIGHT),poses=None):
        if alphas is None:alphas=[1]*len(clrs)
        shader=skia.GradientShader.MakeLinear([(x1,y1),(x2,y2)],[col(c,a) for c,a in zip(clrs,alphas)],poses)
        p=skia.Paint(Shader=shader);self.c.drawRect(skia.Rect.MakeXYWH(*rect),p)
    def radial(self,x,y,r,color,op,extra=None):
        stops=[col(color,op),col(color,.45*op),col(color,0)] if extra is None else extra
        sh=skia.GradientShader.MakeRadial((x,y),r,stops,[0.,.45,1.])
        self.c.drawRect(skia.Rect.MakeXYWH(x-r,y-r,2*r,2*r),skia.Paint(Shader=sh))
    def logo(self,x,y,r,c=INK,op=1):
        # Three nested oblique ellipses, a visual echo of the gradient insert.
        self.c.save();self.c.translate(x,y);self.c.rotate(-32)
        for i in range(3):self.ellipse((i-1)*r*.40,0,r*1.04,r*1.72,c,op,stroke=r*.114)
        self.c.restore()
    def credit(self,x,y,s,op=1,clr=PALE,align='l',size=22):
        self.text(s,x,y,size,'m',clr,align,op,kern=1.35)
    def share(self,x,y,size,color=INK,op=1):
        w=size*.062
        self.line((x,y-.49*size),(x,y+.09*size),color,w,op)
        self.poly([(x-.18*size,y-.31*size),(x,y-.5*size),(x+.18*size,y-.31*size)],color,w,op)
        self.poly([(x-.19*size,y-.12*size),(x-.34*size,y-.12*size),(x-.34*size,y+.4*size),(x+.34*size,y+.4*size),(x+.34*size,y-.12*size),(x+.19*size,y-.12*size)],color,w,op)
    def arrow(self,x,y,w,clr,op=1):
        self.line((x-w*.6,y),(x+w*.4,y),clr,.085*w,op)
        self.poly([(x+w*.07,y-.32*w),(x+w*.4,y),(x+w*.07,y+.32*w)],clr,.085*w,op)
    def img(self,rgb,x,y,w,h,op=1):
        img=skia.Image.fromarray(np.ascontiguousarray(rgb),colorType=skia.ColorType.kRGB_888x_ColorType if rgb.shape[-1]==4 else skia.ColorType.kRGB_888x_ColorType)
        self.c.drawImageRect(img,skia.Rect.MakeXYWH(x,y,w,h),skia.SamplingOptions(skia.FilterMode.kLinear),paint(TEXT,op))
if __name__=='__main__':
    from studio import save
    d=Draw(864,1080,color=BG);d.radial(550,800,740,'#315964',.7)
    d.logo(117,121,43,MINT);d.text('Drift',184,152,90,'g700',TEXT)
    d.text('Cholesterol',71,349,138,500,TEXT)
    d.text('without a needle?',81,498,145,'i',MINT)
    d.linepath([(80,903),(900,819),(1010,821)],TEXT,3,1,.6)
    d.credit(75,956,'RESEARCH CONCEPT')
    save(str(ROOT/'work'/'previews')+'/arttyp.png',d.pixels())

