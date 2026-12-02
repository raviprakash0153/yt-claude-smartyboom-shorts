import math,os
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
if not os.path.exists(FP):FP='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_F={}
def font(s):
    s=int(s)
    if s not in _F:_F[s]=ImageFont.truetype(FP,s)
    return _F[s]
INK=(38,30,34);SKIN=(244,196,150);YEL=(255,214,40);RED=(225,55,55);GRN=(40,170,90);NAVY=(30,48,110);WH=(255,255,255);GOLD=(240,190,30);SAG=(30,120,70)
FOOT=1400
D=[6.64,4.64,4.88,5.39,4.13,5.53,3.62,9.47,3.02]
LINES=["In 1939, England and South Africa played a cricket match that lasted twelve days. And nobody won.",
"It was a Timeless Test. No time limit. They would play until somebody won.",
"South Africa scored 530. England answered with 316.",
"Then South Africa scored 481 more, and set England a target of 696.",
"Rain kept stopping play. But every time, the pitch came back to life.",
"England fought back to 654 for 5. Just 42 runs short of victory.",
"But then, a problem. Their ship home was about to leave.",
"So the match was called a draw. 1,981 runs, twelve days, no winner. It remains the longest Test ever, and the very last Timeless Test.",
"Would you have stayed to finish it? Tell me in the comments."]
def clamp(x,a=0.0,b=1.0):return max(a,min(b,x))
def ease(t):t=clamp(t);return 1-(1-t)**3
def back(t):
    t=clamp(t);c=1.70158;return 1+(c+1)*(t-1)**3+c*(t-1)**2
def lerp(a,b,t):return a+(b-a)*t
def pop(t,t0,dur=0.35):return back((t-t0)/dur) if t>=t0 else 0.0
def txt(im,s,cx,cy,size,fill=WH,stroke=INK,sw=None,sc=1.0,alpha=1.0,rot=0):
    if sc<=0.03:return
    sw=int(size*0.1) if sw is None else sw
    _w=font(size).getlength(s)+2*sw
    if _w>1000:size=int(size*1000/_w);sw=int(sw*1000/_w)
    tmp=Image.new('RGBA',(W,int(size*2.0)),(0,0,0,0))
    ImageDraw.Draw(tmp).text((W//2,tmp.height//2),s,font=font(size),fill=fill,anchor='mm',stroke_width=sw,stroke_fill=stroke)
    if abs(sc-1)>1e-3:tmp=tmp.resize((max(1,int(tmp.width*sc)),max(1,int(tmp.height*sc))),Image.BILINEAR)
    if rot:tmp=tmp.rotate(rot,resample=Image.BILINEAR,expand=True)
    if alpha<1:tmp.putalpha(tmp.getchannel('A').point(lambda v:int(v*alpha)))
    im.paste(tmp,(int(cx-tmp.width/2),int(cy-tmp.height/2)),tmp)
def panel(im,box,fill=WH,r=40,w=7):
    ImageDraw.Draw(im).rounded_rectangle(box,radius=r,fill=fill,outline=INK,width=w)
def bg(t,storm=False,sea=False):
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    top,bot=((80,92,116),(142,154,172)) if storm else ((150,205,238),(206,236,250))
    for y in range(0,1060,4):d.rectangle([0,y,W,y+4],fill=tuple(int(lerp(a,b,y/1060)) for a,b in zip(top,bot)))
    for i,(cx,cy,r) in enumerate([(200,430,58),(780,340,50),(1000,590,42)]):
        x=(cx+t*14*(1+i*.3))%(W+300)-150
        for dx,dy,rr in[(0,0,r),(r*.9,r*.15,r*.8),(-r*.9,r*.2,r*.7),(r*.3,-r*.35,r*.75)]:
            d.ellipse([x+dx-rr,cy+dy-rr,x+dx+rr,cy+dy+rr],fill=(190,198,210) if storm else WH)
    if sea:
        d.rectangle([0,1060,W,H],fill=(52,124,184))
        for i in range(7):
            for j in range(8):
                x=(j*160+i*60+t*30)%(W+160)-80;y=1090+i*70
                d.arc([x-40,y-14,x+40,y+14],200,340,fill=(150,205,240),width=5)
    else:
        d.rectangle([0,1060,W,H],fill=(118,172,92))
        for i in range(8):d.rectangle([0,1060+i*110,W,1060+i*110+55],fill=(110,164,86))
        d.rounded_rectangle([90,1350,990,1460],radius=60,fill=(224,198,140))
    return im
def person(im,x,y,s=1.0,body=NAVY,cap=RED,mood='smile',bat=False,bob=0,arm=0.0,look=1,umb=False,sweat=False):
    s=s*1.35;d=ImageDraw.Draw(im);y=y+bob;bw,bh=150*s,200*s;hy=y-bh-62*s
    for dx in(-34,34):d.ellipse([x+dx*s-30*s,y-12*s,x+dx*s+30*s,y+12*s],fill=INK)
    d.rounded_rectangle([x-bw/2,y-bh,x+bw/2,y-10*s],radius=int(70*s),fill=body,outline=INK,width=6)
    d.rectangle([x-bw/2+5*s,y-100*s,x+bw/2-5*s,y-72*s],fill=cap)
    ls=(x-bw/2+14*s,y-bh+60*s);rs=(x+bw/2-14*s,y-bh+60*s)
    lh=(x-bw/2-40*s,y-bh+175*s);rh=(x+bw/2+40*s,lerp(y-bh+175*s,y-bh-120*s,arm))
    def arm_(a,b):
        d.line([a,b],fill=INK,width=int(36*s));d.line([a,b],fill=SKIN,width=int(24*s))
        d.ellipse([b[0]-18*s,b[1]-18*s,b[0]+18*s,b[1]+18*s],fill=SKIN,outline=INK,width=4)
    arm_(ls,lh)
    if bat:
        hx,hy2=rh
        d.polygon([(hx-9*s,hy2+30*s),(hx+9*s,hy2+30*s),(hx+24*s,hy2-80*s),(hx+52*s,hy2-88*s),(hx+56*s,hy2-160*s),(hx+16*s,hy2-160*s),(hx+4*s,hy2-88*s)],fill=(214,170,100),outline=INK)
    if umb:
        cx2,cy2=x+70*s,hy-120*s
        d.line([rh,(cx2,cy2)],fill=INK,width=int(8*s))
        d.pieslice([cx2-170*s,cy2-120*s,cx2+170*s,cy2+120*s],180,360,fill=(235,70,70),outline=INK,width=6)
    arm_(rs,rh)
    d.ellipse([x-78*s,hy-78*s,x+78*s,hy+78*s],fill=SKIN,outline=INK,width=6)
    d.pieslice([x-80*s,hy-80*s,x+80*s,hy+80*s],180,360,fill=cap,outline=INK,width=6)
    x0=x if look>0 else x-100*s
    d.rounded_rectangle([x0,hy-16*s,x0+100*s,hy+2*s],radius=int(9*s),fill=cap,outline=INK,width=4)
    lx=look*8*s;er=22*s if mood=='shock' else 16*s;pr=5*s if mood=='shock' else 8*s;ey=hy+28*s
    for ex in(x+lx-26*s,x+lx+26*s):
        d.ellipse([ex-er,ey-er,ex+er,ey+er],fill=WH,outline=INK,width=3)
        d.ellipse([ex+look*4*s-pr,ey-pr,ex+look*4*s+pr,ey+pr],fill=INK)
    if mood in('angry','determined'):
        for sgn,ex in((1,x+lx-26*s),(-1,x+lx+26*s)):
            d.line([(ex-18*s*sgn,ey-30*s),(ex+16*s*sgn,ey-20*s)],fill=INK,width=int(6*s))
    mx,my=x+lx,hy+56*s
    if mood in('smile','determined'):d.arc([mx-26*s,my-16*s,mx+26*s,my+16*s],15,165,fill=INK,width=int(6*s))
    elif mood=='grin':d.chord([mx-30*s,my-14*s,mx+30*s,my+24*s],0,180,fill=(150,40,50),outline=INK,width=4)
    elif mood=='shock':d.ellipse([mx-12*s,my-6*s,mx+12*s,my+20*s],fill=(120,30,40),outline=INK,width=3)
    elif mood in('frown','angry'):d.arc([mx-24*s,my,mx+24*s,my+34*s],195,345,fill=INK,width=int(6*s))
    else:d.line([mx-20*s,my+8*s,mx+20*s,my+8*s],fill=INK,width=int(6*s))
    if sweat:d.polygon([(x+78*s,hy-6*s),(x+66*s,hy+20*s),(x+90*s,hy+20*s)],fill=(120,190,255),outline=INK)
def calendar(im,cx,cy,day,sc=1.0):
    w,h=340*sc,390*sc;d=ImageDraw.Draw(im)
    panel(im,[cx-w/2,cy-h/2,cx+w/2,cy+h/2],WH,30,8)
    d.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy-h/2+100*sc],radius=30,fill=RED,outline=INK,width=8)
    for dx in(-90,90):d.ellipse([cx+dx*sc-14,cy-h/2-22,cx+dx*sc+14,cy-h/2+22],fill=INK)
    txt(im,'DAY',cx,cy-h/2+52*sc,int(58*sc),WH,INK,6)
    txt(im,str(day),cx,cy+50*sc,int(200*sc),INK,WH,0)
def clock(im,cx,cy,r,t):
    d=ImageDraw.Draw(im);d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=WH,outline=INK,width=10)
    for i in range(12):
        a=math.radians(i*30);d.line([(cx+math.cos(a)*r*.82,cy+math.sin(a)*r*.82),(cx+math.cos(a)*r*.93,cy+math.sin(a)*r*.93)],fill=INK,width=8)
    for ln,sp,w in((.55,60,14),(.8,720,9)):
        a=math.radians(t*sp-90);d.line([(cx,cy),(cx+math.cos(a)*r*ln,cy+math.sin(a)*r*ln)],fill=INK if ln<.7 else RED,width=w)
    d.ellipse([cx-13,cy-13,cx+13,cy+13],fill=INK)
def ship(im,x,y,s,t):
    d=ImageDraw.Draw(im);y=y+math.sin(t*3)*8*s
    for i in range(3):
        rr=(26+i*14)*s;d.ellipse([x-6*s-i*44*s-rr,y-300*s-i*40*s-rr,x-6*s-i*44*s+rr,y-300*s-i*40*s+rr],fill=(225,228,235),outline=INK,width=3)
    d.rectangle([x-20*s,y-260*s,x+40*s,y-150*s],fill=RED,outline=INK,width=5);d.rectangle([x-20*s,y-260*s,x+40*s,y-235*s],fill=INK)
    d.rectangle([x-130*s,y-155*s,x+100*s,y-62*s],fill=WH,outline=INK,width=5)
    for i in range(5):d.ellipse([x-112*s+i*42*s,y-130*s,x-86*s+i*42*s,y-104*s],fill=(150,205,240),outline=INK,width=3)
    d.polygon([(x-240*s,y-62*s),(x+240*s,y-62*s),(x+175*s,y+50*s),(x-195*s,y+50*s)],fill=(46,58,96),outline=INK)
    d.rectangle([x-228*s,y-48*s,x+226*s,y-36*s],fill=RED)
def caption(im,i,t):
    ws=LINES[i].split();n=sum(len(w)+1 for w in ws);st,en=0.1,D[i]-0.05;acc=0
    for k,w in enumerate(ws):
        a=st+(en-st)*acc/n;acc+=len(w)+1;b=st+(en-st)*acc/n
        if a<=t<b or(k==len(ws)-1 and t>=a):
            txt(im,w.upper().strip('.,'),W/2-40,1500,118,YEL,(30,22,10),13,lerp(1.25,1.0,ease((t-a)/0.12)));return
def tag(im):txt(im,'SMARTYBOOM',W/2,215,40,WH,INK,5,alpha=.85)
ENG=dict(body=NAVY,cap=RED);SA=dict(body=SAG,cap=GOLD)
def s1(t,T):
    im=bg(t);bob=math.sin(t*5)*5
    txt(im,'DURBAN, 1939',W/2,300,92,WH,INK,9,pop(t,-0.4))
    txt(im,'ENGLAND vs SOUTH AFRICA',W/2,395,54,YEL,INK,7,pop(t,-0.3))
    day=1+int(11*ease(t/max(0.1,T-2.2)));calendar(im,W/2,680,day,1+0.08*max(0,1-(t%0.5)/0.15) if day<12 else 1)
    person(im,240,FOOT,1.0,mood='smile',bob=bob,**ENG);person(im,840,FOOT,1.0,mood='smile',look=-1,bob=-bob,**SA)
    if t>T-1.7:txt(im,'NO WINNER',W/2,700,120,RED,WH,10,pop(t,T-1.7,.3),rot=-9)
    return im
def s2(t,T):
    im=bg(t);txt(im,'TIMELESS',W/2,330,120,WH,INK,11,pop(t,-0.4));txt(im,'TEST',W/2,450,120,YEL,INK,11,pop(t,-0.3))
    clock(im,W/2,700,140,t)
    person(im,200,FOOT,1.0,mood='grin',**ENG);person(im,880,FOOT,1.0,mood='grin',look=-1,**SA)
    if t>1.2:
        panel(im,[190,845,890,930],RED,40,8);txt(im,'NO TIME LIMIT',W/2,890,70,WH,INK,8,pop(t,1.2))
    return im
def s3(t,T):
    im=bg(t);panel(im,[100,470,980,900],WH,40,8)
    a=int(530*ease(t/1.6));b=int(316*ease((t-2.2)/1.4))
    txt(im,'SOUTH AFRICA',W/2,535,58,SAG,WH,0);txt(im,str(a),W/2,655,160,INK,WH,0)
    txt(im,'ENGLAND',W/2,765,58,NAVY,WH,0);txt(im,str(b) if t>2.2 else '0',W/2,845,90,INK,WH,0)
    person(im,200,FOOT,1.0,mood='grin',look=1,**SA,bat=True,arm=.6);person(im,880,FOOT,1.0,mood='frown',look=-1,**ENG)
    return im
def s4(t,T):
    im=bg(t);txt(im,'+481',W/2,400,220,GRN,WH,14,pop(t,-0.3))
    if t>1.8:
        txt(im,'ENGLAND NEEDS',W/2,640,62,INK,WH,0,pop(t,1.8));txt(im,'696',W/2,790,230,RED,WH,16,pop(t,2.1))
    person(im,200,FOOT,1.0,mood='grin',**SA,arm=.9);person(im,880,FOOT,1.1,mood='shock',look=-1,sweat=True,bob=math.sin(t*12)*3,**ENG)
    return im
def s5(t,T):
    wet=t<2.0;im=bg(t,storm=wet);d=ImageDraw.Draw(im)
    if wet:
        for i in range(70):
            x=(i*97)%W;y=(i*211+t*1100)%1000+380;d.line([(x,y),(x-10,y+34)],fill=(120,170,230),width=5)
        txt(im,'RAIN!',W/2,330,130,WH,INK,12,pop(t,-0.3))
    else:
        d.ellipse([W/2-110,560,W/2+110,780],fill=YEL,outline=INK,width=8)
        for i in range(12):
            a=math.radians(i*30+t*40);d.line([(W/2+math.cos(a)*140,670+math.sin(a)*140),(W/2+math.cos(a)*190,670+math.sin(a)*190)],fill=YEL,width=12)
        txt(im,'PITCH IS BACK',W/2,330,110,GRN,WH,10,pop(t,2.0))
    person(im,200,FOOT,1.0,mood='frown' if wet else 'smile',umb=wet,arm=.9 if wet else 0,**SA)
    person(im,880,FOOT,1.0,mood='frown' if wet else 'grin',look=-1,umb=False,**ENG)
    return im
def s6(t,T):
    im=bg(t);v=int(654*ease(t/2.8));txt(im,f'{v}/5',W/2,370,190,NAVY,WH,0)
    panel(im,[110,520,970,610],(235,235,235),45,8);d=ImageDraw.Draw(im);fw=int(860*(654/696)*ease(t/2.8))
    if fw>10:d.rounded_rectangle([114,524,114+fw,606],radius=40,fill=NAVY)
    txt(im,'TARGET 696',W/2,690,66,RED,WH,0)
    if t>3.0:
        pulse=1+0.08*math.sin(t*10);txt(im,'JUST 42 TO GO!',W/2,790,92,RED,WH,10,pulse*clamp(pop(t,3.0)))
    person(im,250,FOOT,1.0,mood='determined',bat=True,arm=.35,**ENG);person(im,830,FOOT,1.0,mood='smile',look=-1,**SA)
    return im
def s7(t,T):
    im=bg(t,sea=True);txt(im,'THEIR SHIP HOME',W/2,330,92,WH,INK,9,pop(t,-0.3));txt(im,'WAS LEAVING!',W/2,450,92,RED,WH,9,pop(t,-0.1))
    ship(im,lerp(1250,680,ease(t/2.0)),1190,1.3,t)
    clock(im,190,640,95,t*1.5)
    d=ImageDraw.Draw(im);d.rectangle([0,1405,430,1450],fill=(150,110,70),outline=INK,width=5)
    for px in(40,200,380):d.rectangle([px,1450,px+24,1560],fill=(120,85,55),outline=INK,width=4)
    person(im,205,FOOT,1.0,mood='shock',sweat=True,bob=math.sin(t*12)*3,**ENG)
    return im
def s8(t,T):
    im=bg(t);d=ImageDraw.Draw(im)
    if t<5.0:
        r=int(1981*ease(t/1.4));txt(im,f'{r:,} RUNS',W/2,340,116,GRN,WH,10,pop(t,-0.3))
        txt(im,'12 DAYS',W/2,470,116,NAVY,WH,10,pop(t,1.6));txt(im,'0 WINNERS',W/2,600,116,RED,WH,10,pop(t,2.8))
        if t>3.8:txt(im,'DRAW',W/2,770,170,RED,WH,14,pop(t,3.8,.3),rot=-8)
    else:
        txt(im,'LONGEST TEST',W/2,380,100,YEL,INK,10,pop(t,5.0));txt(im,'EVER',W/2,500,100,YEL,INK,10,pop(t,5.1))
        txt(im,'LAST EVER',W/2,700,100,WH,INK,10,pop(t,7.0));txt(im,'TIMELESS TEST',W/2,820,100,WH,INK,10,pop(t,7.1))
    person(im,300,FOOT,1.0,mood='smile',arm=.9,**ENG);person(im,780,FOOT,1.0,mood='smile',look=-1,arm=.9,**SA)
    return im
def s9(t,T):
    im=bg(t);txt(im,'STAY OR GO?',W/2,380,120,WH,INK,12,pop(t,-0.3))
    panel(im,[110,560,520,720],GRN,40,8);txt(im,'STAY',315,640,80,WH,INK,8,pop(t,0.5))
    panel(im,[560,560,970,720],RED,40,8);txt(im,'GO HOME',765,640,70,WH,INK,8,pop(t,0.7))
    txt(im,'COMMENT BELOW',W/2,880,76,YEL,INK,8,pop(t,1.2))
    person(im,260,FOOT,1.0,mood='shock',**ENG);person(im,820,FOOT,1.0,mood='smile',look=-1,**SA)
    return im
SC=[s1,s2,s3,s4,s5,s6,s7,s8,s9]
def frame(i,t):
    T=D[i]+0.3;im=SC[i](t,T);tag(im);caption(im,i,t);return im
