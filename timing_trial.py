"""Produce an original, local-only timing puzzle. Requires Pillow, FFmpeg and ffprobe."""
from pathlib import Path
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave
from array import array
from PIL import Image, ImageDraw, ImageFont
from verify import check

FPS, W, H = 30, 720, 1280
INK, GOLD, PAPER, RED, SEA = "#181824", "#f5bf63", "#fff1ce", "#ec634d", "#6dd2c2"
HOOKS = {"question": "Which circle hits harder?", "answer": "The smaller circle wins."}
SHEET = [{"id": name, "start_ms": start, "end_ms": end} for name, start, end in
         [("opening",0,2000), ("wide",2000,5000), ("focused",5000,8000), ("reveal",8000,11000)]]


def frame(index, hook, fonts):
    t = index/FPS
    im = Image.new("RGB", (W,H), INK)
    d = ImageDraw.Draw(im)
    def label(y, text, size, color=PAPER, x=360):
        if d.textlength(text, font=fonts[size]) >= (W-90 if x==360 else 260):
            raise ValueError("Label overflow")
        d.text((x,y),text,font=fonts[size],fill=color,anchor="mm")
    for x in range(0, W, 48):
        d.line((x,320,x,900),fill="#232331")
    for y in range(320,900,48):
        d.line((0,y,W,y),fill="#232331")
    label(167,"TIMING   /   01",26,GOLD)
    label(244,HOOKS[hook] if t<2 else "Same target. Two moves.",44)
    for side,(cx,r,col,start,wind,power) in enumerate([(192,136,SEA,2,.5,9),(528,54,RED,5,1.5,59)]):
        age=t-start
        hit=age>=wind
        q=min(1,max(0,age/wind))
        label(376,["Wide","Focused"][side],36,col,cx)
        d.ellipse((cx-r,602-r,cx+r,602+r),outline=col,width=3)
        d.arc((cx-r-9,593-r,cx+r+9,611+r),-90, -90+360*q,fill=GOLD,width=7)
        if hit:
            fade=max(0,1-(age-wind)*1.8)
            for i in range(12):
                a=i*math.pi/6
                dx,dy=math.cos(a),math.sin(a)
                dist=(1-fade)*r
                if fade:
                    d.line((cx+dx*dist,602+dy*dist,cx+dx*(dist+34*fade),602+dy*(dist+34*fade)),fill=col,width=6)
        bounce=math.sin(min(1,max(0,age-wind)*3)*math.pi)*18
        y=602-bounce
        d.polygon([(cx,y-21),(cx+17,y),(cx,y+21),(cx-17,y)],fill=PAPER)
        label(822,f"{power} dmg" if hit else ("Charging" if age>0 else "Ready"),36,col,cx)
        label(874,f"{wind:.1f}s",26,PAPER,cx)
    label(971, "Less room to miss." if t>=8 else ("Wait for the strike." if t>=2 else "Watch the gold ring."),36)
    label(1030,"Which would you dodge?" if t>=8 else "Illustrative combat values",26,GOLD)
    d.rectangle((65,1102,65+590*(index+1)/(FPS*11),1106), fill=GOLD)
    return im


def sound(path):
    samples=array("h",[0])*(44100*11)
    for start,hz in [(0,440),(2,330),(2.5,550),(5,330),(5.5,440),(6,550),(6.5,880),(8,660)]:
        for j in range(17640):
            u=j/44100
            samples[int(44100*start)+j] += int(7500*min(1,u*80)*math.exp(-11*u)*math.sin(2*math.pi*hz*u))
    if sys.byteorder!="little":
        samples.byteswap()
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,44100,0,"NONE","NONE"))
        f.writeframes(samples.tobytes())


def render(folder, font, hook):
    frames=check(SHEET)*FPS//1000
    fonts={s:ImageFont.truetype(str(font),s) for s in (26,36,44)}
    target=Path(folder)/f"{hook}.mp4"
    if target.exists():
        raise FileExistsError("Choose a new trial directory")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        audio=Path(tmp)/"audio.wav"
        movie=Path(tmp)/target.name
        sound(audio)
        args=["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","720x1280","-r",
              str(FPS),"-i","-","-i",str(audio),"-c:v","libx264","-threads","2","-preset","veryfast",
              "-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(movie)]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
            for i in range(frames):
                proc.stdin.write(frame(i,hook,fonts).tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("Encoding failed")
        streams=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(movie)]))["streams"]
        if len(streams)!=2 or streams[0]["nb_frames"]!=str(frames) or streams[1]["codec_type"]!="audio":
            raise RuntimeError("Incomplete cut")
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(movie),"-f","null","-"],check=True)
        with movie.open("rb") as source, target.open("xb") as dest:
            shutil.copyfileobj(source,dest)
    return hashlib.sha256(target.read_bytes()).hexdigest()


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("font",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    for hook in HOOKS:
        print(hook,render(args.output,args.font,hook))
