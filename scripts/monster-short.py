"""Monster spotlight Short: a Warpath monster's painted poses, its four stats and one closing line, in the Glacier look.
Usage: python3 scripts/monster-short.py <qualia-fitness checkout> <slug> <out.mp4>"""
import json, re, subprocess, sys, tempfile, os, math
from PIL import Image, ImageDraw, ImageFont

BG=(11,22,34); SURFACE=(16,30,46); PRIMARY=(108,203,234); PL=(169,226,245); TEXT=(237,243,249); MUTED=(159,179,200); LINE=(43,95,120); GOLD=(245,158,11)
W,H,FPS,DUR=1080,1920,30,12.0
app, slug, out = sys.argv[1], sys.argv[2], sys.argv[3]
src=subprocess.run(['git','-C',app,'show','origin/main:constants/journey.ts'],capture_output=True,text=True).stdout
m=re.search(r'\{ index: (\d+), name: "([^"]+)", slug: "%s", description: "([^"]+)".*?stats: \{ strength: (\d+), defense: (\d+), resilience: (\d+), endurance: (\d+) \}, attackStat: "(\w+)", weakTo: "(\w+)"'%slug,src)
idx,name,desc,st,de,re_,en,atk,weak=m.groups(); idx=int(idx)
stats=[('Strength',int(st)),('Defense',int(de)),('Resilience',int(re_)),('Endurance',int(en))]
def font(sz,bold=True):
    for p in (['/System/Library/Fonts/Supplemental/Arial Bold.ttf'] if bold else [])+['/System/Library/Fonts/Supplemental/Arial.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
F_TOP,F_NAME,F_DESC,F_STAT,F_FOOT,F_SMALL=font(40),font(104),font(44,False),font(40),font(46),font(38,False)
poses={p:Image.open(f'{app}/assets/battle/monsters/{slug}/{p}.webp').convert('RGBA') for p in ('idle','windup','strike','hurt')}
poses={k:v.crop(v.getbbox()) for k,v in poses.items()}
S=min(min(860/v.width,820/v.height) for v in poses.values())  # one scale for every pose, so the monster keeps its size
poses={k:v.resize((int(v.width*S),int(v.height*S)),Image.LANCZOS) for k,v in poses.items()}
scale=max(s for _,s in stats)*1.15
def wrap(d,text,f,width):
    words,lines,cur=text.split(),[],''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=width: cur=t
        else: lines.append(cur); cur=w
    return lines+[cur]
base=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(base)
for y in range(H):  # soft ice glow behind the monster
    pass
glow=Image.new('L',(W,H),0); gd=ImageDraw.Draw(glow); gd.ellipse((90,430,990,1310),fill=60)
from PIL import ImageFilter
glow=glow.filter(ImageFilter.GaussianBlur(120)); base.paste(Image.new('RGB',(W,H),PRIMARY),(0,0),glow)
d=ImageDraw.Draw(base)
t=f'WARPATH   MONSTER {idx+1} OF 24'; d.text(((W-d.textlength(t,font=F_TOP))/2,120),t,font=F_TOP,fill=PRIMARY)
nf=F_NAME
while d.textlength(name.upper(),font=nf)>W-120: nf=font(nf.size-6)
d.text(((W-d.textlength(name.upper(),font=nf))/2,185),name.upper(),font=nf,fill=TEXT)
y=320
for line in wrap(d,desc+'.',F_DESC,W-200): d.text(((W-d.textlength(line,font=F_DESC))/2,y),line,font=F_DESC,fill=MUTED); y+=56
# stat card
cy=1290; d.rounded_rectangle((80,cy,W-80,cy+330),radius=28,fill=SURFACE,outline=LINE,width=3)
for i,(lab,v) in enumerate(stats):
    yy=cy+40+i*72
    d.text((120,yy),lab,font=F_STAT,fill=TEXT)
    bx,bw=420,W-80-40-420-110
    d.rounded_rectangle((bx,yy+8,bx+bw,yy+36),radius=14,fill=BG)
    d.rounded_rectangle((bx,yy+8,bx+max(28,int(bw*v/scale)),yy+36),radius=14,fill=GOLD if lab.lower()==atk else PRIMARY)
    d.text((W-80-40-d.textlength(str(v),font=F_STAT),yy),str(v),font=F_STAT,fill=TEXT)
foot1=f'It attacks with {atk.capitalize()} and is weak to {weak.capitalize()}.'
d.text(((W-d.textlength(foot1,font=F_SMALL))/2,1650),foot1,font=F_SMALL,fill=MUTED)
for j,line in enumerate(['Your team fights it together, powered','by the workouts you log.']):
    d.text(((W-d.textlength(line,font=F_FOOT))/2,1710+j*58),line,font=F_FOOT,fill=TEXT)
t2='Departure: Fitness Quest'; d.text(((W-d.textlength(t2,font=F_TOP))/2,1840),t2,font=F_TOP,fill=PRIMARY)
# timeline of poses
def pose_at(t):
    seq=[(3.2,'idle'),(3.6,'windup'),(4.2,'strike'),(5.6,'idle'),(6.0,'windup'),(6.6,'strike'),(7.4,'hurt'),(99,'idle')]
    for end,p in seq:
        if t<end: return p
tmp=tempfile.mkdtemp()
n=int(DUR*FPS)
for i in range(n):
    t=i/FPS; p=pose_at(t); im=poses[p]
    dx=-40 if p=='strike' else (int(10*math.sin(t*60)) if p=='hurt' else 0)
    dy=int(8*math.sin(t*2.2)) if p=='idle' else 0
    fr=base.copy(); fr.paste(im,((W-im.width)//2+dx, 430+(860-im.height)//2+dy),im)
    a=min(1,t/0.4); 
    if a<1: fr=Image.blend(Image.new('RGB',(W,H),BG),fr,a)
    fr.save(f'{tmp}/{i:04d}.jpg',quality=92)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{tmp}/%04d.jpg','-ss','2','-i',f'{app}/assets/sounds/battle/music.mp3',
  '-t',str(DUR),'-af',f'afade=t=in:d=0.5,afade=t=out:st={DUR-1.2}:d=1.2,volume=0.8','-c:v','libx264','-pix_fmt','yuv420p','-preset','slow','-crf','20','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',out],check=True)
base_cover=base.copy(); im=poses['idle']; base_cover.paste(im,((W-im.width)//2,430+(860-im.height)//2),im); base_cover.save(out.replace('.mp4','-cover.jpg'),quality=90)
print(json.dumps({'slug':slug,'name':name,'n':idx+1,'desc':desc,'stats':dict(stats),'attack':atk,'weak':weak}))
