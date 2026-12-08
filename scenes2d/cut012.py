import json, subprocess, sys
sys.path.insert(0,'/home/claude/tlm2/pipeline')
import fx
from io import BytesIO
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
W,H,FPS=1080,1920,30
Q="/home/claude/tlm2/queue/012_el_chapo/"
spec=json.load(open("/home/claude/tlm2/specs/012_el_chapo.json")); tm=json.load(open(Q+"timing.json"))["phrase_times"]
caps=[(a,b+0.2,ph.get("cap",ph["say"])) for (a,b),ph in zip(tm,spec["phrases"])]
CUTS=[("tunnel",12.8,19.8),("hideout",24.8,33.0),("highway",53.2,59.0)]
fc=fx.font("courierb",50); fh=fx.font("anton",44)
def deco(c,T):
    d=ImageDraw.Draw(c)
    d.text((70,150),"CASE FILE 012",font=fh,fill=fx.RED); r="THE LAST MISTAKE"
    d.text((W-70-fh.getbbox(r)[2],150),r,font=fh,fill=fx.PAPER)
    d.line([(70,222),(W-70,222)],fill=fx.PAPER,width=4); d.line([(70,232),(W-70,232)],fill=fx.PAPER,width=1)
    text=next((x for (a,b,x) in caps if a<=T<b),"")
    if text:
        lines=fx.wrap(text,fc,880); lh=64; y0=1480-lh*len(lines)/2
        for i,ln in enumerate(lines):
            bw=fc.getlength(ln); x=(W-bw)/2; y=y0+i*lh
            d.rectangle([x-18,y-6,x+bw+18,y+lh-4],fill=(20,18,16)); d.text((x,y),ln,font=fc,fill=fx.PAPER)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--allow-file-access-from-files"])
    for sc,t0,t1 in CUTS:
        out=f"/tmp/cut_{sc}.mp4"
        enc=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","12","-preset","medium","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
        pg=b.new_page(viewport={"width":W,"height":H}); pg.goto(f"file:///home/claude/tlm3d/chapo2d.html#{sc}"); pg.wait_for_function("window.done===true")
        n=round((t1-t0)*FPS)
        for i in range(n):
            t=i/FPS; pg.evaluate(f"render({t})"); c=Image.open(BytesIO(pg.screenshot(type="png"))).convert("RGBA")
            deco(c,t0+t); enc.stdin.write(c.convert("RGB").tobytes())
        enc.stdin.close(); enc.wait(); pg.close(); print(sc,n,"frames")
    b.close()
