import cairocffi as cairo, math, random, functools
PI=math.pi; W,H=1080,1920
def hx(s,a=None):
    s=s.lstrip('#'); r=tuple(int(s[i:i+2],16)/255 for i in(0,2,4)); return r if a is None else r+(a,)
def mix(a,b,t):
    a=hx(a) if isinstance(a,str) else a; b=hx(b) if isinstance(b,str) else b
    return tuple(a[i]*(1-t)+b[i]*t for i in range(3))
def C(v): return hx(v) if isinstance(v,str) else v
def cl(x,a=0,b=1): return max(a,min(b,x))
def ease(p): p=cl(p); return p*p*(3-2*p)
def out(p): p=cl(p); return 1-(1-p)**3
def back(p):
    p=cl(p); s=1.7; p-=1; return p*p*((s+1)*p+s)+1
def pr(t,a,d=.4): return cl((t-a)/d)
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path(); c.arc(x+w-r,y+r,r,-PI/2,0); c.arc(x+w-r,y+h-r,r,0,PI/2); c.arc(x+r,y+h-r,r,PI/2,PI); c.arc(x+r,y+r,r,PI,PI*1.5); c.close_path()
def el(c,x,y,rx,ry):
    c.save(); c.translate(x,y); c.scale(max(rx,.01),max(ry,.01)); c.new_sub_path(); c.arc(0,0,1,0,2*PI); c.close_path(); c.restore()
def f(c,col,a=1,st=None,lw=4):
    col=C(col); c.set_source_rgba(*col[:3],a)
    if st is None: c.fill()
    else: c.fill_preserve(); c.set_source_rgba(*C(st)[:3],a); c.set_line_width(lw); c.stroke()
def S(c,col,lw,a=1): c.set_line_cap(1); c.set_line_join(1); c.set_source_rgba(*C(col)[:3],a); c.set_line_width(lw); c.stroke()
def pl(c,p,close=True):
    c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]
    if close: c.close_path()
def glow(c,x,y,r,col,a):
    g=cairo.RadialGradient(x,y,0,x,y,r); col=C(col)
    for k,v in((0,1),(.25,.62),(.5,.28),(.75,.08),(1,0)): g.add_color_stop_rgba(k,*col,a*v)
    c.save(); c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill(); c.restore()
def grad(c,x,y,w,h,stops):
    g=cairo.LinearGradient(0,y,0,y+h)
    for k,v in stops: g.add_color_stop_rgb(k,*C(v))
    c.rectangle(x,y,w,h); c.set_source(g); c.fill()
def T(c,s,x,y,size,col,an='c',a=1,font='Poppins',stroke=None,sw=8):
    c.select_font_face(font,0,1); c.set_font_size(size); e=c.text_extents(s); adv=e[4]
    x0=x-adv/2 if an=='c' else x-adv if an=='r' else x
    c.new_path(); c.move_to(x0,y)
    if stroke: c.text_path(s); S(c,stroke,sw,a); c.new_path(); c.move_to(x0,y)
    c.set_source_rgba(*C(col)[:3],a); c.show_text(s); c.new_path(); return adv
def TW(c,s,size,font='Poppins'):
    c.select_font_face(font,0,1); c.set_font_size(size); return c.text_extents(s)[4]

HENRI=dict(skin='#F0B07E',hair='#231F22',shirt='#5F6F38',pants='#5A3A2B',shoe='#F4F1EC',beard=True,style='henri')
TEMAN=dict(skin='#E3AE82',hair='#2A2228',shirt='#B9694A',pants='#3F4458',shoe='#D9D2C6',beard=False,style='peci')
PEGAWAI=dict(skin='#F6C79C',hair='#3B2418',shirt='#F3F1EA',pants='#34405E',shoe='#3A3434',beard=False,style='pegawai',polos=True,dasi='#2F8F9D')
BOS=dict(skin='#DDA078',hair='#A9A9B0',shirt='#7A2F40',pants='#2B2A36',shoe='#2A2224',beard=False,style='bos',polos=True,dasi='#E0A93B',jas=True)
def lg(c,x0,y0,x1,y1,*st):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for k,col,a in st: g.add_color_stop_rgba(k,*C(col),a)
    c.set_source(g); c.paint()
def head(c,P,t,emo='netral',talk=0,look=(0,0),blink=True,screen=0):
    sk=C(P['skin']); ed=mix(sk,'#7a3416',.55); dk=mix(sk,'#b5562a',.45); hr=C(P['hair']); lx,ly=look[0]*7,look[1]*6
    for sx in(-1,1):
        el(c,sx*110,26,20,31); f(c,mix(sk,'#c4622f',.16),1,ed,3); c.move_to(sx*114,10); c.curve_to(sx*104,14,sx*104,34,sx*113,42); S(c,dk,5,.8)
    def face():
        c.new_path(); c.move_to(-106,-20); c.curve_to(-108,-150,108,-150,106,-20); c.curve_to(110,40,104,82,66,108); c.curve_to(34,130,-34,130,-66,108); c.curve_to(-104,82,-110,40,-106,-20); c.close_path()
    face(); f(c,sk,1,ed,3.2)
    c.save(); face(); c.clip(); lg(c,-110,-60,120,110,(0,'#FFE0B8',.42),(.45,'#FFE0B8',0),(.6,'#A8481C',0),(1,'#A8481C',.36)); glow(c,-10,-52,95,'#FFE9CC',.38)
    glow(c,-60,50,48,'#EE6E4A',.34); glow(c,60,50,48,'#EE6E4A',.34)
    if P['beard']:
        glow(c,lx*.5,100,74,hr,.30)
        c.move_to(-50,84); c.curve_to(-40,97,-20,92,0,94); c.curve_to(20,92,40,97,50,84); c.curve_to(50,142,-50,142,-50,84); c.close_path(); f(c,hr,.94)
        rr(c,-5,86,10,12,5); f(c,hr,.7)
    if screen: glow(c,0,150,170,'#8FC4FF',.34*screen)
    c.restore()
    bl=blink and (t%3.7)<.13
    for sx in(-1,1):
        x=sx*43+lx; y=12+ly
        if bl or emo in('tutup','tenang'): c.new_sub_path(); c.arc(x,y-8,17,PI*.17,PI*.83); S(c,'#2A1814',6)
        elif emo=='senang': c.new_sub_path(); c.arc(x,y+12,19,PI*1.17,PI*1.83); S(c,'#2A1814',6.5)
        else:
            big=1.25 if emo=='kaget' else 1; el(c,x,y,19,12.5*big); f(c,'#FFFDF9'); c.save(); el(c,x,y,19,12.5*big); c.clip(); el(c,x+lx*.6,y+ly*.7,11.5,12.5); f(c,'#2B1710'); c.restore(); el(c,x+lx*.6+3.5,y+ly*.7-5,3.6,3.6); f(c,'#ffffff')
            if emo in('sedih','lelah'): c.save(); el(c,x,y,21,15); c.clip(); c.rectangle(x-22,y-22,44,17); f(c,mix(sk,'#c4622f',.12)); c.restore()
            lid=-3 if emo in('sedih','lelah') else -11*big; tl=sx*3 if emo=='sedih' else 0
            c.move_to(x-20,y-1-tl); c.curve_to(x-10,y+lid-4,x+10,y+lid-4,x+20,y-1+tl); S(c,'#2A1814',5)
            if emo in('lelah','sedih'): c.new_sub_path(); c.arc(x,y+6,18,PI*.22,PI*.78); S(c,dk,3,.6)
        inn,ou={'sedih':(-13,3),'lelah':(-7,2),'kaget':(-14,-12),'senang':(-6,-4)}.get(emo,(-2,-1)); by=-20+ly
        c.move_to(sx*21+lx,by+inn+5); c.curve_to(sx*36+lx,by+inn-8,sx*54+lx,by+ou-9,sx*70+lx,by+ou+6); c.curve_to(sx*54+lx,by+ou+1,sx*38+lx,by+inn+5,sx*23+lx,by+inn+13); c.close_path(); f(c,hr)
    nx=lx*1.3; glow(c,nx,38+ly,24,'#FFE3C2',.55)
    c.move_to(nx-20,42+ly); c.curve_to(nx-25,54+ly,nx-12,56+ly,nx-6,52+ly); c.curve_to(nx-2,57+ly,nx+2,57+ly,nx+6,52+ly); c.curve_to(nx+12,56+ly,nx+25,54+ly,nx+20,42+ly); S(c,dk,4)
    m=74; mc='#8A3B26'
    if talk>.12:
        w=22+5*talk; h=5+17*talk; c.new_path(); c.move_to(lx-w,m); c.curve_to(lx-w*.4,m-3,lx+w*.4,m-3,lx+w,m); c.curve_to(lx+w*.6,m+h*1.3,lx-w*.6,m+h*1.3,lx-w,m); c.close_path(); f(c,'#5A1B1A',1,mc,3.5)
        if talk>.3: rr(c,lx-w*.62,m,w*1.24,5,2); f(c,'#ffffff')
    elif emo=='senang': c.new_path(); c.move_to(lx-32,m-4); c.curve_to(lx-12,m+3,lx+12,m+3,lx+32,m-4); c.curve_to(lx+18,m+21,lx-18,m+21,lx-32,m-4); c.close_path(); f(c,'#ffffff',1,mc,4)
    elif emo in('senyum','tenang'): c.move_to(lx-27,m-3); c.curve_to(lx-12,m+11,lx+12,m+11,lx+27,m-3); S(c,mc,5.5)
    elif emo in('sedih','lelah'): c.move_to(lx-19,m+7); c.curve_to(lx-8,m-3,lx+8,m-3,lx+19,m+7); S(c,mc,5.5)
    elif emo=='kaget': el(c,lx,m+4,10,12); f(c,'#5A1B1A',1,mc,3)
    else: c.move_to(lx-18,m+2); c.line_to(lx+18,m+2); S(c,mc,5.5)
    hi='#5B5458'
    if P['style']=='pegawai':
        for sx in(-1,1):
            c.new_path(); c.move_to(sx*107,14); c.curve_to(sx*113,-20,sx*114,-60,sx*104,-88); c.line_to(sx*80,-84); c.curve_to(sx*94,-58,sx*97,-24,sx*98,4); c.close_path(); f(c,hr)
        c.new_path(); c.move_to(-106,-56); c.curve_to(-118,-120,-78,-160,-20,-160); c.curve_to(50,-168,112,-130,107,-54); c.curve_to(96,-84,82,-98,60,-104); c.curve_to(20,-84,-30,-84,-62,-108); c.curve_to(-80,-94,-96,-80,-106,-56); c.close_path(); f(c,hr)
        c.move_to(-60,-110); c.curve_to(-52,-136,-30,-148,0,-150); S(c,mix(hr,'#ffffff',.25),4,.8); c.move_to(-34,-104); c.curve_to(0,-98,40,-106,66,-128); S(c,mix(hr,'#ffffff',.18),4,.6)
        for sx in(-1,1) if P.get('kacamata',True) else (): rr(c,sx*45+lx*.5-33,-14+ly*.5,66,50,20); f(c,'#DDF1FF',.16,'#23273B',6); c.move_to(sx*78+lx*.5,4+ly*.5); c.line_to(sx*106,0); S(c,'#23273B',6)
        if P.get('kacamata',True): c.move_to(-12+lx*.5,6+ly*.5); c.curve_to(-6+lx*.5,ly*.5,6+lx*.5,ly*.5,12+lx*.5,6+ly*.5); S(c,'#23273B',6)
    elif P['style']=='bos':
        for sx in(-1,1):
            c.new_path(); c.move_to(sx*106,28); c.curve_to(sx*126,0,sx*126,-60,sx*106,-88); c.curve_to(sx*96,-98,sx*86,-92,sx*84,-80); c.curve_to(sx*98,-52,sx*98,-20,sx*98,16); c.close_path(); f(c,hr,1,mix(hr,'#3a3a44',.4),2.5)
            for y in(-60,-34,-8): c.move_to(sx*104,y); c.line_to(sx*114,y+14); S(c,mix(hr,'#ffffff',.45),3.5,.8)
        for x0,b in((-44,-122),(-14,-130),(18,-128)): c.move_to(x0,b+4); c.curve_to(x0+10,b-16,x0+34,b-16,x0+48,b+2); S(c,hr,5,.9)
        el(c,-40,-100,26,9); f(c,'#ffffff',.35)
        for y in(-66,-52): c.move_to(-34+lx*.5,y); c.curve_to(-12+lx*.5,y-6,12+lx*.5,y-6,34+lx*.5,y); S(c,dk,3,.55)
        c.new_path(); c.move_to(lx,58+ly*.6); c.curve_to(lx+18,52+ly*.6,lx+40,60,lx+50,76); c.curve_to(lx+30,76,lx+14,74,lx,69); c.curve_to(lx-14,74,lx-30,76,lx-50,76); c.curve_to(lx-40,60,lx-18,52+ly*.6,lx,58+ly*.6); c.close_path(); f(c,hr,1,mix(hr,'#3a3a44',.45),2.5)
    elif P['style']=='henri':
        for sx in(-1,1):
            c.new_path(); c.move_to(sx*108,24); c.curve_to(sx*124,-10,sx*128,-62,sx*112,-96); c.curve_to(sx*98,-118,sx*78,-112,sx*68,-100); c.curve_to(sx*90,-78,sx*98,-46,sx*99,-14); c.curve_to(sx*100,0,sx*104,14,sx*108,24); c.close_path(); f(c,hr)
            for (x,y,r) in((112,-84,17),(121,-58,14),(119,-32,12)): c.new_sub_path(); c.arc(sx*x,y,r,0,2*PI); f(c,hr)
            c.new_sub_path(); c.arc(sx*126,-76,11,(-PI*.5 if sx>0 else -PI*1.1),(PI*.1 if sx>0 else -PI*.5)); S(c,hr,5)
        c.new_path(); c.move_to(-96,-84); c.curve_to(-92,-128,-62,-158,-18,-160); c.curve_to(34,-170,86,-144,98,-84); c.curve_to(70,-108,40,-106,10,-100); c.curve_to(-24,-112,-62,-108,-96,-84); c.close_path(); f(c,hr)
        for x,y,r in((-66,-126,27),(-26,-146,27),(20,-150,29),(62,-128,29)): c.new_sub_path(); c.arc(x,y,r,0,2*PI); f(c,hr)
        for x,y,r,a0 in((-60,-116,22,3.5),(-20,-128,25,3.6),(26,-128,27,3.7),(66,-112,21,4.0)):
            c.new_sub_path(); c.arc(x,y,r,a0,a0+1.9); S(c,hi,4,.85); c.new_sub_path(); c.arc(x+3,y+4,r*.55,a0,a0+1.8); S(c,hi,3,.5)
    else:
        c.new_path(); c.move_to(-107,16); c.curve_to(-118,-40,-104,-74,-96,-82); c.line_to(96,-82); c.curve_to(104,-74,118,-40,107,16); c.curve_to(100,-20,94,-44,78,-58); c.line_to(-78,-58); c.curve_to(-94,-44,-100,-20,-107,16); c.close_path(); f(c,hr)
        c.new_path(); c.move_to(-106,-66); c.curve_to(-104,-128,-92,-156,-70,-158); c.line_to(70,-158); c.curve_to(92,-156,104,-128,106,-66); c.curve_to(44,-86,-44,-86,-106,-66); c.close_path(); f(c,'#2A2A34',1,'#14141a',3); c.move_to(-88,-136); c.curve_to(-40,-148,20,-148,60,-144); S(c,'#50505f',5,.7)

def phone(c,x,y,rot=0,s=1,back=True,lit=1):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); rr(c,-27,-50,54,100,10); f(c,'#2A2E44',1,'#454a60',3)
    if back: rr(c,-19,-42,16,24,5); f(c,'#3a3f55')
    else: rr(c,-22,-44,44,88,6); f(c,'#9FD0FF',lit)
    c.restore()

def shoe(c,x,y,so):
    c.new_path(); c.move_to(x-46,y-2); c.curve_to(x-50,y-34,x-28,y-46,x,y-46); c.curve_to(x+28,y-46,x+50,y-34,x+46,y-2); c.close_path(); f(c,so,1,'#A79F96',3.5); rr(c,x-47,y-11,94,14,7); f(c,'#ffffff',1,'#B8B0A6',2.5)
    for k in(0,9): c.move_to(x-13,y-36+k); c.line_to(x+13,y-36+k)
    S(c,'#C9C1B8',4)
def person(c,x,y,s,P,t,emo='netral',aL=(10,4),aR=(10,4),legs='stand',talk=0,tilt=0,look=(0,0),ph=None,lean=0,flip=1,screen=0,blink=True,shadow=True,hd=0,prop=None):
    c.save(); c.translate(x,y); 
    if shadow: el(c,0,4,150*s,20*s); f(c,'#05070f',.28)
    c.scale(s*flip,s); br=3*math.sin(t*2.1)
    sh=C(P['shirt']); se=mix(sh,'#10131a',.38); pa=C(P['pants']); pe=mix(pa,'#000000',.35); sk=C(P['skin']); ed=mix(sk,'#3a1c14',.42); so=C(P['shoe'])
    LEG=200; sw=math.sin(t*7.2) if legs=='walk' else 0
    if legs=='sit':
        hipy=-140
        for sx in(-1,1):
            c.move_to(sx*42,hipy); c.line_to(sx*62,hipy+34); c.line_to(sx*60,-24); S(c,pe,86); c.move_to(sx*42,hipy); c.line_to(sx*62,hipy+34); c.line_to(sx*60,-24); S(c,pa,79)
            rr(c,sx*60-44,-62,88,24,9); f(c,mix(pa,'#ffffff',.08),1,pe,3); shoe(c,sx*63,0,so)
    else:
        hipy=-LEG
        for sx in(-1,1):
            lift=max(0,sw*sx)*26; dx=sx*46+(sw*sx*16 if legs=='walk' else 0)
            c.move_to(sx*42,hipy); c.line_to(dx,-28-lift); S(c,pe,88); c.move_to(sx*42,hipy); c.line_to(dx,-28-lift); S(c,pa,81)
            rr(c,dx-45,-64-lift,90,24,9); f(c,mix(pa,'#ffffff',.08),1,pe,3); shoe(c,dx+sx*4,-lift,so)
        br+=abs(sw)*-6
    c.translate(0,hipy); c.rotate(math.radians(lean)); c.translate(0,br)
    # leher + badan
    c.move_to(0,-250); c.line_to(0,-215); S(c,mix(sk,'#5a2a1c',.22),58)
    def body(): c.new_path(); c.move_to(-94,18); c.curve_to(-104,-60,-116,-130,-112,-178); c.curve_to(-104,-216,-60,-226,-34,-232); c.line_to(34,-232); c.curve_to(60,-226,104,-216,112,-178); c.curve_to(116,-130,104,-60,94,18); c.close_path()
    body(); f(c,sh,1,se,4.5)
    c.save(); body(); c.clip()
    if not P.get('polos'):
        for i in range(-110,111,13): c.move_to(i,-240); c.line_to(i*.92,30)
        S(c,mix(sh,'#ffffff',.28),2.2,.38)
    g=cairo.LinearGradient(-110,0,110,0); g.add_color_stop_rgba(0,1,1,1,.10); g.add_color_stop_rgba(.5,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,.20); c.set_source(g); c.paint()
    c.restore()
    rr(c,34,-166,54,56,7); S(c,se,3,.7); pl(c,[(-24,-236),(24,-236),(0,-190)]); f(c,mix(sk,'#5a2a1c',.12))
    c.move_to(0,-190); c.line_to(0,14); S(c,se,3.5)
    for yy in(-150,-100,-50): c.new_sub_path(); c.arc(0,yy,6.5,0,2*PI); f(c,'#87965A',1,se,2.5)
    for sx in(-1,1): pl(c,[(sx*22,-246),(sx*58,-224),(sx*36,-172),(0,-192)]); f(c,mix(sh,'#ffffff',.14),1,se,4)
    if P.get('jas'):
        pl(c,[(-40,-240),(40,-240),(0,-84)]); f(c,'#FBF8F0')
        for sx in(-1,1): pl(c,[(sx*16,-248),(sx*42,-236),(sx*22,-204),(0,-222)]); f(c,'#FFFFFF',1,'#B9B2A8',3)
    if P.get('dasi'):
        td=C(P['dasi']); b=-96 if P.get('jas') else -46
        pl(c,[(-13,-222),(13,-222),(9,-200),(-9,-200)]); f(c,td,1,mix(td,'#10131a',.4),3); pl(c,[(-9,-200),(9,-200),(19,b-18),(0,b),(-19,b-18)]); f(c,td,1,mix(td,'#10131a',.4),3)
    if P.get('jas'):
        for sx in(-1,1): pl(c,[(sx*40,-240),(sx*66,-226),(sx*72,-176),(sx*52,-164),(sx*58,-150),(0,-70)]); f(c,mix(sh,'#ffffff',.10),1,se,4)
    elif P['style']=='pegawai':
        rr(c,40,-150,44,56,6); f(c,'#ffffff',1,'#E2574C',4); el(c,62,-130,9,10); f(c,'#8FA8D0'); c.move_to(50,-108); c.line_to(74,-108); S(c,'#8FA8D0',4)
    # kepala
    c.save(); c.translate(0,-332+hd); c.rotate(math.radians(tilt)); c.scale(1.14,1.14); head(c,P,t,emo,talk,look,blink,screen); c.restore()
    hands={}
    for sx,(a1,a2) in((-1,aL),(1,aR)):
        r1,r2=math.radians(a1),math.radians(a2); X,Y=sx*98,-186
        ex,ey=X+sx*112*math.sin(r1),Y+112*math.cos(r1); hx_,hy=ex+sx*104*math.sin(r2),ey+104*math.cos(r2)
        pj=74 if P.get('jas') else 30; qx,qy=ex+sx*pj*math.sin(r2),ey+pj*math.cos(r2)
        hx_,hy=ex+sx*92*math.sin(r2),ey+92*math.cos(r2); HX,HY=ex+sx*118*math.sin(r2),ey+118*math.cos(r2)
        for col,w in((ed,50),(sk,43)): c.move_to(ex,ey); c.line_to(hx_,hy); S(c,col,w)
        el(c,HX,HY,28,28); f(c,sk,1,ed,3.5); c.move_to(hx_,hy); c.line_to(ex,ey); S(c,sk,42)
        for col,w in((se,72),(sh,63)): c.move_to(X,Y); c.line_to(ex,ey); c.line_to(qx,qy); S(c,col,w)
        c.save(); c.translate(qx,qy); c.rotate(-sx*r2); rr(c,-36,-10,72,26,9); f(c,mix(sh,'#ffffff',.12),1,se,3.5); c.restore()
        c.move_to(X-10,Y+10); c.line_to(ex-10,ey); S(c,mix(sh,'#ffffff',.2),12,.3)
        hands[sx]=(HX,HY)
    if ph:
        X=hands[1] if ph=='R' else hands[-1] if ph=='L' else ((hands[1][0]+hands[-1][0])/2,(hands[1][1]+hands[-1][1])/2)
        phone(c,X[0],X[1]-26,0,1.05)
        for sx in((1,) if ph=='R' else (-1,) if ph=='L' else (-1,1)):
            el(c,hands[sx][0]+(0 if ph!='both' else 0),hands[sx][1]-2,15,13); f(c,sk,1,ed,3)
        if screen: glow(c,X[0],X[1]-60,150,'#8FC4FF',.18*screen)
    if prop: prop(c,hands)
    c.restore()

# ---------- latar dan benda dari Day 1-3 ----------
_c={}
def cached(k,fn):
    if k not in _c:
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); fn(cairo.Context(s)); _c[k]=s
    return _c[k]
def bg(c,k,fn,dx=0,dy=0,a=1): c.set_source_surface(cached(k,fn),dx,dy); c.paint_with_alpha(a)
def stars(c,t,n=70,y1=900,seed=3,a=1):
    r=random.Random(seed)
    for i in range(n):
        x,y,z=r.uniform(0,W),r.uniform(60,y1),r.uniform(1.2,3.6); c.new_sub_path(); c.arc(x,y,z,0,2*PI); f(c,'#FFF4D6',a*(.35+.5*abs(math.sin(t*r.uniform(.6,1.8)+i))))
def city(c,seed,base,col,win,hmin,hmax,a=1):
    r=random.Random(seed); x=-30
    while x<W+30:
        w=r.randint(90,170); h=r.randint(hmin,hmax); c.rectangle(x,base-h,w,h); f(c,col,a)
        for yy in range(int(base-h+26),int(base-30),46):
            for xx in range(int(x+18),int(x+w-24),34):
                if r.random()<.42: c.rectangle(xx,yy,15,22); f(c,win,.75*a if r.random()<.6 else .3*a)
        x+=w+r.randint(-6,10)
def night_street(c):
    grad(c,0,0,W,H,((0,'#0B1030'),(.45,'#26336B'),(.7,'#4A5490'),(1,'#232A50')))
    glow(c,540,1150,700,'#7C86D8',.35); city(c,5,1290,'#1A2250','#8FB4FF',330,680); city(c,9,1300,'#121840','#FFD27A',160,430)
    grad(c,0,1290,W,130,((0,'#39427A'),(1,'#2C3464'))); grad(c,0,1420,W,500,((0,'#1B2146'),(1,'#0E1229')))
    for i in range(0,W,180): c.move_to(i,1290); c.line_to(i-40,1420); S(c,'#232A55',4)
    c.rectangle(0,1414,W,8); f(c,'#525C9C')
    for i in range(-40,W,260): rr(c,i,1660,150,14,6); f(c,'#6C76B4',.5)
def lamp(c,x,y,on=1,h=720):
    rr(c,x-9,y-h,18,h,6); f(c,'#0D1230'); rr(c,x-34,y-14,68,20,8); f(c,'#0D1230')
    pl(c,[(x-52,y-h),(x+52,y-h),(x+34,y-h-60),(x-34,y-h-60)]); f(c,'#161C44'); rr(c,x-38,y-h,76,20,9); f(c,mix('#4a4f70','#FFE6A0',on))
    if on:
        g=cairo.LinearGradient(0,y-h,0,y+20); g.add_color_stop_rgba(0,1,.84,.5,.42*on); g.add_color_stop_rgba(1,1,.84,.5,.03); pl(c,[(x-40,y-h+16),(x+40,y-h+16),(x+310,y+20),(x-310,y+20)]); c.set_source(g); c.fill()
        glow(c,x,y-h+10,230,'#FFD98A',.75*on); el(c,x,y+8,310,40); f(c,'#FFD98A',.18*on)
def bench(c,x,y,w=520,col='#A66E43'):
    d=mix(col,'#20122a',.45)
    for sx in(-1,1): rr(c,x+sx*(w/2-50)-11,y-300,22,300,6); f(c,d)
    for k in(0,1,2): rr(c,x-w/2,y-318+k*50,w,36,12); f(c,mix(col,'#ffffff',.06*(2-k)),1,d,3)
    rr(c,x-w/2-14,y-162,w+28,40,14); f(c,mix(col,'#ffffff',.12),1,d,3)
def rain(c,t,n=90,a=.35):
    r=random.Random(8)
    for i in range(n):
        x=r.uniform(-50,W+100); v=r.uniform(1300,1900); y=(r.uniform(0,H)+t*v)%(H+100)-50; l=r.uniform(26,50); c.move_to(x-y*.08,y); c.line_to(x-y*.08-l*.1,y+l)
    S(c,'#C6D8FF',2.4,a)
def flies(c,t,n=22,seed=2,a=.8,y0=600,y1=1500):
    r=random.Random(seed)
    for i in range(n):
        x=r.uniform(0,W)+40*math.sin(t*r.uniform(.3,.8)+i); y=r.uniform(y0,y1)-((t*r.uniform(8,22)))%200; k=a*abs(math.sin(t*r.uniform(.7,1.6)+i*2)); glow(c,x,y,20,'#FFDf8f',k*.8); c.new_sub_path(); c.arc(x,y,2.8,0,2*PI); f(c,'#FFF1C4',k)
def vig(c,a=.55):
    def d(c):
        g=cairo.RadialGradient(W/2,1000,560,W/2,1000,1250); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,.02,.02,.09,1); c.set_source(g); c.paint()
    bg(c,'vig',d,a=a)
def shade_top(c,a=.5):
    g=cairo.LinearGradient(0,150,0,640); g.add_color_stop_rgba(0,.03,.04,.12,a); g.add_color_stop_rgba(.6,.03,.04,.12,a*.75); g.add_color_stop_rgba(1,.03,.04,.12,0); c.rectangle(0,0,W,640); c.set_source(g); c.fill()
def cam(c,z,fx=540,fy=1000,rot=0):
    fx=cl(fx,540/z,W-540/z); fy=cl(fy,1000/z,H-920/z)
    c.translate(W/2,H/2+40); c.rotate(rot); c.scale(z,z); c.translate(-fx,-fy)
def sil(c,x,y,s,seed,t,sp,ph=True,col='#0F1537'):
    c.save(); c.translate(x,y); c.scale(s*(1 if sp>0 else -1),s); w=math.sin(t*8+seed)
    for k in(-1,1): c.move_to(0,-260); c.line_to(k*w*55,-8); S(c,col,54)
    c.new_path(); rr(c,-78,-560,156,330,66); f(c,col); el(c,14,-640,72,82); f(c,col)
    if seed%3==0: c.new_path(); c.arc(8,-640,92,PI*.75,PI*2.02); c.close_path(); f(c,col)
    if ph:
        c.move_to(30,-500); c.line_to(76,-420); c.line_to(120,-480); S(c,col,42); glow(c,130,-520,150,'#8FC4FF',.6); rr(c,112,-560,16,78,6); f(c,'#CFE6FF')
        c.save(); el(c,14,-640,72,82); c.clip(); glow(c,100,-600,95,'#8FC4FF',.55); c.restore()
    c.restore()
def big_phone(c,x,y,w,h,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.translate(-w/2,-h/2); glow(c,w/2,h/2,h*.75,'#7FB2FF',.38)
    rr(c,-16,-16,w+32,h+32,72); f(c,'#11131F',1,'#4A5070',5); rr(c,0,0,w,h,58); c.clip(); c.rectangle(0,0,w,h); f(c,'#F4F6FB')
def end_phone(c,w,h): rr(c,w/2-70,14,140,30,15); f(c,'#11131F'); c.restore()
def heart(c,x,y,r,col,a=1): c.new_path(); c.move_to(x,y+r); c.curve_to(x-r*1.9,y-r*.2,x-r*.9,y-r*1.4,x,y-r*.5); c.curve_to(x+r*.9,y-r*1.4,x+r*1.9,y-r*.2,x,y+r); c.close_path(); f(c,col,a)
def avatar(c,x,y,r,col): c.new_sub_path(); c.arc(x,y,r,0,2*PI); f(c,col); c.save(); c.new_sub_path(); c.arc(x,y,r,0,2*PI); c.clip(); el(c,x,y-r*.15,r*.36,r*.4); f(c,'#ffffff',.9); el(c,x,y+r*.95,r*.7,r*.55); f(c,'#ffffff',.9); c.restore()
def post(c,y,w,kind,t0,t):
    names={0:('teman_sekolah','Liburan akhirnya!','#58B7C9'),1:('teman_kantor','Sah, alhamdulillah','#E58A9B'),2:('teman_lama','Rumah pertama kami','#E3A548')}
    n,cap,col=names[kind]; avatar(c,72,y+66,34,col); T(c,n,124,y+77,32,'#23273B','l')
    c.save(); c.rectangle(0,y+120,w,620); c.clip(); c.translate(0,y+120)
    if kind==0:
        grad(c,0,0,w,360,((0,'#7FD3F0'),(1,'#DDF6FA'))); c.new_sub_path(); c.arc(w*.74,120,54,0,2*PI); f(c,'#FFE08A'); grad(c,0,330,w,170,((0,'#2FA7C4'),(1,'#7ADBDD'))); el(c,w*.4,640,w*.9,170); f(c,'#F5DDA6')
        c.move_to(170,560); c.curve_to(180,430,200,330,250,250); S(c,'#8A5A3C',24)
        for a in(-170,-135,-95,-50,-10,25): c.save(); c.translate(250,250); c.rotate(math.radians(a+3*math.sin(t*2))); c.move_to(0,0); c.curve_to(50,-46,120,-40,170,20); c.curve_to(110,0,50,0,0,0); f(c,'#3E9C62'); c.restore()
        pl(c,[(400,520),(560,520),(520,560),(430,560)]); f(c,'#E8635A'); c.move_to(480,520); c.line_to(480,400); S(c,'#ffffff',6); pl(c,[(486,404),(556,500),(486,500)]); f(c,'#ffffff')
    elif kind==1:
        grad(c,0,0,w,620,((0,'#FBE3E6'),(1,'#F6C6CC')))
        for i in range(12): a=i*PI/11; el(c,w/2+math.cos(a+PI)*230,470-math.sin(a)*330,42,38); f(c,('#E88FA0','#FFF6F3','#B8CFA5')[i%3])
        for sx in(-1,1): c.new_sub_path(); c.arc(w/2+sx*52,360,74,0,2*PI); S(c,'#D9A441',20); c.new_sub_path(); c.arc(w/2+sx*52,360,74,PI*1.1,PI*1.5); S(c,'#FFE7A6',8)
        pl(c,[(w/2+24,270),(w/2+80,270),(w/2+52,302)]); f(c,'#CFF1FF')
    else:
        grad(c,0,0,w,620,((0,'#FFD9A0'),(1,'#FFF1D2'))); c.rectangle(0,480,w,160); f(c,'#8DBB73'); c.rectangle(150,270,340,230); f(c,'#FFF9EE'); pl(c,[(110,280),(320,120),(530,280)]); f(c,'#C65F4A')
        rr(c,286,370,76,130,8); f(c,'#8A5A3C')
        for x in(190,400): rr(c,x,330,60,60,6); f(c,'#8CC7E8',1,'#ffffff',6)
        T(c,'LUNAS',w-116,452,40,'#D9474B')
    c.restore()
    k=back(pr(t,t0+.12,.3)); heart(c,64,y+800,26*max(.01,k),'#EE3D5E'); T(c,('1.204','3.518','2.967')[kind]+' suka',112,y+812,32,'#23273B','l'); T(c,cap,40,y+872,31,'#5A607A','l')
    if 0<k<1.2 and t-t0<1.1:
        q=pr(t,t0+.1,.9); heart(c,w/2,y+430-60*q,95*back(min(1,q*3)),'#ffffff',(1-q)*.92)
def bubble(c,x,y,w,h,col='#ffffff',tip=None,a=1,p=1,r=40):
    c.save(); tx,ty=tip or(x,y+h/2); c.translate(tx,ty); c.scale(max(.01,p),max(.01,p)); c.translate(-tx,-ty)
    if tip: d=30; b=y+h/2 if ty>y else y-h/2; pl(c,[(cl(tx,x-w/2+50,x+w/2-50)-d,b-(6 if ty>y else -6)),(tx,ty),(cl(tx,x-w/2+50,x+w/2-50)+d,b-(6 if ty>y else -6))]); f(c,col,a)
    rr(c,x-w/2,y-h/2,w,h,r); f(c,col,a)
def bedroom(c):
    grad(c,0,0,W,H,((0,'#1B2350'),(.75,'#2B3468'),(1,'#1A2048'))); c.rectangle(0,1420,W,500); f(c,'#161B3C')
    rr(c,120,640,360,430,20); f(c,'#0F1534'); grad(c,140,660,320,390,((0,'#4C5BA8'),(.7,'#D98F8B'),(1,'#F5B98A'))); c.rectangle(294,650,12,410); f(c,'#0F1534'); c.rectangle(130,850,340,12); f(c,'#0F1534')
    pl(c,[(90,620),(220,620),(170,860),(130,1120),(90,1120)]); f(c,'#3E4A8C'); pl(c,[(510,620),(380,620),(430,860),(470,1120),(510,1120)]); f(c,'#3E4A8C')
    rr(c,690,680,230,170,12); f(c,'#3A447F',1,'#121738',8); heart(c,805,768,30,'#6B78C4')
def bed(c,t,armup,emo,scr,x=0,P=HENRI):
    rr(c,560,1000,440,470,50); f(c,'#6A4A3C',1,'#2A1B25',5) # kepala ranjang kanan
    rr(c,40,1240,960,230,46); f(c,'#E3E6F6',1,'#1A1F42',5); c.rectangle(70,1450,40,90); f(c,'#3B2630'); c.rectangle(930,1450,40,90); f(c,'#3B2630')
    rr(c,680,1130,290,150,64); f(c,'#FFFFFF',1,'#9AA3CF',4)
    c.save(); c.translate(800,1130); c.rotate(math.radians(78)); c.scale(1.02,1.02); head(c,P,t,emo,0,(-.6,0),screen=scr); c.restore()
    b=4*math.sin(t*2)
    c.new_path(); c.move_to(40,1390); c.line_to(40,1230); c.curve_to(120,1130+b,230,1150,330,1160+b); c.curve_to(450,1080+b,600,1080+b,690,1150); c.curve_to(735,1200,730,1270,712,1300); c.line_to(700,1470); c.line_to(80,1470); c.curve_to(50,1470,40,1440,40,1390); c.close_path(); f(c,'#6F7FC8',1,'#1A1F42',5)
    for a_,b_ in((200,1230),(400,1180),(560,1190)): c.move_to(a_,b_); c.curve_to(a_+30,b_+70,a_+10,b_+140,a_+50,b_+220); S(c,'#5565B0',7,.7)
def park(c):
    grad(c,0,0,W,H,((0,'#101638'),(.5,'#2B3672'),(.72,'#55568F'),(1,'#1B2347'))); c.new_sub_path(); c.arc(820,700,64,0,2*PI); f(c,'#FFF0C2'); glow(c,820,700,260,'#FFF0C2',.45)
    el(c,240,1420,620,200); f(c,'#24305F'); el(c,900,1440,560,220); f(c,'#1F2A56')
    for x,y,s in((90,1330,1.2),(960,1340,1.05),(300,1300,.7)):
        rr(c,x-14*s,y-240*s,28*s,260*s,8); f(c,'#141B3D')
        for a,b,r in((0,-330,130),(-80,-260,100),(80,-260,100)): el(c,x+a*s,y+b*s,r*s,r*s); f(c,'#1D3553')
    grad(c,0,1390,W,530,((0,'#2C4A58'),(1,'#14263A'))); el(c,540,1560,460,110); f(c,'#C9A778',.22)
def warm(c):
    grad(c,0,0,W,H,((0,'#3A2F63'),(.45,'#8A5A78'),(.75,'#D98C6B'),(1,'#5A3A4E'))); glow(c,540,1050,800,'#FFCF8A',.5); c.rectangle(0,1480,W,440); f(c,'#4A3048')
def porch(c):
    grad(c,0,0,W,H,((0,'#2A2A5C'),(.5,'#6E4F7E'),(.75,'#C47F6E'),(1,'#4A3048')))
    c.rectangle(90,640,900,860); f(c,'#E9C79A'); 
    for y in range(690,1500,62): c.rectangle(90,y,900,3); f(c,'#C99E70')
    pl(c,[(10,680),(540,560),(1070,680),(1070,730),(10,730)]); f(c,'#8A4B3C'); 
    for x in(200,700): rr(c,x,830,180,230,16); f(c,'#FFE3A0',1,'#7A4B38',12); c.rectangle(x+84,830,12,230); f(c,'#7A4B38')
    glow(c,540,950,560,'#FFDC92',.5); c.rectangle(0,1490,W,430); f(c,'#6B4438')
    for x in range(-60,W+60,130): c.move_to(x,1920); c.line_to(540+(x-540)*.8,1490); S(c,'#57362F',5)
def wave_txt(c,x,y,w,n,col,p=1):
    for k in range(n):
        yy=y+k*34; ww=w*(1 if k<n-1 else .6)*cl(p*n-k); 
        if ww>4: rr(c,x,yy,ww,14,7); f(c,col)
def dawn(c):
    grad(c,0,0,W,1300,((0,'#4C5B9E'),(.45,'#C58AA0'),(.8,'#FFC58A'),(1,'#FFE3AE'))); glow(c,560,1130,620,'#FFE9A8',.9); c.new_sub_path(); c.arc(560,1140,120,0,2*PI); f(c,'#FFF3C9')
    c.move_to(0,1180); c.curve_to(260,1010,420,1160,560,1190); c.curve_to(760,1080,920,1040,1080,1140); c.line_to(1080,1920); c.line_to(0,1920); c.close_path(); f(c,'#7C8F86')
    c.move_to(0,1300); c.curve_to(300,1200,700,1260,1080,1230); c.line_to(1080,1920); c.line_to(0,1920); c.close_path(); f(c,'#5F8464')
    c.new_path(); c.move_to(545,1240); c.curve_to(480,1400,300,1600,150,1920); c.line_to(930,1920); c.curve_to(760,1600,610,1400,580,1240); c.close_path(); f(c,'#EBCB98')
    r=random.Random(5)
    for i in range(80):
        x,y=r.uniform(0,W),r.uniform(1330,1900)
        if abs(x-540)>60+(y-1240)*.62: glow(c,x,y,16,'#ffffff',.25); el(c,x,y,6,6); f(c,('#FFF3D0','#F6B2A8','#FFD67C')[i%3])
def hut(c):
    grad(c,0,0,W,H,((0,'#2B2F68'),(.45,'#7A5488'),(.72,'#E59A78'),(1,'#5A3A4E'))); el(c,200,1480,700,230); f(c,'#4F5F6B'); el(c,950,1500,600,240); f(c,'#465664'); grad(c,0,1420,W,500,((0,'#6E8A62'),(1,'#3D5647')))
    # pondok
    c.rectangle(170,860,740,610); f(c,'#EBCB9C',1,'#7A4B38',6)
    for x in range(230,910,74): c.move_to(x,864); c.line_to(x,1466); S(c,'#D3AC7A',4)
    pl(c,[(80,890),(540,610),(1000,890),(1000,935),(80,935)]); f(c,'#9A5443',1,'#5E3028',6)
    rr(c,415,1010,250,460,24); f(c,'#FFE6A6',1,'#7A4B38',14); glow(c,540,1230,420,'#FFDD94',.75)
    for x in(215,725): rr(c,x,1040,140,170,16); f(c,'#FFE3A0',1,'#7A4B38',11); c.rectangle(x+64,1040,11,170); f(c,'#7A4B38')
    rr(c,300,905,480,92,20); f(c,'#7A4B38'); T(c,'RUANG SINGGAH',540,968,50,'#FFE6A6')
    el(c,540,1580,440,90); f(c,'#EBCB98',.35)
def persp(c,x,y,s,fn): c.save(); c.translate(x,y); c.scale(s,s); fn(); c.restore()
def koper(c,x,y,s=1,wet=0):
    c.save(); c.translate(x,y); c.scale(s,s); el(c,0,4,110,15); f(c,'#05070f',.35)
    rr(c,-42,-262,84,60,16); S(c,'#3A2A2A',13)
    rr(c,-92,-212,184,200,24); f(c,'#C98A3E',1,'#5E3A1E',6); rr(c,-92,-150,184,14,2); f(c,'#8A5426'); rr(c,-92,-74,184,14,2); f(c,'#8A5426')
    for sx in(-1,1): rr(c,sx*52-11,-212,22,200,4); f(c,'#7A4720'); rr(c,sx*52-14,-124,28,24,5); f(c,'#F0D28A',1,'#5E3A1E',3); rr(c,sx*66-14,-14,28,16,6); f(c,'#2A2028')
    # gantungan kunci rumah
    a=.22*math.sin(wet*2.6); c.save(); c.translate(30,-206); c.rotate(a); c.move_to(0,0); c.line_to(0,34); S(c,'#F0D28A',4); pl(c,[(-24,58),(0,34),(24,58),(24,86),(-24,86)]); f(c,'#E2574C',1,'#ffffff',4); c.restore(); c.restore()
def tanya(c,x,y,r,t):
    c.new_sub_path(); c.arc(x,y,r,0,2*PI); f(c,'#6E7BB8'); T(c,'?',x,y+r*.42,r*1.2,'#ffffff')
def wajah(c,x,y,r,P,t,emo,ring='#E3A548'):
    c.new_sub_path(); c.arc(x,y,r+r*.1,0,2*PI); f(c,ring); c.save(); c.new_sub_path(); c.arc(x,y,r,0,2*PI); c.clip(); c.rectangle(x-r,y-r,2*r,2*r); f(c,'#CFE0F2'); c.translate(x,y+r*.12); k=r/165; c.scale(k,k); el(c,0,235,190,130); f(c,P['shirt']); head(c,P,t,emo); c.restore()
def housefront(c,x,y,s=1):
    c.save(); c.translate(x,y); c.scale(s,s); c.rectangle(-300,-400,600,400); f(c,'#FFF6E6',1,'#B98D66',5); pl(c,[(-360,-390),(0,-630),(360,-390)]); f(c,'#C65F4A',1,'#7E382B',6)
    rr(c,-62,-230,124,230,12); f(c,'#8A5A3C',1,'#5E3A26',5); c.new_sub_path(); c.arc(38,-110,8,0,2*PI); f(c,'#F0D28A')
    for sx in(-190,190): rr(c,sx-64,-270,128,128,10); f(c,'#FFE3A0',1,'#ffffff',9); c.rectangle(sx-4,-270,8,128); f(c,'#ffffff'); rr(c,sx-72,-132,144,30,8); f(c,'#9A5443'); [ (el(c,sx-50+k*25,-138,17,17),f(c,('#E88FA0','#F6D48E','#E2574C')[k%3])) for k in range(5)]
    c.restore()
def pagi(c):
    grad(c,0,0,W,H,((0,'#8FA6DC'),(.6,'#F3C9A8'),(1,'#D9A488'))); c.rectangle(0,1420,W,500); f(c,'#A8735C')
    rr(c,120,640,360,430,20); f(c,'#FFF4E2'); grad(c,140,660,320,390,((0,'#8FD0F2'),(1,'#FFF0C4'))); c.new_sub_path(); c.arc(330,860,56,0,2*PI); f(c,'#FFE08A'); c.rectangle(294,650,12,410); f(c,'#FFF4E2'); c.rectangle(130,850,340,12); f(c,'#FFF4E2')
    pl(c,[(90,620),(220,620),(170,860),(130,1120),(90,1120)]); f(c,'#E98F78'); pl(c,[(510,620),(380,620),(430,860),(470,1120),(510,1120)]); f(c,'#E98F78'); rr(c,690,680,230,170,12); f(c,'#FFE9CF',1,'#C98A66',8); heart(c,805,768,30,'#E2574C')
    g=cairo.LinearGradient(300,700,700,1500); g.add_color_stop_rgba(0,1,.95,.7,.4); g.add_color_stop_rgba(1,1,.95,.7,0); pl(c,[(140,700),(460,660),(1000,1500),(420,1600)]); c.set_source(g); c.fill()
def sore(c):
    grad(c,0,0,W,H,((0,'#5A4A86'),(.4,'#D9806E'),(.68,'#FFC27A'),(1,'#5A3A4E'))); glow(c,300,1180,520,'#FFE9A8',.9); c.new_sub_path(); c.arc(300,1190,110,0,2*PI); f(c,'#FFF1C0')
    el(c,240,1470,640,190); f(c,'#7A4E62'); el(c,920,1480,560,230); f(c,'#6A4258'); grad(c,0,1440,W,480,((0,'#5E4A50'),(1,'#33263C')))
def ruang(c):
    grad(c,0,0,W,H,((0,'#2A2550'),(.6,'#4A3A66'),(1,'#241E40'))); c.rectangle(0,1500,W,420); f(c,'#3A2A40'); 
    for x in range(-60,W+60,140): c.move_to(x,1920); c.line_to(540+(x-540)*.8,1500); S(c,'#2A1E32',5)
    c.rectangle(0,1484,W,18); f(c,'#5E4A78')
def jam(c,x,y,r,t):
    c.new_sub_path(); c.arc(x,y,r,0,2*PI); f(c,'#FFF3DC',1,'#7A4B38',12)
    for i in range(12): a=i*PI/6; c.move_to(x+math.sin(a)*r*.8,y-math.cos(a)*r*.8); c.line_to(x+math.sin(a)*r*.9,y-math.cos(a)*r*.9)
    S(c,'#7A4B38',5)
    for a,l,w in((-PI/6,.5,10),(0,.72,7)): c.move_to(x,y); c.line_to(x+math.sin(a)*r*l,y-math.cos(a)*r*l); S(c,'#23273B',w)
    a=int(t*1)*PI/30+PI; c.move_to(x,y); c.line_to(x+math.sin(a)*r*.75,y-math.cos(a)*r*.75); S(c,'#E2574C',4)
def tamu(c):
    grad(c,0,0,W,H,((0,'#3A2C50'),(.6,'#6A4660'),(1,'#38263C'))); c.rectangle(0,1560,W,360); f(c,'#4A3038'); c.rectangle(0,1546,W,16); f(c,'#7E5468')
    for x in range(-60,W+60,140): c.move_to(x,1920); c.line_to(540+(x-540)*.8,1562); S(c,'#3A242E',5)
    el(c,540,1720,520,110); f(c,'#8A4B4A',.75); el(c,540,1720,440,86); S(c,'#D9A06A',6,.6)
def jendela(c,x,y,w,h,t):
    c.save(); rr(c,x-16,y-16,w+32,h+32,14); f(c,'#241A34'); rr(c,x,y,w,h,8); c.clip(); grad(c,x,y,w,h,((0,'#0E1436'),(1,'#2C3870'))); rain(c,t,240,.55); c.restore(); c.rectangle(x+w/2-6,y,12,h); f(c,'#241A34'); c.rectangle(x,y+h/2-6,w,12); f(c,'#241A34')
def lampu(c,x,y):
    glow(c,x,y-470,430,'#FFD28A',.6); rr(c,x-6,y-440,12,440,5); f(c,'#2A1D30'); rr(c,x-50,y-14,100,18,8); f(c,'#2A1D30'); pl(c,[(x-46,y-540),(x+46,y-540),(x+86,y-430),(x-86,y-430)]); f(c,'#FFE0A0',1,'#B9824A',5)
def sofa(c,x,y,w=900):
    rr(c,x-w/2+30,y-400,w-60,300,60); f(c,'#3F6E74',1,'#1E3A40',6); rr(c,x-w/2,y-175,w,130,34); f(c,'#4C8288',1,'#1E3A40',6)
    for sx in(-1,1): rr(c,x+sx*(w/2-28)-52,y-270,104,240,44); f(c,'#568E94',1,'#1E3A40',6)
def cangkir(c,x,y,t,s=1,a=1):
    c.save(); c.translate(x,y); c.scale(s,s); el(c,0,2,62,13); f(c,'#F4EADB',1,'#A88A6A',3); c.new_sub_path(); c.arc(42,-34,17,-PI/2,PI/2); S(c,'#F4EADB',9); c.new_path(); c.move_to(-42,-62); c.line_to(42,-62); c.curve_to(40,-10,20,0,0,0); c.curve_to(-20,0,-40,-10,-42,-62); f(c,'#FFF7EA',1,'#A88A6A',4); el(c,0,-62,42,10); f(c,'#B8642E')
    for i in(-1,1):
        c.move_to(i*13,-78)
        for k in range(1,9): c.line_to(i*13+9*math.sin(k*.9+t*3+i),-78-k*11)
        S(c,'#ffffff',6,.4*a)
    c.restore()
def meja(c,x,y,w=360):
    for sx in(-1,1): rr(c,x+sx*(w/2-40)-11,y,22,120,6); f(c,'#4A2C22')
    rr(c,x-w/2,y-14,w,34,14); f(c,'#9A6442',1,'#4A2C22',5)
def air(c,x,y,s,t,k=1):
    for sx in(-1,1):
        for j in(0,.5):
            u=(t*.8+j+(.23 if sx>0 else 0))%1; el(c,x+sx*(52+8*u)*s,y+(30+100*u)*s,7*s,11*s); f(c,'#A9DBFF',k*(1-u)*.95)
        c.move_to(x+sx*52*s,y+28*s); c.curve_to(x+sx*60*s,y+60*s,x+sx*62*s,y+80*s,x+sx*58*s,y+108*s); S(c,'#BFE4FF',6*s,.55*k)
def chat(c,x,y,w,h,name,t,reveal=False,status='online'):
    rr(c,x,y,w,h,50); f(c,'#EDF1FA',1,'#C5CDEB',4); c.save(); rr(c,x,y,w,h,50); c.clip(); c.rectangle(x,y,w,124); f(c,'#ffffff'); c.rectangle(x,y+122,w,3); f(c,'#D6DDF0'); c.restore()
    if reveal: wajah(c,x+80,y+62,38,TEMAN,t,'senyum')
    else: tanya(c,x+80,y+62,40,t)
    T(c,name,x+142,y+58,34,'#23273B','l'); T(c,status,x+142,y+98,27,'#4F9A62' if status!='...' else '#8D96B8','l')
