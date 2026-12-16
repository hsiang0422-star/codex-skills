#!/usr/bin/env python3
"""Build static QR images locally with bundled JS encoder."""
import argparse,csv,json,subprocess,sys,re
from pathlib import Path
ENGINE=Path(__file__).with_name("qr-engine.js")

def matrix(text, level):
    command='const a=require(process.argv[1]);const fs=require("fs");process.stdout.write(JSON.stringify(a.matrix(fs.readFileSync(0,"utf8"),process.argv[2])));'
    r=subprocess.run(["node","-e",command,str(ENGINE),level],input=text,text=True,capture_output=True,check=True,timeout=30)
    return json.loads(r.stdout)

def render(text,out,level,scale):
    grid=matrix(text,level); n=len(grid)+8
    if out.suffix.lower()==".svg":
        d="".join(f"M{x+4} {y+4}h1v1h-1z" for y,row in enumerate(grid) for x,v in enumerate(row) if v)
        data=f'<svg xmlns="http://www.w3.org/2000/svg" width="{n*scale}" height="{n*scale}" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="white"/><path fill="black" d="{d}"/></svg>'
        with out.open("x",encoding="utf8") as f:f.write(data)
    elif out.suffix.lower()==".png":
        from PIL import Image,ImageDraw
        img=Image.new("RGB",(n*scale,n*scale),"white"); draw=ImageDraw.Draw(img)
        for y,row in enumerate(grid):
            for x,v in enumerate(row):
                if v: draw.rectangle(((x+4)*scale,(y+4)*scale,(x+5)*scale-1,(y+5)*scale-1),fill="black")
        with out.open("xb") as f:img.save(f,"PNG",dpi=(300,300))
    else:raise ValueError("Only .png and .svg")
    print(f"{out} ({n*scale} x {n*scale})")

def main():
    p=argparse.ArgumentParser()
    m=p.add_mutually_exclusive_group(required=True);m.add_argument("--text");m.add_argument("--input",type=Path);m.add_argument("--csv",type=Path)
    p.add_argument("--output",type=Path);p.add_argument("--directory",type=Path);p.add_argument("--level",choices=["L","M","Q","H"],default="M");p.add_argument("--scale",type=int,choices=range(4,25),default=12)
    a=p.parse_args()
    if a.csv:
        if not a.directory: p.error("--directory required")
        a.directory.mkdir(parents=True,exist_ok=True)
        with a.csv.open(encoding="utf-8-sig",newline="") as f:
            for i,row in enumerate(csv.DictReader(f),1):
                name=re.sub(r'[\\/:*?"<>|\x00-\x1f]','_',row["name"]).strip(". ")[:60] or "QR"
                render(row["content"],a.directory/f"{i:03d}-{name}.png",a.level,a.scale)
    else:
        if not a.output:p.error("--output required")
        text=a.text if a.text is not None else a.input.read_bytes().decode("utf-8-sig")
        render(text,a.output,a.level,a.scale)
if __name__=="__main__":
    try:main()
    except Exception as e:sys.exit(f"QR generation failed: {e}")
