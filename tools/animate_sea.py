from pathlib import Path
import hashlib
import json
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCES = {
    "day": "asset-9399c062e80e128d.jpg",
    "dusk": "asset-4f837210e6c973fc.webp",
    "night": "asset-bcfb7c9efde97124.webp",
}
# Conservative outline inside the shared shoreline, in normalized coordinates.
# A feathered mask leaves the shore, sky, rocks and vegetation stationary.
WATER = [(0.17,.164),(1,.164),(1,.925),(.90,.916),(.77,.895),
         (.65,.867),(.59,.838),(.49,.815),(.39,.780),(.29,.741),
         (.20,.696),(.15,.658),(.11,.613),(.105,.574),(.115,.549),
         (.145,.522),(.21,.493),(.28,.465),(.33,.443),(.34,.425),
         (.30,.408),(.24,.387),(.20,.365),(.20,.350),(.25,.328),
         (.35,.304),(.46,.288),(.60,.274),(.75,.258),(.89,.250),
         (.99,.243),(.99,.167),(.76,.167),(.66,.214),(.52,.202),
         (.38,.188),(.24,.174)]
# Draw as two regions: sea in the bay and open water above the headland.
BAY = [(1,.248),(1,.923),(.90,.915),(.77,.891),(.65,.863),
       (.59,.835),(.49,.810),(.39,.775),(.29,.736),(.20,.690),
       (.15,.652),(.11,.605),(.108,.573),(.12,.550),(.15,.524),
       (.21,.495),(.28,.465),(.33,.442),(.34,.425),(.30,.407),
       (.24,.386),(.20,.365),(.20,.350),(.25,.328),(.35,.304),
       (.46,.288),(.60,.274),(.75,.258),(.89,.250)]
OPEN = [(.22,.166),(1,.166),(1,.235),(.93,.224),(.78,.208),
        (.62,.194),(.47,.183),(.32,.171)]

def animate(source, target):
    im = Image.open(source).convert("RGB")
    # Original day art is 720 x 1290; use that display density for all themes.
    w = min(720, im.width)
    h = round(im.height * w / im.width)
    im = im.resize((w,h), Image.Resampling.LANCZOS)
    mask = Image.new("L", (w,h), 0)
    d = ImageDraw.Draw(mask)
    for poly in (BAY,OPEN):
        d.polygon([(round(x*(w-1)), round(y*(h-1))) for x,y in poly], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(5))
    m = np.asarray(mask, dtype=np.float32)/255
    src = np.asarray(im, dtype=np.float32)
    y,x = np.mgrid[:h,:w].astype(np.float32)
    # Smaller waves toward the horizon; periodic phase ensures a seamless loop.
    depth = np.clip((y/h-.16)/.70,0,1)
    amp = .65 + 2.6*depth
    p = x*.032+y*.056
    q = x*.061-y*.024
    frames = []
    count = 72
    for i in range(count):
        t = 2*math.pi*i/count
        dx = amp*(.76*np.sin(p-t)+.24*np.sin(q+2*t))
        dy = amp*(.48*np.sin(p-t+.8)+.20*np.cos(q+t))
        xx = np.clip(x+dx*m,0,w-1.001)
        yy = np.clip(y+dy*m,0,h-1.001)
        x0 = xx.astype(np.int32); y0 = yy.astype(np.int32)
        x1 = np.minimum(x0+1,w-1); y1 = np.minimum(y0+1,h-1)
        ax = (xx-x0)[...,None]; ay=(yy-y0)[...,None]
        wave = (src[y0,x0]*(1-ax)+src[y0,x1]*ax)*(1-ay)+(src[y1,x0]*(1-ax)+src[y1,x1]*ax)*ay
        # A restrained traveling shimmer, confined to the same water mask.
        wave += (m*(.7+depth*.8)*np.sin(p*.7-2*t))[...,None]
        arr = np.clip(np.rint(wave),0,255).astype(np.uint8)
        frames.append(Image.fromarray(arr))
    frames[0].save(target, "WEBP", save_all=True, append_images=frames[1:],
        duration=83, loop=0, quality=73, method=4, minimize_size=True)
    with Image.open(target) as check:
        assert check.is_animated and check.n_frames == count and check.info.get("loop")==0
        assert check.size==(w,h)
    print(target.name, target.stat().st_size, "bytes", w,h,count,"frames")

def main():
    manifest_path = ROOT / "assets-manifest.json"
    manifest = json.loads(manifest_path.read_text())
    css = ROOT / "style.css"
    js = ROOT / "game.js"
    css_text = css.read_text()
    js_text = js.read_text()
    for key, name in SOURCES.items():
        output = "sea-" + key + ".webp"
        target = ASSETS / output
        animate(ASSETS/name, target)
        raw=target.read_bytes()
        manifest[output]={"mime":"image/webp","bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
        css_text=css_text.replace("assets/"+name,"assets/"+output) if key=="day" else css_text
        # Replace only the default map, leaving shop backgrounds intact.
        old=key+':"assets/'+name+'"'
        new=key+':"assets/'+output+'"'
        if old not in js_text and new not in js_text:
            raise RuntimeError("Missing default background: "+key)
        js_text=js_text.replace(old,new)
    old='var rnV=ruined(S),useV=!rnV&&!(S.bg&&BGS[S.bg]);'
    new='var rnV=ruined(S),defaultSea=!rnV&&!(S.bg&&BGS[S.bg]),useV=false;'
    if old in js_text:
        js_text=js_text.replace(old,new,1)
        js_text=js_text.replace('ambSet(useV?"n":rnV?"r":null)','ambSet(defaultSea?"n":rnV?"r":null)',1)
    elif new not in js_text:
        raise RuntimeError("Missing applyBgCss anchor")
    old='function visVid(v,ruin){\n  var st=$("vstage");if(!st)return;'
    new='function visVid(v,ruin){\n  var st=$("vstage");if(!st||!ruin)return;'
    if old in js_text:
        js_text=js_text.replace(old,new,1)
    elif new not in js_text:
        raise RuntimeError("Missing visVid anchor")
    css.write_text(css_text)
    js.write_text(js_text)
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")

if __name__=="__main__":
    main()
