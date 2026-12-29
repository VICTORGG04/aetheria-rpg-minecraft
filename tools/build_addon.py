#!/usr/bin/env python3
"""Gera o addon Aetheria RPG v2.0 (Mobile Touch Edition) e empacota .mcpack + .mcaddon oficiais.

Uso: python3 tools/build_addon.py
Saídas:
  - AetheriaRPG_BP/ e AetheriaRPG_RP/ (pastas prontas p/ desenvolvimento ou com.mojang)
  - AetheriaRPG_BP.mcpack e AetheriaRPG_RP.mcpack (pacotes individuais com manifest.json na raiz)
  - AetheriaRPG.mcaddon (pacote composto oficial Microsoft contendo os dois .mcpack)
"""
import json, math, random, shutil, subprocess, sys, uuid, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BP = ROOT / "AetheriaRPG_BP"
RP = ROOT / "AetheriaRPG_RP"
NS = uuid.UUID("12345678-1234-5678-1234-567812345678")

def uid4(name: str) -> str:
    """Gera UUIDv4 determinístico compatível com validadores estritos RFC 4122 (Bedrock/iOS)."""
    b = bytearray(uuid.uuid5(NS, "aetheria-v4-" + name).bytes)
    b[6] = (b[6] & 0x0F) | 0x40  # version 4
    b[8] = (b[8] & 0x3F) | 0x80  # variant RFC 4122
    return str(uuid.UUID(bytes=bytes(b)))

def wjson(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def save(img, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return path

def R(d, box, fill, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)

def P(d, pts, fill, outline=None):
    d.polygon(pts, fill=fill, outline=outline)

# ---------------------------------------------------------------- textures base
def sword_img(blade, edge, gem):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P(d, [(22,2),(27,4),(12,19),(8,15)], blade)
    P(d, [(22,2),(27,4),(24,7),(20,5)], edge)
    P(d, [(8,15),(12,19),(9,19),(7,17)], edge)
    P(d, [(6,17),(13,24),(11,26),(4,19)], "#c9971c")
    R(d, [7,21,10,27], "#6d4318")
    d.ellipse([6,26,11,31], fill=gem)
    return im

def staff_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [14,9,18,31], "#6d4318"); R(d, [15,9,17,31], "#8a5a24")
    d.ellipse([8,1,24,17], fill="#35d3f2", outline="#b9f4ff", width=2)
    d.ellipse([12,4,17,9], fill="#e8fbff")
    P(d, [(9,13),(6,19),(11,16)], "#c9971c"); P(d, [(23,13),(26,19),(21,16)], "#c9971c")
    return im

def bow_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc([5,3,27,29], start=115, end=425, fill="#7a4a21", width=3)
    d.arc([5,3,27,29], start=130, end=410, fill="#a9713a", width=1)
    d.line([(8,6),(8,26)], fill="#e8e8e8", width=1)
    d.line([(8,16),(27,16)], fill="#8a5a24", width=2)
    P(d, [(27,16),(22,13),(22,19)], "#cfd8dc")
    return im

def armor_img(kind, M="#7fd8f7", Md="#3fa7c9", Ml="#c9f2ff"):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "helmet":
        P(d, [(7,24),(7,13),(11,6),(21,6),(25,13),(25,24)], M)
        R(d, [7,19,25,24], Md); R(d, [13,14,19,19], "#10242e")
        R(d, [10,7,22,10], Ml); R(d, [15,10,17,18], Ml)
    elif kind == "chestplate":
        P(d, [(10,4),(22,4),(27,8),(24,15),(21,20),(21,29),(11,29),(11,20),(8,15),(5,8)], M)
        R(d, [11,20,21,29], Md); R(d, [14,8,18,13], "#7b2d8e"); R(d, [8,12,24,15], Ml)
    else:
        P(d, [(7,5),(14,5),(14,19),(24,23),(24,29),(7,29)], M)
        P(d, [(18,5),(25,5),(25,19),(28,24),(28,29),(18,29)], Md)
        R(d, [7,25,24,29], Md)
    return im

def ingot_img(raw=False, small=False):
    s = 32; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if raw:
        P(d, [(8,22),(6,12),(14,6),(24,8),(27,18),(22,25)], "#5f7482", "#33424e")
        for pts in [[(13,8),(17,4),(19,11)],[(19,12),(24,9),(24,18)],[(10,15),(6,12),(9,21)]]:
            P(d, pts, "#7fd8f7")
        return im
    y0, y1 = (14, 24) if small else (10, 26)
    P(d, [(10,y1),(13,y0),(19,y0),(22,y1)], "#7fd8f7")
    P(d, [(13,y0),(19,y0),(20,y0+3),(12,y0+3)], "#c9f2ff")
    P(d, [(10,y1),(13,y0),(14,y0+3),(12,y1)], "#3fa7c9")
    return im

def rune_img(color, glyph):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [5,5,27,27], "#3d3d47", "#14141a", 2); R(d, [8,8,24,24], "#55555f")
    if glyph == "bolt":
        P(d, [(18,8),(11,17),(16,17),(13,24),(21,14),(16,14)], color)
    elif glyph == "flame":
        P(d, [(16,7),(21,15),(20,23),(16,25),(12,23),(11,15),(14,12)], color)
        d.ellipse([14,17,18,22], fill="#fff3c4")
    elif glyph == "cross":
        R(d, [14,9,18,23], color); R(d, [9,14,23,18], color)
    else:
        P(d, [(16,7),(19,11),(17,20),(15,20),(13,11)], color); R(d, [12,20,20,22], color)
    return im

def scroll_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [7,8,25,26], "#ecd9a8", "#a9824a", 2)
    d.ellipse([4,6,11,13], fill="#f7ead0", outline="#a9824a"); d.ellipse([21,21,28,28], fill="#f7ead0", outline="#a9824a")
    for y in (13,17,21): d.line([(11,y),(21,y)], fill="#8a6b35", width=2)
    R(d, [14,6,18,12], "#b91f2e")
    return im

def amulet_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc([6,2,26,22], start=20, end=160, fill="#e8c33c", width=3)
    P(d, [(16,12),(23,18),(16,29),(9,18)], "#9b3df0", "#e3b8ff")
    P(d, [(16,15),(19,18),(16,23),(13,18)], "#d9a8ff")
    return im

def charm_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([4,4,28,28], fill="#123b3f", outline="#7fd8f7", width=3)
    P(d, [(18,8),(11,17),(16,17),(13,24),(21,14),(16,14)], "#5dff8f")
    return im

def totem_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [9,9,23,29], "#4a4a58", "#14141a", 2); R(d, [12,12,20,18], "#66667a")
    d.ellipse([12,14,15,17], fill="#ffd23c"); d.ellipse([17,14,20,17], fill="#ffd23c")
    R(d, [13,21,19,23], "#14141a")
    P(d, [(9,9),(12,3),(16,8),(20,3),(23,9)], "#e8c33c")
    return im

def umbral_totem_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [9,9,23,29], "#241239", "#0a0616", 2); R(d, [12,12,20,18], "#3d1d66")
    d.ellipse([12,14,15,17], fill="#ff3b78"); d.ellipse([17,14,20,17], fill="#ff3b78")
    R(d, [13,21,19,23], "#0a0616")
    P(d, [(9,9),(12,2),(16,8),(20,2),(23,9)], "#9b3df0")
    return im

def companion_charm_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([4,4,28,28], fill="#3a2a12", outline="#ffd23c", width=3)
    d.ellipse([13,15,19,21], fill="#ffd23c")
    for (x,y) in [(8,10),(12,7),(20,7),(24,10)]:
        d.ellipse([x,y,x+4,y+5], fill="#ffd23c")
    return im

def wand_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(10,28),(22,10)], fill="#6d4318", width=4); d.line([(10,28),(22,10)], fill="#8a5a24", width=2)
    d.ellipse([19,2,29,12], fill="#b388ff", outline="#efe4ff", width=2)
    d.ellipse([22,4,25,7], fill="#ffffff")
    return im

def orb_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([4,4,28,28], fill="#3a2a12", outline="#ffd23c", width=3)
    d.ellipse([8,8,24,24], fill="#7b2d8e")
    P(d, [(13,11),(22,16),(13,21)], "#ffd23c")
    return im

def ingot_color_img(main_c, light_c, dark_c):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P(d, [(10,26),(13,10),(19,10),(22,26)], main_c)
    P(d, [(13,10),(19,10),(20,13),(12,13)], light_c)
    P(d, [(10,26),(13,10),(14,13),(12,26)], dark_c)
    return im

def raw_color_img(base_c, edge_c, gem_c):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P(d, [(8,22),(6,12),(14,6),(24,8),(27,18),(22,25)], base_c, edge_c)
    for pts in [[(13,8),(17,4),(19,11)],[(19,12),(24,9),(24,18)],[(10,15),(6,12),(9,21)]]:
        P(d, pts, gem_c)
    return im

def amber_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P(d, [(16,4),(25,10),(23,23),(16,28),(9,23),(7,10)], "#ffb02e", "#b96a00")
    P(d, [(16,4),(20,12),(16,28),(12,12)], "#ffd23c")
    d.ellipse([13,10,17,14], fill="#fff3c4")
    return im

def axe_img(blade_c="#bfeaff", edge_c="#3fa7c9", handle_c="#6d4318"):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(5,27),(21,7)], fill=handle_c, width=4)
    P(d, [(16,3),(28,3),(29,15),(20,17),(15,9)], blade_c, edge_c)
    return im

def backpack_img(cloth_c="#8c5832", trim_c="#5a361b", clip_c="#d4a03a"):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [6,7,25,27], cloth_c, trim_c, 2)
    R(d, [5,6,26,13], cloth_c, trim_c, 2)
    R(d, [10,16,21,24], trim_c, clip_c, 1)
    R(d, [14,12,17,16], clip_c)
    R(d, [3,15,6,23], trim_c, clip_c, 1)
    R(d, [25,15,28,23], trim_c, clip_c, 1)
    R(d, [12,3,19,7], trim_c, clip_c, 1)
    return im

def hammer_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [15,5,17,28], "#6d4318")
    R(d, [5,4,27,13], "#c7d0d8", "#74828c", 2); R(d, [5,7,27,9], "#e8eef2")
    d.ellipse([13,15,19,20], fill="#ffd23c")
    return im

def lira_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc([7,5,25,27], start=200, end=520, fill="#e8c33c", width=4)
    for x in (12,16,20): d.line([(x,9),(x,21)], fill="#e8e8e8", width=1)
    d.ellipse([13,20,19,26], fill="#ffb02e", outline="#b96a00")
    return im

def staff2_img(orb_c, glow_c):
    im = staff_img(); d = ImageDraw.Draw(im)
    d.ellipse([8,1,24,17], fill=orb_c, outline=glow_c, width=2)
    return im

ACO = ("#b9c4cc", "#74828c", "#e8eef2")
RUNICA = ("#9b3df0", "#5b2d90", "#d9b8ff")
ABISMO = ("#2b2140", "#17102a", "#9b3df0")

def guide_img():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [7,4,26,28], "#5b2d90", "#2a1245", 2); R(d, [14,4,17,28], "#3d1d66")
    P(d, [(20,10),(24,15),(20,22),(16,15)], "#7fd8f7")
    for y in (12,17,22): d.line([(9,y),(13,y)], fill="#e8e8e8", width=1)
    return im

def make_map_img():
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [0,0,255,255], "#e8d29a"); R(d, [8,8,247,247], "#d9bd7d", "#8a6b35", 3)
    island = [(40,70),(90,30),(150,38),(185,80),(205,130),(180,190),(120,225),(65,210),(35,150)]
    P(d, island, "#6fa84f")
    P(d, [(50,90),(95,55),(140,70),(170,110),(160,150),(100,175),(55,150)], "#8fca67")
    river = [(128,220),(120,175),(140,140),(118,105),(135,70),(150,45)]
    d.line(river, fill="#3f8fd2", width=7, joint="curve")
    for (x,y) in [(75,95),(92,78),(70,120)]:
        P(d, [(x,y+18),(x+11,y),(x+22,y+18)], "#8d9399"); P(d, [(x+7,y+7),(x+11,y),(x+15,y+7)], "#ffffff")
    d.ellipse([118,118,140,140], fill="#f7ead0", outline="#8a6b35", width=3); d.line([(129,122),(129,138)], fill="#8a6b35", width=3)
    P(d, [(168,58),(176,48),(184,58),(176,68)], "#e03131"); d.line([(172,52),(180,62)], fill="#ffffff", width=3); d.line([(180,52),(172,62)], fill="#ffffff", width=3)
    for (x,y) in [(62,168),(78,176),(58,184)]:
        P(d, [(x,y),(x+7,y-12),(x+14,y)], "#7fd8f7", "#2b6b82")
    d.text((18,222), "REINO DE AETHERIA", fill="#6b4e1e")
    return im

def poster_img():
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(512):
        t = i / 512; c = (int(18+40*t), int(28+70*t), int(70+90*t))
        d.line([(0,i),(512,i)], fill=c)
    d.ellipse([400,50,470,120], fill="#ffe9a8")
    P(d, [(0,340),(130,200),(260,340)], "#2c3e50"); P(d, [(180,360),(330,190),(512,360)], "#243447")
    P(d, [(96,232),(130,200),(164,232),(140,240),(130,228),(118,240)], "#eaf6ff")
    R(d, [210,300,300,470], "#5d6d7e"); R(d, [228,330,282,390], "#7f8c9b")
    d.ellipse([242,306,254,318], fill="#ff3b30"); d.ellipse([258,306,270,318], fill="#ff3b30")
    R(d, [180,350,215,450], "#4b5a68"); R(d, [295,350,330,450], "#4b5a68")
    P(d, [(235,275),(255,235),(275,275)], "#7fd8f7")
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    except Exception: font = ImageFont.load_default()
    d.text((66,18), "AETHERIA", fill="#ffffff", font=font, stroke_width=2, stroke_fill="#10242e")
    try: font2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except Exception: font2 = font
    d.text((74,452), "RPG v4.0 • MOBILE EDITION", fill="#bfe9ff", font=font2)
    return im

def ore_img(base, speck, seeded=7):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [0,0,15,15], base)
    rnd = random.Random(seeded)
    for _ in range(34):
        x, y = rnd.randrange(16), rnd.randrange(16); R(d, [x,y,x,y], speck)
    for _ in range(6):
        x, y = rnd.randrange(14), rnd.randrange(15); R(d, [x,y,x+1,y], "#ffffff")
    return im

def metal_block_img():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [0,0,15,15], "#6fc3e8"); R(d, [0,0,15,2], "#c9f2ff"); R(d, [0,13,15,15], "#3fa7c9")
    R(d, [3,3,12,12], "#8fd8f7", "#2b6b82"); R(d, [7,7,8,8], "#10242e")
    return im

def runestone_img():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R(d, [0,0,15,15], "#34224d")
    for y in (4,9,14): d.line([(0,y),(15,y)], fill="#1d1230", width=1)
    rnd = random.Random(11)
    for _ in range(22):
        x, y = rnd.randrange(16), rnd.randrange(16); R(d, [x,y,x,y], "#b388ff")
    P(d, [(8,3),(10,7),(8,12),(6,7)], "#7fd8f7")
    return im

# --- entity textures base (substituídas por arte.py 128x128) ---
def face_uv(ox, oy, w, h, dep):
    return {"up":[ox+dep,oy,w,dep], "down":[ox+dep+w,oy,w,dep],
            "west":[ox,oy+dep,dep,h], "north":[ox+dep,oy+dep,w,h],
            "east":[ox+dep+w,oy+dep,dep,h], "south":[ox+2*dep+w,oy+dep,w,h]}

def paint_uv(d, uv, color):
    x,y,w,h = uv; R(d, [x,y,x+w-1,y+h-1], color)

def entity_texture(pal, ts=1, regions=None):
    S = 64*ts; im = Image.new("RGBA", (S,S), (0,0,0,0)); d = ImageDraw.Draw(im)
    R(d, [0,0,S-1,S-1], pal["skin"])
    for f,uv in regions["head"].items(): paint_uv(d, uv, pal["hair"] if f=="up" else pal["skin"])
    x,y,w,h = regions["head"]["north"]
    R(d,[x+1*ts,y+3*ts,x+2*ts,y+4*ts],pal["eye"]); R(d,[x+5*ts,y+3*ts,x+6*ts,y+4*ts],pal["eye"])
    R(d,[x+3*ts,y+6*ts,x+4*ts,y+6*ts],pal.get("mouth","#3a2415"))
    if pal.get("beard"):
        R(d,[x+2*ts,y+5*ts,x+5*ts,y+7*ts],pal["beard"])
    for f,uv in regions["body"].items(): paint_uv(d, uv, pal["cloth"])
    x,y,w,h = regions["body"]["north"]; R(d,[x+3*ts,y+4*ts,x+4*ts,y+7*ts],pal["accent"])
    for arm in ("rArm","lArm"):
        for f,uv in regions[arm].items():
            paint_uv(d, uv, pal["cloth"])
            if f not in ("up","down"):
                ax,ay,aw,ah = uv; R(d,[ax,ay+ah//2,ax+aw-1,ay+ah-1],pal["skin"])
    for leg in ("rLeg","lLeg"):
        for f,uv in regions[leg].items():
            paint_uv(d, uv, pal["pants"])
            if f not in ("up","down"):
                ax,ay,aw,ah = uv; R(d,[ax,ay+ah-2*ts,ax+aw-1,ay+ah-1],pal["boots"])
    return im

def humanoid_geometry(identifier, s, ts):
    hu = {"head":(0,0,8,8,8), "body":(32,0,8,12,6), "rArm":(0,32,4,12,4),
          "lArm":(16,32,4,12,4), "rLeg":(32,32,4,12,4), "lLeg":(48,32,4,12,4)}
    reg = {}
    for k,(ox,oy,w,h,dep) in hu.items():
        reg[k] = face_uv(int(ox*ts), int(oy*ts), int(w*ts), int(h*ts), int(dep*ts))
    def cube(origin, size, key):
        return {"origin":[round(origin[0]*s,2),round(origin[1]*s,2),round(origin[2]*s,2)],
                "size":[round(size[0]*s,2),round(size[1]*s,2),round(size[2]*s,2)],
                "uv":reg[key]}
    bones = [
        {"name":"root","pivot":[0,0,0]},
        {"name":"body","parent":"root","pivot":[0,12*s,0],"cubes":[cube((-4,12,-3),(8,12,6),"body")]},
        {"name":"head","parent":"body","pivot":[0,24*s,0],"cubes":[cube((-4,24,-4),(8,8,8),"head")]},
        {"name":"hat","parent":"head","pivot":[0,24*s,0]},
        {"name":"rightArm","parent":"body","pivot":[-5*s,22*s,0],"cubes":[cube((-7,12,-2),(4,12,4),"rArm")]},
        {"name":"leftArm","parent":"body","pivot":[5*s,22*s,0],"cubes":[cube((3,12,-2),(4,12,4),"lArm")]},
        {"name":"rightLeg","parent":"root","pivot":[-1.9*s,12*s,0],"cubes":[cube((-3.9,0,-2),(4,12,4),"rLeg")]},
        {"name":"leftLeg","parent":"root","pivot":[1.9*s,12*s,0],"cubes":[cube((-0.1,0,-2),(4,12,4),"lLeg")]},
        {"name":"rightItem","parent":"rightArm","pivot":[-6*s,10*s,0]},
        {"name":"leftItem","parent":"leftArm","pivot":[6*s,10*s,0]}]
    geo = {"format_version":"1.16.0","minecraft:geometry":[
        {"description":{"identifier":identifier,"texture_width":64*ts,"texture_height":64*ts,
                        "visible_bounds_width":4,"visible_bounds_height":5,"visible_bounds_offset":[0,1.2,0]},
         "bones":bones}]}
    return geo, reg

# ------------------------------------------------------------------- items
ITEM_TEX = {}
def reg_item(key, img): ITEM_TEX[key] = img

def init_item_textures():
    reg_item("mithril_sword", sword_img("#bfeaff","#ffffff","#7fd8f7"))
    reg_item("runeblade", sword_img("#c39bff","#efe4ff","#9b3df0"))
    reg_item("mage_staff", staff_img())
    reg_item("twilight_bow", bow_img())
    reg_item("mithril_helmet", armor_img("helmet"))
    reg_item("mithril_chestplate", armor_img("chestplate"))
    reg_item("mithril_boots", armor_img("boots"))
    reg_item("mithril_ingot", ingot_img())
    reg_item("mithril_nugget", ingot_img(small=True))
    reg_item("raw_mithril", ingot_img(raw=True))
    reg_item("rune_speed", rune_img("#35d3f2","bolt"))
    reg_item("rune_power", rune_img("#ff5a4d","blade"))
    reg_item("rune_vitality", rune_img("#5dff8f","cross"))
    reg_item("rune_flame", rune_img("#ffa02e","flame"))
    reg_item("class_scroll", scroll_img())
    reg_item("ability_amulet", amulet_img())
    reg_item("performance_charm", charm_img())
    reg_item("aetheria_guide", guide_img())
    reg_item("ancestral_totem", totem_img())
    reg_item("umbral_totem", umbral_totem_img())
    reg_item("companion_charm", companion_charm_img())
    reg_item("varinha_simples", wand_img())
    reg_item("aco_sword", sword_img("#c7d0d8", "#ffffff", "#8a5a24"))
    reg_item("lamina_do_abismo", sword_img("#3b2d5c", "#9b3df0", "#ff3b78"))
    reg_item("animator_orb", orb_img())
    reg_item("aco_helmet", armor_img("helmet", *ACO)); reg_item("aco_chestplate", armor_img("chestplate", *ACO)); reg_item("aco_boots", armor_img("boots", *ACO))
    reg_item("runica_helmet", armor_img("helmet", *RUNICA)); reg_item("runica_chestplate", armor_img("chestplate", *RUNICA)); reg_item("runica_boots", armor_img("boots", *RUNICA))
    reg_item("elmo_do_abismo", armor_img("helmet", *ABISMO)); reg_item("manto_sombrio", armor_img("chestplate", *ABISMO))
    reg_item("aco_ingot", ingot_color_img("#c7d0d8", "#e8eef2", "#74828c"))
    reg_item("raw_aco", raw_color_img("#8a7a68", "#5d4f42", "#e08a3c"))
    reg_item("adamantita_ingot", ingot_color_img("#9b6df0", "#d9b8ff", "#5b2d90"))
    reg_item("raw_adamantita", raw_color_img("#4a4157", "#2c2438", "#b388ff"))
    reg_item("ambar", amber_img())
    reg_item("adamantita_sword", sword_img("#c9a8ff", "#efe4ff", "#9b3df0"))
    reg_item("adamantita_helmet", armor_img("helmet", "#9b6df0", "#5b2d90", "#d9b8ff"))
    reg_item("adamantita_chestplate", armor_img("chestplate", "#9b6df0", "#5b2d90", "#d9b8ff"))
    reg_item("adamantita_boots", armor_img("boots", "#9b6df0", "#5b2d90", "#d9b8ff"))
    reg_item("machado_do_guerreiro", axe_img())
    reg_item("martelo_do_paladino", hammer_img())
    reg_item("punhal_carmesim", sword_img("#ff8a7a", "#ffe4de", "#e03131"))
    reg_item("adaga_do_assassino", sword_img("#5d6d7e", "#cfd8dc", "#263238"))
    reg_item("cajado_sombrio", staff2_img("#9b3df0", "#d9b8ff"))
    reg_item("lira_do_bardo", lira_img())
    reg_item("aetheria_map", make_map_img())
    # --- Novos itens v2.0 (Fenda Arcana, Forja Rúnica e Arconte do Eclipse) ---
    reg_item("rift_crystal", amber_img())
    reg_item("eclipse_sigil", umbral_totem_img())
    reg_item("runic_hammer", hammer_img())
    reg_item("celestial_blade", sword_img("#ffffff", "#7df9ff", "#ffd23c"))
    # --- Novos itens v4.4 (4 Machados de Batalha + 5 Mochilas) ---
    reg_item("aco_axe", axe_img("#c7d0d8", "#74828c", "#5e3c1b"))
    reg_item("mithril_axe", axe_img("#bfeaff", "#3fa7c9", "#5c4020"))
    reg_item("adamantita_axe", axe_img("#c9a8ff", "#5b2d90", "#2f1b47"))
    reg_item("ignis_battleaxe", axe_img("#ff7b3a", "#a31d1d", "#3d1e12"))
    reg_item("backpack_leather", backpack_img("#9c6239", "#5b3519", "#d4a03a"))
    reg_item("backpack_iron", backpack_img("#9aa3ab", "#59636c", "#e4ebf0"))
    reg_item("backpack_gold", backpack_img("#d69f24", "#8a5c08", "#fff09c"))
    reg_item("backpack_diamond", backpack_img("#42c7d6", "#1d7582", "#c8fbff"))
    reg_item("backpack_netherite", backpack_img("#4a4044", "#231d20", "#ff9e42"))

def item_file(short, comps, category="items"):
    return {"format_version":"1.21.40","minecraft:item":{
        "description":{"identifier":f"aetheria:{short}","menu_category":{"category":category}},
        "components":comps}}

def build_items():
    items = {}
    def I(short, extra, category="items"):
        comps = {"minecraft:icon":{"textures":{"default":short}},"minecraft:display_name":{"value":PT[short]}}
        comps.update(extra); items[short] = item_file(short, comps, category)
    def W(short, dmg, dur, slot="sword"):
        I(short, {"minecraft:damage":{"value":dmg},
                  "minecraft:hand_equipped":True,
                  "minecraft:max_stack_size":1,
                  "minecraft:durability":{"max_durability":dur},
                  "minecraft:enchantable":{"slot":slot,"value":14}}, "equipment")
    W("mithril_sword", 9, 1561); W("runeblade", 12, 2200); W("mage_staff", 5, 900)
    I("twilight_bow", {"minecraft:max_stack_size":1,"minecraft:hand_equipped":True,"minecraft:durability":{"max_durability":900}}, "equipment")
    W("varinha_simples", 3, 300); W("aco_sword", 11, 1800); W("lamina_do_abismo", 15, 3000)
    W("adamantita_sword", 17, 3600); W("machado_do_guerreiro", 12, 1800, "axe"); W("martelo_do_paladino", 11, 1700)
    W("aco_axe", 12, 1850, "axe"); W("mithril_axe", 13, 2100, "axe")
    W("adamantita_axe", 18, 3700, "axe"); W("ignis_battleaxe", 21, 4000, "axe")
    W("punhal_carmesim", 10, 1300); W("adaga_do_assassino", 10, 1300); W("cajado_sombrio", 7, 1100)
    W("celestial_blade", 22, 5000)
    for short in ("backpack_leather","backpack_iron","backpack_gold","backpack_diamond","backpack_netherite"):
        I(short, {"minecraft:max_stack_size":1,"minecraft:interact_button":"action.interact.open_backpack"}, "equipment")
    I("lira_do_bardo", {"minecraft:max_stack_size":1,"minecraft:hand_equipped":True,"minecraft:durability":{"max_durability":900}}, "equipment")
    I("animator_orb", {"minecraft:max_stack_size":1})
    for short, defense, slot, dur in [("mithril_helmet",3,"slot.armor.head",700),
                                      ("mithril_chestplate",7,"slot.armor.chest",1100),
                                      ("mithril_boots",2,"slot.armor.feet",800),
                                      ("aco_helmet",3,"slot.armor.head",900),
                                      ("aco_chestplate",8,"slot.armor.chest",1400),
                                      ("aco_boots",3,"slot.armor.feet",1000),
                                      ("runica_helmet",4,"slot.armor.head",1200),
                                      ("runica_chestplate",9,"slot.armor.chest",1800),
                                      ("runica_boots",4,"slot.armor.feet",1300),
                                      ("elmo_do_abismo",5,"slot.armor.head",1800),
                                      ("manto_sombrio",11,"slot.armor.chest",2600),
                                      ("adamantita_helmet",6,"slot.armor.head",2200),
                                      ("adamantita_chestplate",12,"slot.armor.chest",3200),
                                      ("adamantita_boots",5,"slot.armor.feet",2000)]:
        I(short, {"minecraft:defense":{"value":defense},
                  "minecraft:equipable":{"slot":slot,"equip_sound":"armor_equip_iron"},
                  "minecraft:durability":{"max_durability":dur},
                  "minecraft:enchantable":{"slot":"armor","value":14}}, "equipment")
    for short in ("mithril_ingot","mithril_nugget","raw_mithril","aco_ingot","raw_aco","adamantita_ingot","raw_adamantita","ambar"):
        I(short, {"minecraft:max_stack_size":64})
    for short in ("rune_speed","rune_power","rune_vitality","rune_flame"):
        I(short, {"minecraft:max_stack_size":16})
    for short in ("class_scroll","ability_amulet","performance_charm","aetheria_guide","ancestral_totem","umbral_totem","companion_charm","rift_crystal","eclipse_sigil","runic_hammer"):
        I(short, {"minecraft:max_stack_size":1})
    I("aetheria_map", {"minecraft:max_stack_size":1})
    return items

PT = {
 "mithril_sword":"Espada de Mithril","runeblade":"Lâmina Rúnica","mage_staff":"Cajado Arcano",
 "twilight_bow":"Arco do Crepúsculo","mithril_helmet":"Elmo de Mithril","mithril_chestplate":"Peitoral de Mithril",
 "mithril_boots":"Botas de Mithril","mithril_ingot":"Barra de Mithril","mithril_nugget":"Pepita de Mithril",
 "raw_mithril":"Mithril Bruto","rune_speed":"Runa de Velocidade","rune_power":"Runa de Poder",
 "rune_vitality":"Runa de Vitalidade","rune_flame":"Runa de Chama","class_scroll":"Pergaminho de Classe",
 "ability_amulet":"Amuleto de Habilidades","performance_charm":"Pingente de Performance & HUD",
 "aetheria_guide":"Guia do Aventureiro","ancestral_totem":"Totem Ancestral","aetheria_map":"Mapa de Aetheria",
 "umbral_totem":"Totem Umbral","companion_charm":"Amuleto do Companheiro",
 "varinha_simples":"Varinha Simples","aco_sword":"Espada de Aço Rochoso","lamina_do_abismo":"Lâmina do Abismo",
 "animator_orb":"Orbe PlayerAnimator","aco_helmet":"Elmo de Aço Rochoso","aco_chestplate":"Peitoral de Aço Rochoso",
 "aco_boots":"Botas de Aço Rochoso","runica_helmet":"Elmo Rúnico","runica_chestplate":"Peitoral Rúnico",
 "runica_boots":"Botas Rúnicas","elmo_do_abismo":"Elmo do Abismo","manto_sombrio":"Manto Sombrio",
 "aco_ingot":"Barra de Aço Rochoso","raw_aco":"Aço Rochoso Bruto","adamantita_ingot":"Barra de Adamantita",
 "raw_adamantita":"Adamantita Bruta","ambar":"Âmbar","adamantita_sword":"Espada de Adamantita",
 "adamantita_helmet":"Elmo de Adamantita","adamantita_chestplate":"Peitoral de Adamantita","adamantita_boots":"Botas de Adamantita",
 "machado_do_guerreiro":"Machado do Guerreiro","martelo_do_paladino":"Martelo do Paladino",
 "punhal_carmesim":"Punhal Carmesim (Vampiro)","adaga_do_assassino":"Adaga do Assassino",
 "cajado_sombrio":"Cajado Sombrio (Bruxo)","lira_do_bardo":"Lira do Bardo",
 "rift_crystal":"Cristal da Fenda Arcana","eclipse_sigil":"Selo do Eclipse",
 "runic_hammer":"Martelo da Forja Rúnica","celestial_blade":"Lâmina Celestial de Aetheria",
 "aco_axe":"Machado de Aço Rochoso","mithril_axe":"Machado de Mithril",
 "adamantita_axe":"Machado de Adamantita","ignis_battleaxe":"Machado Infernal de Ignis",
 "backpack_leather":"Mochila de Couro","backpack_iron":"Mochila de Ferro",
 "backpack_gold":"Mochila de Ouro","backpack_diamond":"Mochila de Diamante",
 "backpack_netherite":"Mochila de Netherita"}

# ---------------------------------------------------------------- entities
def entity_bp(identifier, hp, atk, speed, fam, loot=None, boss=None, armor=0, darken=False):
    comps = {
      "minecraft:health":{"value":hp,"max":hp},
      "minecraft:movement":{"value":speed},
      "minecraft:collision_box":{"width":0.7,"height":1.9},
      "minecraft:physics":{},
      "minecraft:pushable":{"is_pushable":True,"is_pushable_by_piston":False},
      "minecraft:navigation.walk":{"can_path_over_water":False,"avoid_water":True,"avoid_sun":False},
      "minecraft:movement.basic":{},
      "minecraft:jump.static":{},
      "minecraft:type_family":{"family":fam},
      "minecraft:breathable":{"total_supply":15,"suffocate_time":0},
      "minecraft:underwater_movement":{},
      "minecraft:nameable":{},
      "minecraft:behavior.float":{},
      "minecraft:behavior.random_stroll":{"priority":4,"speed_multiplier":0.7},
      "minecraft:behavior.look_at_player":{"priority":5,"look_distance":8.0},
      "minecraft:behavior.hurt_by_target":{"priority":0}}
    if atk:
        comps["minecraft:attack"] = {"damage":atk}
        comps["minecraft:behavior.nearest_attackable_target"] = {
            "priority":1,"within_radius":28,"must_see":False,
            "entity_types":[{"filters":{"test":"is_family","subject":"other","value":"player"},"max_dist":28}]}
        comps["minecraft:behavior.melee_attack"] = {"priority":2,"speed_multiplier":1.18,"track_target":True,"reach_multiplier":1.45}
    if armor:
        comps["minecraft:knockback_resistance"] = {"value":0.88}
        comps["minecraft:collision_box"] = {"width":2.2,"height":3.1}
    if boss:
        bname = boss if isinstance(boss, str) else "Golem Ancestral"
        comps["minecraft:boss"] = {"name":bname,"hud_range":64,"should_darken_sky":darken}
    if loot: comps["minecraft:loot"] = {"table":f"loot_tables/entities/{loot}.json"}
    return {"format_version":"1.21.0","minecraft:entity":{
        "description":{"identifier":identifier,"is_spawnable":True,"is_summonable":True,"is_experimental":False},
        "components":comps}}

def npc_bp(identifier):
    e = entity_bp(identifier, 400, 0, 0.16, ["npc","pacifist"])
    e["minecraft:entity"]["components"]["minecraft:damage_sensor"] = \
        {"triggers":[{"cause":"all","deals_damage":False}]}
    e["minecraft:entity"]["components"]["minecraft:interact"] = \
        {"interactions":[{"interact_text":"Falar","on_interact":{"filters":{"test":"is_family","subject":"other","value":"player"}}}]}
    return e

def loot_table(entries):
    return {"pools":[{"rolls":1,"entries":[{"type":"item","name":n,"weight":w,
            **({"functions":[{"function":"set_count","count":c}]} if c else {})} for n,w,c in entries]}]}

# ------------------------------------------------------------------- blocks
def block_file(short, tex, secs=3.5, light=0, resist=6):
    return {"format_version":"1.21.40","minecraft:block":{
        "description":{"identifier":f"aetheria:{short}","menu_category":{"category":"construction"}},
        "components":{
          "minecraft:geometry":{"identifier":"minecraft:geometry.full_block"},
          "minecraft:material_instances":{"*":{"texture":tex,"render_method":"opaque","ambient_occlusion":True}},
          "minecraft:destructible_by_mining":{"seconds_to_destroy":secs},
          "minecraft:destructible_by_explosion":{"explosion_resistance":resist},
          "minecraft:loot":f"loot_tables/blocks/{short}.json",
          "minecraft:light_emission":light,
          "minecraft:map_color":"#7fd8f7",
          "minecraft:display_name":f"tile.aetheria:{short}.name"}}}

PTB = {"mithril_ore":"Minério de Mithril","mithril_block":"Bloco de Mithril","runestone_block":"Bloco de Runestone",
       "aco_ore":"Minério de Aço Rochoso","ambar_ore":"Minério de Âmbar","adamantita_ore":"Minério de Adamantita"}

def shaped(idn, pattern, key, result, count=1):
    return {"format_version":"1.21.40","minecraft:recipe_shaped":{
        "description":{"identifier":f"aetheria:{idn}"},"tags":["crafting_table"],
        "pattern":pattern,"key":key,"result":{"item":result,"count":count}}}
def K(item): return {"item":item}

def pack_mcpack(folder: Path, dest: Path):
    """Empacota uma pasta BP ou RP em um .mcpack válido (manifest.json na raiz do ZIP)."""
    if dest.exists(): dest.unlink()
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                arcname = p.relative_to(folder).as_posix()
                z.write(p, arcname)

# --------------------------------------------------------------------- main
def main():
    if BP.exists(): shutil.rmtree(BP)
    if RP.exists(): shutil.rmtree(RP)
    init_item_textures()
    bp_uuid, rp_uuid = uid4("bp"), uid4("rp")
    ver = [4, 0, 1]
    min_eng = [1, 21, 90]  # Script API estável 2.x (sem Beta APIs) — testado a partir daqui

    wjson(BP/"manifest.json", {
      "format_version": 2,
      "header": {
        "name": "Aetheria RPG v4.0.1 — Comportamento",
        "description": "Umbra Pyra Nether Remake, 4 Reinos BlockVolume, 4 Bosses 3D Não-Humanoides, Itens 3D 32x32 e Quick-Cast Nativo Mobile.",
        "uuid": bp_uuid,
        "version": ver,
        "min_engine_version": min_eng
      },
      "modules": [
        {"type": "data", "uuid": uid4("bp-data"), "version": ver},
        {"type": "script", "language": "javascript", "uuid": uid4("bp-script"), "version": ver, "entry": "scripts/main.js"}
      ],
      "dependencies": [
        {"uuid": rp_uuid, "version": ver},
        {"module_name": "@minecraft/server", "version": "2.0.0"},
        {"module_name": "@minecraft/server-ui", "version": "2.0.0"}
      ],
      "metadata": {
        "authors": ["Aetheria RPG"],
        "product_type": "addon"
      }
    })
    wjson(RP/"manifest.json", {
      "format_version": 2,
      "header": {
        "name": "Aetheria RPG v4.0.1 — Recursos",
        "description": "4 Bosses 3D (256px), Itens 3D 32x32, Umbra Pyra Nether, HUD 9-Slice Top-Left e Quick-Cast Nativo Q1/Q2.",
        "uuid": rp_uuid,
        "version": ver,
        "min_engine_version": min_eng
      },
      "modules": [
        {"type": "resources", "uuid": uid4("rp-res"), "version": ver}
      ],
      "metadata": {
        "authors": ["Aetheria RPG"],
        "product_type": "addon"
      }
    })
    poster = poster_img()
    save(poster.resize((128,128)), BP/"pack_icon.png"); save(poster.resize((128,128)), RP/"pack_icon.png")

    # items
    for short, obj in build_items().items():
        wjson(BP/f"items/{short}.json", obj)
        save(ITEM_TEX[short], RP/f"textures/items/{short}.png")
    wjson(RP/"textures/item_texture.json", {
        "resource_pack_name":"aetheria_rpg","texture_name":"atlas.items",
        "texture_data":{k:{"textures":f"textures/items/{k}"} for k in ITEM_TEX}})

    # blocks
    save(ore_img("#7a7a7a","#7fd8f7"), RP/"textures/blocks/mithril_ore.png")
    save(metal_block_img(), RP/"textures/blocks/mithril_block.png")
    save(runestone_img(), RP/"textures/blocks/runestone_block.png")
    save(ore_img("#8a8178","#e08a3c",21), RP/"textures/blocks/aco_ore.png")
    save(ore_img("#b89a68","#ffb02e",33), RP/"textures/blocks/ambar_ore.png")
    save(ore_img("#3a3f47","#b388ff",42), RP/"textures/blocks/adamantita_ore.png")
    DROPS = {"mithril_ore": "aetheria:raw_mithril", "aco_ore": "aetheria:raw_aco",
             "ambar_ore": "aetheria:ambar", "adamantita_ore": "aetheria:raw_adamantita"}
    for short, tex, secs, light in [("mithril_ore","mithril_ore",3.5,3),("mithril_block","mithril_block",5,0),("runestone_block","runestone_block",4,10),
                                    ("aco_ore","aco_ore",3.0,0),("ambar_ore","ambar_ore",2.5,2),("adamantita_ore","adamantita_ore",5.0,4)]:
        wjson(BP/f"blocks/{short}.json", block_file(short, tex, secs, light))
        drop = DROPS.get(short, f"aetheria:{short}")
        wjson(BP/f"loot_tables/blocks/{short}.json", loot_table([(drop,1,1)]))
    wjson(RP/"blocks.json", {"format_version":"1.1.0",
        "aetheria:mithril_ore":{"textures":"mithril_ore","carried_textures":"mithril_ore","sound":"stone"},
        "aetheria:mithril_block":{"textures":"mithril_block","carried_textures":"mithril_block","sound":"metal"},
        "aetheria:runestone_block":{"textures":"runestone_block","carried_textures":"runestone_block","sound":"stone"},
        "aetheria:aco_ore":{"textures":"aco_ore","carried_textures":"aco_ore","sound":"stone"},
        "aetheria:ambar_ore":{"textures":"ambar_ore","carried_textures":"ambar_ore","sound":"stone"},
        "aetheria:adamantita_ore":{"textures":"adamantita_ore","carried_textures":"adamantita_ore","sound":"deepslate"}})
    wjson(RP/"textures/terrain_texture.json", {
        "resource_pack_name":"aetheria_rpg","texture_name":"atlas.terrain","padding":8,
        "num_mip_levels":4,
        "texture_data":{k:{"textures":f"textures/blocks/{k}"} for k in ("mithril_ore","mithril_block","runestone_block","aco_ore","ambar_ore","adamantita_ore")}})

    # recipes
    M,S,D,A,G,E,ST = "aetheria:mithril_ingot","minecraft:stick","minecraft:diamond","minecraft:amethyst_shard","minecraft:gold_ingot","minecraft:emerald","minecraft:stone"
    recs = [
      shaped("mithril_sword_recipe",[" M "," M "," S "],{"M":K(M),"S":K(S)},"aetheria:mithril_sword"),
      shaped("runeblade_recipe",[" R "," R "," S "],{"R":K("aetheria:rune_flame"),"S":K("aetheria:mithril_sword")},"aetheria:runeblade"),
      shaped("mage_staff_recipe",[" A "," G "," G "],{"A":K("aetheria:mithril_ingot"),"G":K(S)},"aetheria:mage_staff"),
      shaped("twilight_bow_recipe",[" MS","M S"," MS"],{"M":K(M),"S":K(S)},"aetheria:twilight_bow"),
      shaped("mithril_helmet_recipe",["MMM","M M"],{"M":K(M)},"aetheria:mithril_helmet"),
      shaped("mithril_chestplate_recipe",["M M","MMM","MMM"],{"M":K(M)},"aetheria:mithril_chestplate"),
      shaped("mithril_boots_recipe",["M M","M M"],{"M":K(M)},"aetheria:mithril_boots"),
      shaped("mithril_block_recipe",["MMM","MMM","MMM"],{"M":K(M)},"aetheria:mithril_block"),
      shaped("mithril_nuggets_recipe",["M"],{"M":K(M)},"aetheria:mithril_nugget",9),
      shaped("rune_speed_recipe",[" A ","ANA"],{"A":K(A),"N":K("aetheria:mithril_nugget")},"aetheria:rune_speed"),
      shaped("rune_power_recipe",[" A ","ASA"],{"A":K(A),"S":K("minecraft:redstone")},"aetheria:rune_power"),
      shaped("rune_vitality_recipe",[" A ","AGA"],{"A":K(A),"G":K("minecraft:green_dye")},"aetheria:rune_vitality"),
      shaped("rune_flame_recipe",[" A ","ABA"],{"A":K(A),"B":K("minecraft:blaze_powder")},"aetheria:rune_flame"),
      shaped("runestone_block_recipe",["AAA","ADA","AAA"],{"A":K(A),"D":K(D)},"aetheria:runestone_block"),
      shaped("ability_amulet_recipe",[" A ","GNG"],{"A":K(A),"G":K(G),"N":K(E)},"aetheria:ability_amulet"),
      shaped("performance_charm_recipe",[" A ","NDN"],{"A":K(A),"N":K("aetheria:mithril_nugget"),"D":K(D)},"aetheria:performance_charm"),
      shaped("class_scroll_recipe",["PP","PP"],{"P":K("minecraft:paper")},"aetheria:class_scroll",2),
      shaped("aetheria_guide_recipe",["PB"],{"P":K("minecraft:paper"),"B":K("minecraft:book")},"aetheria:aetheria_guide",1),
      shaped("aetheria_map_recipe",["PPP","PGP","PPP"],{"P":K("minecraft:paper"),"G":K("minecraft:compass")},"aetheria:aetheria_map"),
      shaped("ancestral_totem_recipe",["RTR","TMT"," S "],{"R":K("aetheria:runestone_block"),"T":K(ST),"M":K("aetheria:mithril_block"),"S":K(S)},"aetheria:ancestral_totem"),
      shaped("umbral_totem_recipe",["RMR","TDT"," S "],{"R":K("aetheria:runestone_block"),"M":K("aetheria:mithril_block"),"T":K(ST),"D":K(D)},"aetheria:umbral_totem"),
      shaped("companion_charm_recipe",["GEG"," N "],{"G":K(G),"E":K(E),"N":K("aetheria:mithril_nugget")},"aetheria:companion_charm"),
      shaped("varinha_simples_recipe",[" A "," S "],{"A":K(A),"S":K(S)},"aetheria:varinha_simples"),
      shaped("aco_sword_recipe",[" N "," N "," S "],{"N":K("aetheria:aco_ingot"),"S":K(S)},"aetheria:aco_sword"),
      shaped("aco_helmet_recipe",["NNN","N N"],{"N":K("aetheria:aco_ingot")},"aetheria:aco_helmet"),
      shaped("aco_chestplate_recipe",["N N","NNN","NNN"],{"N":K("aetheria:aco_ingot")},"aetheria:aco_chestplate"),
      shaped("aco_boots_recipe",["N N","N N"],{"N":K("aetheria:aco_ingot")},"aetheria:aco_boots"),
      shaped("runica_helmet_recipe",["ARA","R R"],{"A":K(A),"R":K("aetheria:runestone_block")},"aetheria:runica_helmet"),
      shaped("runica_chestplate_recipe",["A A","AMA","AAA"],{"A":K(A),"M":K(M)},"aetheria:runica_chestplate"),
      shaped("runica_boots_recipe",["R R","R R"],{"R":K("aetheria:runestone_block")},"aetheria:runica_boots"),
      shaped("elmo_do_abismo_recipe",["RRR","R R"],{"R":K("aetheria:runestone_block")},"aetheria:elmo_do_abismo"),
      shaped("manto_sombrio_recipe",["R R","RRR","RRR"],{"R":K("aetheria:runestone_block")},"aetheria:manto_sombrio"),
      shaped("lamina_do_abismo_recipe",[" U "," U "," S "],{"U":K("aetheria:runeblade"),"S":K(S)},"aetheria:lamina_do_abismo"),
      shaped("animator_orb_recipe",["GGG","AMA"],{"G":K(G),"A":K(A),"M":K(M)},"aetheria:animator_orb"),
      shaped("adamantita_sword_recipe",[" M "," M "," S "],{"M":K("aetheria:adamantita_ingot"),"S":K(S)},"aetheria:adamantita_sword"),
      shaped("adamantita_helmet_recipe",["MMM","M M"],{"M":K("aetheria:adamantita_ingot")},"aetheria:adamantita_helmet"),
      shaped("adamantita_chestplate_recipe",["M M","MMM","MMM"],{"M":K("aetheria:adamantita_ingot")},"aetheria:adamantita_chestplate"),
      shaped("adamantita_boots_recipe",["M M","M M"],{"M":K("aetheria:adamantita_ingot")},"aetheria:adamantita_boots"),
      shaped("machado_do_guerreiro_recipe",["AA","AS"," S"],{"A":K(M),"S":K(S)},"aetheria:machado_do_guerreiro"),
      shaped("aco_axe_recipe",["AA","AS"," S"],{"A":K("aetheria:aco_ingot"),"S":K(S)},"aetheria:aco_axe"),
      shaped("mithril_axe_recipe",["AAA","AS "," S "],{"A":K(M),"S":K(S)},"aetheria:mithril_axe"),
      shaped("adamantita_axe_recipe",["AA","AS"," S"],{"A":K("aetheria:adamantita_ingot"),"S":K(S)},"aetheria:adamantita_axe"),
      shaped("ignis_battleaxe_recipe",["II","IB"," B"],{"I":K("aetheria:ignis_ingot"),"B":K("minecraft:blaze_rod")},"aetheria:ignis_battleaxe"),
      shaped("backpack_leather_recipe",["SLS","LCL","SLS"],{"S":K("minecraft:string"),"L":K("minecraft:leather"),"C":K("minecraft:chest")},"aetheria:backpack_leather"),
      shaped("backpack_iron_recipe",["III","IBI","III"],{"I":K("minecraft:iron_ingot"),"B":K("aetheria:backpack_leather")},"aetheria:backpack_iron"),
      shaped("backpack_gold_recipe",["GGG","GBG","GGG"],{"G":K("minecraft:gold_ingot"),"B":K("aetheria:backpack_iron")},"aetheria:backpack_gold"),
      shaped("backpack_diamond_recipe",["DDD","DBD","DDD"],{"D":K(D),"B":K("aetheria:backpack_gold")},"aetheria:backpack_diamond"),
      shaped("backpack_netherite_recipe",[" N ","DBD"," N "],{"N":K("minecraft:netherite_ingot"),"D":K(D),"B":K("aetheria:backpack_diamond")},"aetheria:backpack_netherite"),
      shaped("martelo_do_paladino_recipe",["AAA"," S "," S "],{"A":K(M),"S":K(S)},"aetheria:martelo_do_paladino"),
      shaped("punhal_carmesim_recipe",["MM "," M "," S "],{"M":K(M),"S":K(S)},"aetheria:punhal_carmesim"),
      shaped("adaga_do_assassino_recipe",["MM"," S"],{"M":K(M),"S":K(S)},"aetheria:adaga_do_assassino"),
      shaped("cajado_sombrio_recipe",[" A "," G "," G "],{"A":K("aetheria:aco_ingot"),"G":K(S)},"aetheria:cajado_sombrio"),
      shaped("lira_do_bardo_recipe",["GGG","GAG"],{"G":K(G),"A":K("aetheria:ambar")},"aetheria:lira_do_bardo"),
      shaped("rift_crystal_recipe",[" A ","MDM"," A "],{"A":K(A),"M":K(M),"D":K(D)},"aetheria:rift_crystal"),
      shaped("runic_hammer_recipe",["ANA"," S "," S "],{"A":K("aetheria:aco_ingot"),"N":K(A),"S":K(S)},"aetheria:runic_hammer"),
      shaped("eclipse_sigil_recipe",["RZR","ZUZ"," R "],{"R":K("aetheria:runestone_block"),"Z":K("aetheria:adamantita_ingot"),"U":K("aetheria:umbral_totem")},"aetheria:eclipse_sigil"),
      shaped("celestial_blade_recipe",[" Z ","ZEZ"," L "],{"Z":K("aetheria:adamantita_ingot"),"E":K("aetheria:eclipse_sigil"),"L":K("aetheria:lamina_do_abismo")},"aetheria:celestial_blade"),
    ]
    for r in recs:
        wjson(BP/f"recipes/{r['minecraft:recipe_shaped']['description']['identifier'].split(':')[1]}.json", r)
    for raw, ing in [("raw_mithril", "mithril_ingot"), ("raw_aco", "aco_ingot"), ("raw_adamantita", "adamantita_ingot")]:
        wjson(BP/f"recipes/{ing}_recipe.json", {"format_version":"1.20.10","minecraft:recipe_furnace":{
            "description":{"identifier":f"aetheria:{ing}_recipe"},"tags":["furnace","blast_furnace"],
            "input":f"aetheria:{raw}","output":f"aetheria:{ing}","unlock":[{"item":f"aetheria:{raw}"}]}})

    # geração natural dos minérios
    ORES_GEN = [("mithril_ore", 7, -55, -8, 10, 3), ("aco_ore", 9, -20, 45, 14, 2),
                ("ambar_ore", 5, 5, 65, 10, 3), ("adamantita_ore", 3, -55, -25, 6, 5)]
    for short, cnt, ymin, ymax, iters, scat in ORES_GEN:
        wjson(BP/f"features/{short}_feature.json", {
          "format_version":"1.16.0","minecraft:ore_feature":{
            "description":{"identifier":f"aetheria:{short}_feature"},"count":cnt,
            "replace_rules":[{"places_block":f"aetheria:{short}","priority":1,
                              "base_block":"minecraft:stone|minecraft:deepslate","may_replace_block":"minecraft:stone|minecraft:deepslate"}]}})
        wjson(BP/f"feature_rules/{short}_rule.json", {
          "format_version":"1.16.0","minecraft:feature_rules":{
            "description":{"identifier":f"aetheria:{short}_rule","places_feature":f"aetheria:{short}_feature"},
            "conditions":{
              "minecraft:biome_filter":{"any_of":[{"test":"has_biome_tag","operator":"==","value":"overworld_generation"}]},
              "minecraft:distribution":{"iterations":iters,
                "coordinate_range":{"x":{"min":-16,"max":16,"mean":"uniform"},"y":{"min":ymin,"max":ymax,"mean":"uniform"},"z":{"min":-16,"max":16,"mean":"uniform"}},
                "scatter_chance":{"numerator":1,"denominator":scat},"allow_total_range_expansion":True}}}})

    # entities
    mobs = [
      ("goblin_scout", entity_bp("aetheria:goblin_scout",18,4,0.30,["goblin","monster","hostile"],"aetheria_goblin_scout"),
       0.85,1,{"skin":"#6fbf4a","cloth":"#7a4a21","pants":"#4b3319","hair":"#2d1b08","accent":"#ffd23c","eye":"#1a1a1a","boots":"#2d1b08"},("#6fbf4a","#7a4a21")),
      ("shadow_skeleton", entity_bp("aetheria:shadow_skeleton",28,6,0.27,["skeleton","monster","hostile"],"aetheria_shadow_skeleton"),
       1.0,1,{"skin":"#cfd4d8","cloth":"#263238","pants":"#37474f","hair":"#10151a","accent":"#35d3f2","eye":"#35d3f2","boots":"#10151a"},("#cfd4d8","#263238")),
      ("crystal_golem", entity_bp("aetheria:crystal_golem",46,8,0.22,["golem","monster","hostile"],"aetheria_crystal_golem"),
       1.25,1,{"skin":"#8d9aa5","cloth":"#607d8b","pants":"#455a64","hair":"#4dd0e1","accent":"#4dd0e1","eye":"#4dd0e1","boots":"#37474f"},("#8d9aa5","#4dd0e1")),
      ("ancient_golem", entity_bp("aetheria:ancient_golem",320,13,0.20,["golem","boss","hostile"],"aetheria_ancient_golem",boss="Golem Ancestral",armor=8),
       2.0,2,{"skin":"#6b7a86","cloth":"#54626e","pants":"#42505a","hair":"#558b2f","accent":"#ffc107","eye":"#ff3b30","boots":"#33404a"},("#6b7a86","#ffc107")),
      ("shadow_queen", entity_bp("aetheria:shadow_queen",520,16,0.30,["skeleton","boss","hostile"],"aetheria_shadow_queen",boss="Rainha Sombria",armor=8),
       1.5,1,{"skin":"#d8c8f0","cloth":"#2a1245","pants":"#1d1033","hair":"#9b3df0","accent":"#35d3f2","eye":"#ff3b78","boots":"#12081f"},("#2a1245","#9b3df0")),
      ("eclipse_archon", entity_bp("aetheria:eclipse_archon",820,19,0.32,["boss","monster","hostile"],"aetheria_eclipse_archon",boss="Arconte do Eclipse",armor=10,darken=True),
       1.6,1,{"skin":"#efe6ff","cloth":"#1c1038","pants":"#0e0720","hair":"#120826","accent":"#ffd23c","eye":"#00f0ff","boots":"#ffd23c"},("#1c1038","#00f0ff")),
      ("npc_merchant", npc_bp("aetheria:npc_merchant"),1.0,1,
       {"skin":"#e8b08a","cloth":"#7b2d8e","pants":"#3c2a4d","hair":"#ffd54f","accent":"#ffd54f","eye":"#1a1a1a","boots":"#2a1a3a"},("#7b2d8e","#ffd54f")),
      ("npc_elder", npc_bp("aetheria:npc_elder"),1.0,1,
       {"skin":"#e0ac82","cloth":"#eceff1","pants":"#90a4ae","hair":"#ffffff","accent":"#35d3f2","eye":"#1a1a1a","boots":"#607d8b","beard":"#ffffff"},("#eceff1","#ffffff")),
      ("npc_trainer", npc_bp("aetheria:npc_trainer"),1.0,1,
       {"skin":"#d99a68","cloth":"#1565c0","pants":"#37474f","hair":"#8d9aa5","accent":"#7fd8f7","eye":"#1a1a1a","boots":"#263238"},("#1565c0","#8d9aa5")),
    ]
    loots = {
      "aetheria_goblin_scout": loot_table([("minecraft:emerald",6,1),("aetheria:mithril_nugget",3,2),("minecraft:rotten_flesh",5,1)]),
      "aetheria_shadow_skeleton": loot_table([("minecraft:bone",7,2),("minecraft:coal",4,2),("aetheria:raw_mithril",2,1)]),
      "aetheria_crystal_golem": loot_table([("aetheria:mithril_ingot",5,2),("minecraft:amethyst_shard",4,3)]),
      "aetheria_shadow_queen": loot_table([("minecraft:bone",6,3),("minecraft:diamond",8,3),("aetheria:mithril_ingot",5,3)]),
      "aetheria_ancient_golem": {"pools":[
        {"rolls":1,"entries":[{"type":"item","name":"aetheria:mithril_block","weight":1}]},
        {"rolls":3,"entries":[{"type":"item","name":"minecraft:diamond","weight":1}]}]},
      "aetheria_eclipse_archon": {"pools":[
        {"rolls":1,"entries":[{"type":"item","name":"aetheria:adamantita_ingot","weight":1,"functions":[{"function":"set_count","count":3}]}]},
        {"rolls":1,"entries":[{"type":"item","name":"minecraft:nether_star","weight":1}]}]},
    }
    for name, tbl in loots.items(): wjson(BP/f"loot_tables/entities/{name}.json", tbl)

    walk = {"loop":True,"animation_length":0.8,"bones":{
        "rightArm":{"rotation":{"0.0":[-35,0,0],"0.4":[35,0,0],"0.8":[-35,0,0]}},
        "leftArm":{"rotation":{"0.0":[35,0,0],"0.4":[-35,0,0],"0.8":[35,0,0]}},
        "rightLeg":{"rotation":{"0.0":[30,0,0],"0.4":[-30,0,0],"0.8":[30,0,0]}},
        "leftLeg":{"rotation":{"0.0":[-30,0,0],"0.4":[30,0,0],"0.8":[-30,0,0]}},
        "body":{"position":{"0.0":[0,0,0],"0.4":[0,0.6,0],"0.8":[0,0,0]}}}}
    attack = {"animation_length":0.4,"bones":{
        "rightArm":{"rotation":{"0.0":[0,0,0],"0.2":[-110,0,0],"0.4":[0,0,0]}},
        "body":{"rotation":{"0.0":[0,0,0],"0.2":[8,0,0],"0.4":[0,0,0]}}}}
    wjson(RP/"animations/aetheria.animation.json", {"format_version":"1.10.0","animations":{
        "animation.aetheria.walk":walk,"animation.aetheria.attack":attack}})

    for short, bp_obj, scale, ts, pal, egg in mobs:
        wjson(BP/f"entities/{short}.json", bp_obj)
        geo, reg = humanoid_geometry(f"geometry.aetheria.{short}", scale, ts)
        wjson(RP/f"models/entity/{short}.geo.json", geo)
        save(entity_texture(pal, ts, reg), RP/f"textures/entity/{short}.png")
        wjson(RP/f"entity/{short}.entity.json", {"format_version":"1.10.0","minecraft:client_entity":{
            "description":{"identifier":f"aetheria:{short}",
                "materials":{"default":"entity_alphatest"},
                "textures":{"default":f"textures/entity/{short}"},
                "geometry":{"default":f"geometry.aetheria.{short}"},
                "animations":{"walk":"animation.aetheria.walk","attack":"animation.aetheria.attack"},
                "scripts":{"animate":[{"walk":"query.modified_move_speed > 0.02"}]},
                "render_controllers":["controller.render.default"],
                "spawn_egg":{"base_color":egg[0],"overlay_color":egg[1]}}}})

    # --- PlayerAnimator: animações tocadas via playAnimation (sem sobrescrever minecraft:player) ---
    wjson(RP/"animations/player_anim.animation.json", {"format_version":"1.10.0","animations":{
        "animation.playeranim.dance":{"loop":True,"animation_length":1.6,"bones":{
            "body":{"position":{"0.0":[0,0,0],"0.4":[0,1.5,0],"0.8":[0,0,0],"1.2":[0,1.5,0],"1.6":[0,0,0]}},
            "rightArm":{"rotation":{"0.0":[0,0,-140],"0.4":[0,0,-170],"0.8":[0,0,-140],"1.2":[0,0,-170],"1.6":[0,0,-140]}},
            "leftArm":{"rotation":{"0.0":[0,0,140],"0.4":[0,0,170],"0.8":[0,0,140],"1.2":[0,0,170],"1.6":[0,0,140]}},
            "head":{"rotation":{"0.0":[0,-15,0],"0.8":[0,15,0],"1.6":[0,-15,0]}}}},
        "animation.playeranim.wave":{"loop":True,"animation_length":1.2,"bones":{
            "rightArm":{"rotation":{"0.0":[0,0,-160],"0.3":[0,0,-140],"0.6":[0,0,-170],"0.9":[0,0,-140],"1.2":[0,0,-160]}}}},
        "animation.playeranim.bow":{"animation_length":1.4,"bones":{
            "body":{"rotation":{"0.0":[0,0,0],"0.5":[45,0,0],"1.0":[45,0,0],"1.4":[0,0,0]}},
            "head":{"rotation":{"0.0":[0,0,0],"0.5":[20,0,0],"1.0":[20,0,0],"1.4":[0,0,0]}}}},
        "animation.playeranim.cheer":{"loop":True,"animation_length":0.8,"bones":{
            "rightArm":{"rotation":{"0.0":[0,0,-170],"0.4":[0,0,-150],"0.8":[0,0,-170]}},
            "leftArm":{"rotation":{"0.0":[0,0,170],"0.4":[0,0,150],"0.8":[0,0,170]}},
            "body":{"position":{"0.0":[0,0,0],"0.4":[0,2,0],"0.8":[0,0,0]}}}},
        "animation.playeranim.spin":{"loop":True,"animation_length":1.0,"bones":{
            "root":{"rotation":{"0.0":[0,0,0],"1.0":[0,360,0]}}}}}})

    # languages
    lines = []
    for k,v in PT.items(): lines.append(f"item.aetheria:{k}.name={v}")
    for k,v in PT.items(): lines.append(f"item.aetheria:{k}={v}")
    ent_names = {
        "goblin_scout":"Batedor Goblin","shadow_skeleton":"Esqueleto Sombrio","crystal_golem":"Golem de Cristal",
        "ancient_golem":"Golem Ancestral","shadow_queen":"Rainha Sombria","eclipse_archon":"Arconte do Eclipse",
        "npc_merchant":"Mira — Mercador","npc_elder":"Ancião Rowan","npc_trainer":"Treinador Kael"
    }
    for short,_,_,_,_,_ in mobs:
        lines.append(f"entity.aetheria:{short}.name={ent_names[short]}")
    for k,v in PTB.items(): lines.append(f"tile.aetheria:{k}.name={v}")
    lines.append("action.interact.open_backpack=Abrir Mochila")
    (RP/"texts").mkdir(parents=True, exist_ok=True)
    (RP/"texts/pt_BR.lang").write_text("\n".join(lines)+"\n", encoding="utf-8")
    (RP/"texts/en_US.lang").write_text("\n".join(lines)+"\n", encoding="utf-8")
    (RP/"texts/languages.json").write_text(json.dumps(["pt_BR","en_US"],indent=2) + "\n", encoding="utf-8")

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import dimensions_gen, ui_layout_gen
    from bosses_3d_gen import gerar_bosses_3d, BOSS_POWERS_JS
    from starter_items_gen import gerar_itens_3d

    (BP/"scripts").mkdir(parents=True, exist_ok=True)
    full_js = (
        MAIN_JS.lstrip("\n")
        .replace("// %%UI_HELPERS_JS%%", ui_layout_gen.UI_HELPERS_JS)
        .replace("// %%DIMENSIONS_JS%%", dimensions_gen.DIMENSIONS_JS)
        .replace("// %%BOSS_POWERS_JS%%", BOSS_POWERS_JS)
    )
    (BP/"scripts/main.js").write_text(full_js, encoding="utf-8")

    # Ordem exata de pós-processamento v4.0.1 (arte.py primeiro para nunca sobrescrever ativos v4.0):
    # 1) arte.py (executa classes_gen.py)
    # 2) dimensions_gen.gerar_dimensoes(BP, RP, ROOT)
    # 3) bosses_3d_gen.gerar_bosses_3d(BP, RP, ROOT)
    # 4) starter_items_gen.gerar_itens_3d(BP, RP, ROOT)
    # 5) ui_layout_gen.gerar_ui_layout(RP)
    # 6) correcoes.py
    subprocess.run([sys.executable, str(Path(__file__).with_name("arte.py"))], check=True)
    dimensions_gen.gerar_dimensoes(BP, RP, ROOT)
    gerar_bosses_3d(BP, RP, ROOT)
    gerar_itens_3d(BP, RP, ROOT)
    ui_layout_gen.gerar_ui_layout(RP)
    subprocess.run([sys.executable, str(Path(__file__).with_name("correcoes.py"))], check=True)

    # Sync opcional dos ícones 64x64 HD do port Java para o RP Bedrock (mesmos filenames)
    java_item_dir = ROOT / "java-fabric/src/main/resources/assets/aetheria/textures/item"
    rp_item_dir = RP / "textures/items"
    if java_item_dir.is_dir() and rp_item_dir.is_dir():
        synced = 0
        for src in sorted(java_item_dir.glob("*.png")):
            dst = rp_item_dir / src.name
            if dst.is_file():
                shutil.copy2(src, dst)
                synced += 1
        print(f"[HD Sync] {synced} ícones HD copiados de java-fabric/textures/item -> RP/textures/items")

    # Empacotamento Oficial Microsoft Bedrock (compatível com iOS / Android / Windows):
    # 1) AetheriaRPG_BP.mcpack (manifest.json na raiz)
    # 2) AetheriaRPG_RP.mcpack (manifest.json na raiz)
    # 3) AetheriaRPG.mcaddon contendo os dois .mcpack na raiz!
    bp_pack = ROOT / "AetheriaRPG_BP.mcpack"
    rp_pack = ROOT / "AetheriaRPG_RP.mcpack"
    out = ROOT / "AetheriaRPG.mcaddon"
    pack_mcpack(BP, bp_pack)
    pack_mcpack(RP, rp_pack)
    if out.exists(): out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(bp_pack, bp_pack.name)
        z.write(rp_pack, rp_pack.name)

    print(f"OK -> {out.name} ({out.stat().st_size/1024:.0f} KB) | {bp_pack.name} ({bp_pack.stat().st_size/1024:.0f} KB) | {rp_pack.name} ({rp_pack.stat().st_size/1024:.0f} KB)")
    print(f"BP: {BP}\nRP: {RP}")

MAIN_JS = r'''
// Aetheria RPG v4.0.1 — Mobile Touch Edition (Script API Estável 2.0.0+, zero Beta APIs)
import { world, system, ItemStack, BlockVolume, EntityComponentTypes, EntityDamageCause, EquipmentSlot } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const XP_TABLE = {
  "aetheria:goblin_scout": 35,
  "aetheria:shadow_skeleton": 55,
  "aetheria:crystal_golem": 90,
  "aetheria:magma_crawler": 95,
  "aetheria:cinder_demon": 110,
  "aetheria:soul_reaper": 135,
  "aetheria:aether_valkyrie": 130,
  "aetheria:void_wraith": 150,
  "aetheria:ancient_golem": 600,
  "aetheria:ignis_overlord": 1400,
  "aetheria:shadow_queen": 1000,
  "aetheria:eclipse_archon": 1800
};
const MOB_NAMES = {
  "aetheria:goblin_scout": "Batedor Goblin",
  "aetheria:shadow_skeleton": "Esqueleto Sombrio",
  "aetheria:crystal_golem": "Golem de Cristal",
  "aetheria:magma_crawler": "Rastejador de Magma",
  "aetheria:cinder_demon": "Demônio das Brasas",
  "aetheria:soul_reaper": "Ceifador de Almas",
  "aetheria:aether_valkyrie": "Sentinela Celeste",
  "aetheria:void_wraith": "Espectro do Vazio",
  "aetheria:ancient_golem": "GOLEM ANCESTRAL",
  "aetheria:ignis_overlord": "IGNAROTH — SENHOR DAS CINZAS",
  "aetheria:shadow_queen": "RAINHA SOMBRIA",
  "aetheria:eclipse_archon": "ARCONTE DO ECLIPSE"
};
const combos = new Map();
const gearWarn = new Map();
const hudAlerts = new Map(); const hudAlertShown = new Map();
const activeRifts = new Map();

// %%UI_HELPERS_JS%%

// Nível mínimo por equipamento tierizado
const LEVEL_REQ = {
  "aco_sword": 5, "aco_axe": 5, "aco_helmet": 5, "aco_chestplate": 5, "aco_boots": 5, "mage_staff": 5,
  "mithril_sword": 10, "mithril_axe": 10, "mithril_helmet": 10, "mithril_chestplate": 10, "mithril_boots": 10,
  "ignis_greatsword": 12, "ignis_battleaxe": 12, "aether_lance": 14, "aether_wings_chestplate": 14,
  "runeblade": 15, "runica_helmet": 15, "runica_chestplate": 15, "runica_boots": 15, "celestial_blade": 15,
  "lamina_do_abismo": 20, "elmo_do_abismo": 20, "manto_sombrio": 20,
  "machado_do_guerreiro": 10, "martelo_do_paladino": 10, "punhal_carmesim": 10, "adaga_do_assassino": 10, "cajado_sombrio": 10,
  "adamantita_sword": 25, "adamantita_axe": 25, "adamantita_helmet": 25, "adamantita_chestplate": 25, "adamantita_boots": 25
};

const CLASS_KEY = {
  "Guerreiro": "guerreiro", "Bruxo": "bruxo", "Mago": "mago", "Paladino": "paladino",
  "Vampiro": "vampiro", "Bardo": "bardo", "Arqueiro": "arqueiro", "Assassino": "assassino"
};
for (const k of Object.values(CLASS_KEY)) {
  for (const [t, lv] of [[1, 1], [2, 10], [3, 20]]) {
    for (const s of ["capacete", "peitoral", "calcas", "botas", "arma"]) LEVEL_REQ[`${k}_${t}_${s}`] = lv;
  }
}

const OLD_WEAPONS = {
  "machado_do_guerreiro": ["guerreiro", 2],
  "martelo_do_paladino": ["paladino", 2],
  "punhal_carmesim": ["vampiro", 2],
  "adaga_do_assassino": ["assassino", 2],
  "cajado_sombrio": ["bruxo", 2],
  "mage_staff": ["mago", 1],
  "varinha_simples": ["mago", 1],
  "twilight_bow": ["arqueiro", 2],
  "lira_do_bardo": ["bardo", 2],
  "ignis_greatsword": ["*", 3],
  "ignis_battleaxe": ["*", 3],
  "aether_lance": ["*", 3],
  "celestial_blade": ["*", 4]
};
const SET_TEXT = {
  guerreiro: "Força e Resistência",
  bruxo: "Resistência e aura de decomposição",
  mago: "Mana extra e Regeneração",
  paladino: "Resistência e cura para aliados",
  vampiro: "Roubo de vida, Velocidade e visão noturna",
  bardo: "Velocidade e Regeneração em grupo",
  arqueiro: "Velocidade, Salto e dano de habilidade",
  assassino: "Velocidade e invisibilidade agachado"
};

const valid = (e) => { try { return typeof e?.isValid === "function" ? e.isValid() : Boolean(e?.isValid); } catch { return false; } };

function weaponInfo(id) {
  const n = id.split(":")[1] ?? "";
  const m = n.match(/^([a-z]+)_([123])_arma$/);
  return m ? [m[1], Number(m[2])] : OLD_WEAPONS[n];
}

function isForgeableWeapon(id) {
  if (!id || !id.startsWith("aetheria:")) return false;
  const n = id.split(":")[1];
  return Boolean(weaponInfo(id) || n.endsWith("_sword") || n.endsWith("_axe") || n === "runeblade" || n === "lamina_do_abismo" || n === "celestial_blade" || n === "ignis_greatsword" || n === "ignis_battleaxe" || n === "aether_lance");
}

function classStageOf(p) { const lvl = p.getDynamicProperty("aetheria_level") ?? 1; return lvl >= 20 ? 3 : lvl >= 10 ? 2 : 1; }
function gearOf(p) {
  const g = { pieces: 0, tier: 0, weapon: 0, foreign: 0 };
  const mine = CLASS_KEY[p.getDynamicProperty("aetheria_class")];
  try {
    const eq = p.getComponent(EntityComponentTypes.Equippable);
    if (mine) {
      // Armadura de classe VIRTUAL: automática, evolui com o nível e não ocupa inventário.
      // Estágio 1 (Nv 1-9) = conjunto parcial; Estágios 2-3 (Nv 10+/20+) = completo.
      const st = classStageOf(p);
      g.pieces = st >= 2 ? 4 : 2;
      g.tier = st;
    } else {
      const tiers = [];
      for (const slot of [EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet]) {
        const m = eq.getEquipment(slot)?.typeId.match(/^aetheria:([a-z]+)_([123])_(capacete|peitoral|calcas|botas)$/);
        if (!m) continue;
        g.foreign++;
      }
      g.pieces = tiers.length;
    }
    const it = eq.getEquipment(EquipmentSlot.Mainhand);
    const w = it && weaponInfo(it.typeId);
    if (w) {
      if (w[0] === "*" || w[0] === mine) g.weapon = w[1];
      else g.foreign++;
    }
  } catch (e) {}
  return g;
}

const gearMult = (p) => {
  const g = gearOf(p);
  return 1 + (g.pieces >= 4 ? 0.1 : g.pieces >= 2 ? 0.05 : 0) * g.tier + 0.05 * g.weapon;
};

function buff(p, id, amp = 0) {
  try { p.addEffect(id, id === "night_vision" ? 300 : 100, { amplifier: amp, showParticles: false }); } catch (e) {}
}
function hostiles(p, r) {
  try { return p.dimension.getEntities({ location: p.location, maxDistance: r, families: ["monster"] }); } catch (e) { return []; }
}

function applySet(p) {
  try {
    const eq = p.getComponent(EntityComponentTypes.Equippable);
    if (eq?.getEquipment(EquipmentSlot.Mainhand)?.typeId === "aetheria:celestial_blade") {
      buff(p, "speed", 0);
      buff(p, "regeneration", 0);
    }
  } catch (e) {}
  const g = gearOf(p);
  if (g.pieces < 2) return;
  const k = CLASS_KEY[p.getDynamicProperty("aetheria_class")], full = g.pieces >= 4, a = full && g.tier >= 2 ? 1 : 0, max = full && g.tier === 3;
  const allies = () => world.getPlayers({ location: p.location, maxDistance: 8 + 2 * g.tier });
  if (k === "guerreiro") { buff(p, "strength", a); if (full) buff(p, "resistance"); if (max) buff(p, "absorption", 1); }
  else if (k === "bruxo") { buff(p, "resistance", a); if (full) for (const e of hostiles(p, 3 + g.tier)) { try { e.addEffect("wither", 60, { amplifier: a }); } catch (err) {} } if (max) buff(p, "fire_resistance"); }
  else if (k === "mago") { if (full) buff(p, "regeneration"); if (max) { buff(p, "fire_resistance"); buff(p, "slow_falling"); } }
  else if (k === "paladino") { buff(p, "resistance", a); if (full) for (const q of allies()) buff(q, "regeneration"); if (max) buff(p, "absorption", 1); }
  else if (k === "vampiro") { buff(p, "speed", a); if (full) buff(p, "night_vision"); if (max) buff(p, "jump_boost", 1); }
  else if (k === "bardo") { for (const q of allies()) { buff(q, "speed", a); if (full) buff(q, "regeneration"); if (max) buff(q, "strength"); } }
  else if (k === "arqueiro") { buff(p, "speed", a); if (full) buff(p, "jump_boost", a); if (max) { buff(p, "slow_falling"); buff(p, "night_vision"); } }
  else if (k === "assassino") { buff(p, "speed", a); if (full && p.isSneaking) buff(p, "invisibility"); if (max) buff(p, "strength"); }
  buff(p, "resistance", Math.max(0, (g.tier || 1) - 1));
  if (max) particles(p.dimension, { x: p.location.x, y: p.location.y + 2.3, z: p.location.z }, k === "vampiro" || k === "guerreiro" ? "minecraft:basic_flame_particle" : "minecraft:endrod", 2);
}

const cooldowns = new Map();
const bosses = new Set();
const bossCd = new Map();
const busy = new Set();
const perfPreset = () => { const v = world.getDynamicProperty("aetheria_perf_preset"); if (v === "low" || v === "med" || v === "high") return v; return world.getDynamicProperty("aetheria_perf") === true ? "low" : "med"; };
const perfPresetOf = (p) => { try { const v = p.getDynamicProperty("aetheria_perf_preset"); if (v === "low" || v === "med" || v === "high") return v; } catch (e) {} return perfPreset(); };
const perfMode = () => perfPreset() === "low";
const hudNext = new Map(); const hudLast = new Map(); const minerScans = new Map();
const hudOn = (p) => p.getDynamicProperty("aetheria_hud_off") !== true;

function skillTierSafe(p, k) { try { return p.getDynamicProperty("aetheria_skill_" + k) ?? 0; } catch (e) { return 0; } }
const ready = (p, key, ticks) => {
  const k = p.id + ":" + key;
  const now = system.currentTick;
  if ((cooldowns.get(k) ?? -1) > now) return Math.ceil((cooldowns.get(k) - now) / 20);
  const real = Math.round(ticks * (1 - 0.06 * skillTierSafe(p, "arcane")));
  cooldowns.set(k, now + real);
  return 0;
};
const left = (p, key) => Math.max(0, Math.ceil(((cooldowns.get(p.id + ":" + key) ?? 0) - system.currentTick) / 20));

function msg(p, t) { try { p.sendMessage(t); } catch (e) {} }
function bar(p, t, pauseTicks = 45) {
  // Alertas entram DENTRO do card do HUD (ele não some mais durante o combate).
  // Só usa a actionbar legada quando o HUD está desligado ou sem classe escolhida.
  try {
    const showInCard = hudModeOf(p) !== "off" && !!p.getDynamicProperty("aetheria_class");
    if (showInCard) hudAlerts.set(p.id, { text: t, until: system.currentTick + Math.max(30, pauseTicks) });
    else p.onScreenDisplay.setActionBar(t);
  } catch (e) {}
}
function title(p, main, sub = "") {
  try {
    p.onScreenDisplay.setTitle(main, { stayDuration: 45, fadeInDuration: 6, fadeOutDuration: 12, subtitle: sub });
  } catch (e) { msg(p, `${main} ${sub}`); }
}
function sound(dim, loc, id) { try { dim.playSound(id, loc, { volume: 0.75, pitch: 1 }); } catch (e) {} }
function particles(dim, loc, id, n = 1) { const pr = perfPreset(); if (pr === "low") return; if (pr === "med") n = Math.min(n, 3); for (let i = 0; i < n; i++) { try { dim.spawnParticle(id, loc); } catch (e) {} } }
function inv(p) { return p.getComponent(EntityComponentTypes.Inventory)?.container; }
function countItem(p, id) { const c = inv(p); if (!c) return 0; let n = 0; for (let i = 0; i < c.size; i++) { const s = c.getItem(i); if (s && s.typeId === id) n += s.amount; } return n; }
function addItem(p, id, amount = 1, customSetup = null) {
  const c = inv(p); if (!c) return;
  const st = new ItemStack(id, amount);
  if (customSetup) { try { customSetup(st); } catch (e) {} }
  const leftOver = c.addItem(st);
  if (leftOver) { try { p.dimension.spawnItem(leftOver, p.location); } catch (e) {} }
}
function takeItem(p, id, amount) {
  const c = inv(p); if (!c || countItem(p, id) < amount) return false;
  let need = amount;
  for (let i = 0; i < c.size && need > 0; i++) {
    const s = c.getItem(i);
    if (s && s.typeId === id) {
      const take = Math.min(need, s.amount);
      s.amount -= take; need -= take;
      c.setItem(i, s.amount > 0 ? s : undefined);
    }
  }
  return need === 0;
}
function surfaceY(dim, x, z) {
  try { const b = dim.getTopmostBlock({ x: Math.floor(x), z: Math.floor(z) }); if (b) return b.location.y + 1; } catch (e) {}
  return 80;
}
function applyMaxHealth(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  const bonus = Math.min(60, 2 * (lvl - 1) + 4 * (p.getDynamicProperty("aetheria_skill_vital") ?? 0) + 4 * (classStageOf(p) - 1));
  if (bonus < 4) return;
  try { p.addEffect("health_boost", 20000000, { amplifier: Math.floor(bonus / 4) - 1, showParticles: false }); } catch (e) {}
}
function lookPoint(p, fallbackDist = 10) {
  try {
    const hit = p.getBlockFromViewDirection({ maxDistance: 32, includeLiquid: false });
    if (hit?.block) { const l = hit.block.location; return { x: l.x + 0.5, y: l.y + 0.5, z: l.z + 0.5 }; }
  } catch (e) {}
  const v = p.getViewDirection(), l = p.location;
  return { x: l.x + v.x * fallbackDist, y: l.y + v.y * fallbackDist + 1, z: l.z + v.z * fallbackDist };
}
function runeMult(p) { return 1 + 0.15 * (p.getDynamicProperty("aetheria_rune_stacks") ?? 0); }

function damageArea(p, center, radius, dmg, fx) {
  dmg = Math.round(dmg * gearMult(p) * runeMult(p) * (1 + 0.08 * skillTierSafe(p, "power")));
  let hit = 0;
  try {
    for (const e of p.dimension.getEntities({ location: center, maxDistance: radius })) {
      if (e.id === p.id || e.typeId.startsWith("aetheria:npc_") || e.typeId === "minecraft:player" || e.typeId === "minecraft:item" || e.hasTag("aetheria_companion")) continue;
      try { e.applyDamage(dmg, { cause: EntityDamageCause.entityAttack, damagingEntity: p }); hit++; } catch (err) {}
    }
  } catch (e) {}
  if (fx) { particles(p.dimension, center, fx, perfMode() ? 0 : 6); sound(p.dimension, center, "random.explode"); }
  return hit;
}

function spendMana(p, cost, label) {
  const cur = p.getDynamicProperty("aetheria_mana") ?? 100;
  if (cur < cost) { bar(p, `§cSem mana para ${label} (${cost} necessários, você tem ${cur}).`); return false; }
  p.setDynamicProperty("aetheria_mana", cur - cost);
  return true;
}

function awardXp(p, amount, why) {
  amount = Math.round(amount * (1 + 0.15 * skillTierSafe(p, "wise")));
  let lvl = p.getDynamicProperty("aetheria_level") ?? 1, xp = (p.getDynamicProperty("aetheria_xp") ?? 0) + amount;
  while (xp >= lvl * 100) {
    xp -= lvl * 100; const stBefore = lvl >= 20 ? 3 : lvl >= 10 ? 2 : 1; lvl++;
    const stAfter = lvl >= 20 ? 3 : lvl >= 10 ? 2 : 1;
    if (stAfter > stBefore && p.getDynamicProperty("aetheria_class")) { msg(p, `§6🛡 EVOLUÇÃO DE CLASSE! Sua armadura virtual subiu para o §eEstágio ${stAfter}§6 (Nv ${lvl}) — bônus progressivos aumentaram!`); particles(p.dimension, p.location, "minecraft:endrod", 16); }
    p.setDynamicProperty("aetheria_points", (p.getDynamicProperty("aetheria_points") ?? 0) + 1);
    try { p.addEffect("instant_health", 1, { amplifier: 3 }); } catch (e) {}
    particles(p.dimension, p.location, "minecraft:heart_particle", 8);
    sound(p.dimension, p.location, "random.levelup");
    title(p, `§a★ NÍVEL ${lvl}!`, "§d+1 Ponto de Habilidade · Vida Máxima ↑");
    msg(p, `§a★ NÍVEL ${lvl} ALCANÇADO! Vida máxima subiu e você ganhou §d1 ponto de habilidade§a — abra o Amuleto → Árvore de Habilidades.`);
  }
  if (lvl >= 5 && (p.getDynamicProperty("aetheria_m5") !== true)) {
    p.setDynamicProperty("aetheria_m5", true);
    msg(p, "§d👑 ULTIMATE DESBLOQUEADA! Abra o Amuleto e use a 4ª habilidade.");
    addItem(p, "aetheria:rune_power", 1);
  }
  if (lvl >= 10 && (p.getDynamicProperty("aetheria_m10") !== true)) {
    p.setDynamicProperty("aetheria_m10", true);
    addItem(p, "aetheria:mithril_ingot", 3);
    msg(p, "§aMarco de Nível 10: +3 barras de Mithril!");
  }
  p.setDynamicProperty("aetheria_level", lvl);
  p.setDynamicProperty("aetheria_xp", xp);
  applyMaxHealth(p);
  if (why) bar(p, `§e+${amount} XP §7(${why}) — Nível ${lvl}`);
}

function summary(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1, xp = p.getDynamicProperty("aetheria_xp") ?? 0;
  const mana = Math.round(p.getDynamicProperty("aetheria_mana") ?? 100);
  const cls = p.getDynamicProperty("aetheria_class") || "Sem classe";
  const st = p.getDynamicProperty("aetheria_rune_stacks") ?? 0;
  const armTxt = p.getDynamicProperty("aetheria_class") ? ` · Arm. Classe E${classStageOf(p)}` : "";
  return `Classe: ${cls} · Nv ${lvl} · XP ${xp}/${lvl * 100} · Mana ${mana}/100 · Forja +${st}${armTxt}`;
}

const CLASSES = [
  { id: "Guerreiro", desc: "Tanque melee. Girar Lâmina (área), Investida e Fúria.", weapon: "aetheria:guerreiro_1_arma",
    abilities: [{ k: "spin", n: "🌀 Girar Lâmina", cost: 20, cd: 100 }, { k: "dash", n: "⚔ Investida", cost: 10, cd: 120 }, { k: "fury", n: "🔥 Fúria", cost: 30, cd: 600 }, { k: "quake", n: "👑 Terremoto", cost: 50, cd: 1200, ult: true }] },
  { id: "Bruxo", desc: "Magia sombria de dreno e maldição. Rouba vida e enfraquece inimigos.", weapon: "aetheria:bruxo_1_arma",
    abilities: [{ k: "drain", n: "🧛 Dreno Sombrio", cost: 25, cd: 160 }, { k: "curse", n: "🕸 Maldição", cost: 30, cd: 220 }, { k: "portal", n: "🌀 Portal Sombrio", cost: 20, cd: 180 }, { k: "tentacles", n: "👑 Tentáculos do Abismo", cost: 50, cd: 1200, ult: true }] },
  { id: "Mago", desc: "Dano à distância. Bola de Fogo, Chuva Arcana e Teleporte.", weapon: "aetheria:mago_1_arma",
    abilities: [{ k: "fireball", n: "🔥 Bola de Fogo", cost: 35, cd: 140 }, { k: "rain", n: "☄ Chuva Arcana", cost: 40, cd: 240 }, { k: "blink", n: "✨ Teleporte Arcano", cost: 15, cd: 160 }, { k: "nova", n: "👑 Nova Arcana", cost: 50, cd: 1200, ult: true }] },
  { id: "Paladino", desc: "Suporte sagrado. Cura em Área, Julgamento e Égide.", weapon: "aetheria:paladino_1_arma",
    abilities: [{ k: "heal", n: "✚ Cura Sagrada", cost: 30, cd: 200 }, { k: "judgment", n: "⚖ Julgamento", cost: 25, cd: 180 }, { k: "aegis", n: "🛡 Égide Divina", cost: 30, cd: 600 }, { k: "ascension", n: "👑 Ascensão", cost: 50, cd: 1200, ult: true }] },
  { id: "Vampiro", desc: "Suga a vida dos inimigos. Forte à noite e em Lua Sangrenta.", weapon: "aetheria:vampiro_1_arma",
    abilities: [{ k: "leech", n: "🩸 Dreno de Vida", cost: 20, cd: 140 }, { k: "mist", n: "🌫 Névoa", cost: 20, cd: 300 }, { k: "bloodfury", n: "🩸 Fúria Sangrenta", cost: 30, cd: 600 }, { k: "crimson", n: "👑 Chuva Carmesim", cost: 50, cd: 1200, ult: true }] },
  { id: "Bardo", desc: "Música que cura e inspira aliados em área.", weapon: "aetheria:bardo_1_arma",
    abilities: [{ k: "songheal", n: "🎵 Canção Curadora", cost: 25, cd: 200 }, { k: "warsong", n: "🎶 Canção de Guerra", cost: 25, cd: 400 }, { k: "inspire", n: "✨ Solo Inspirador", cost: 20, cd: 300 }, { k: "symphony", n: "👑 Sinfonia Final", cost: 50, cd: 1200, ult: true }] },
  { id: "Arqueiro", desc: "Precisão e mobilidade. Chuva de Flechas, Passo Sombra e Foco.", weapon: "aetheria:arqueiro_1_arma",
    abilities: [{ k: "arrowrain", n: "🏹 Chuva de Flechas", cost: 30, cd: 200 }, { k: "shadowstep", n: "🌑 Passo Sombra", cost: 15, cd: 140 }, { k: "focus", n: "🎯 Foco Total", cost: 25, cd: 500 }, { k: "snipe", n: "👑 Tiro Final", cost: 45, cd: 1200, ult: true }] },
  { id: "Assassino", desc: "Golpes furtivos, veneno e invisibilidade.", weapon: "aetheria:assassino_1_arma",
    abilities: [{ k: "silentcut", n: "🗡 Corte Silencioso", cost: 25, cd: 180 }, { k: "venom", n: "☠ Peçonha", cost: 25, cd: 240 }, { k: "vanish", n: "🌑 Sumir", cost: 20, cd: 400 }, { k: "daggerstorm", n: "👑 Chuva de Adagas", cost: 50, cd: 1200, ult: true }] }
];
const COST = {};
for (const c of CLASSES) for (const a of c.abilities) COST[a.k] = a;

function getQuickAbility(p) {
  const cls = p.getDynamicProperty("aetheria_class") || "";
  const c = CLASSES.find(x => x.id === cls);
  if (!c) return null;
  const qk = p.getDynamicProperty("aetheria_quick_skill");
  return c.abilities.find(a => a.k === qk) || c.abilities[0];
}

function getQuickAbility2(p) {
  const cls = p.getDynamicProperty("aetheria_class") || "";
  const c = CLASSES.find(x => x.id === cls);
  if (!c) return null;
  const qk = p.getDynamicProperty("aetheria_quick_skill2");
  return c.abilities.find(a => a.k === qk) || c.abilities[3] || c.abilities[1] || c.abilities[0];
}

function giveQuickCastTokens(p, force = false) {
  try {
    const c = inv(p);
    if (!c) return;
    for (const [slot, id] of [[8, "aetheria:quick_cast_1"], [7, "aetheria:quick_cast_2"]]) {
      const cur = c.getItem(slot);
      if (cur?.typeId === id) continue;
      if (!cur || force) {
        if (cur && force) {
          const leftOver = c.addItem(cur.clone());
          if (leftOver) { try { p.dimension.spawnItem(leftOver, p.location); } catch (e) {} }
        }
        c.setItem(slot, new ItemStack(id, 1));
      }
    }
  } catch (e) {}
}

function castQuick(p, slot) {
  const qa = slot === 2 ? getQuickAbility2(p) : getQuickAbility(p);
  if (!qa) { bar(p, "§c⚡ Sem magia rápida — escolha uma classe primeiro."); return; }
  useAbility(p, qa.k);
}

async function openForm(p, build) {
  if (busy.has(p.id)) return;
  busy.add(p.id);
  try { const f = build(); const r = await f.show(p); return r; } catch (e) {} finally { busy.delete(p.id); }
}

const CLASS_ICONS = { "Guerreiro": "⚔", "Bruxo": "🔮", "Mago": "🔥", "Paladino": "⚖", "Vampiro": "🧛", "Bardo": "🎵", "Arqueiro": "🏹", "Assassino": "🗡" };

async function gearForm(p) {
  const cls = p.getDynamicProperty("aetheria_class"), k = CLASS_KEY[cls];
  if (!k) { msg(p, "§eEscolha uma classe primeiro."); return; }
  const g = gearOf(p), got = p.getDynamicProperty("aetheria_kit_" + k) === true;
  const f = new ActionFormData()
    .title(`🛡 Equipamento de ${cls}`)
    .body(`Armadura de classe: §eVIRTUAL automática§r (sem ocupar inventário)\nEstágio atual: §e${g.tier || "-"}§r (Nv 1-9 = E1 · Nv 10-19 = E2 · Nv 20+ = E3) · Arma: §e${g.weapon || "-"}§r\nBônus do conjunto: ${SET_TEXT[k]}.\n\nAs armaduras de minério (Aço/Mithril/Adamantita etc.) continuam equipáveis normalmente e somam com a virtual.`)
    .button(got ? "Conjunto visual Estágio 1 já recebido" : "🎁 Receber conjunto 3D VISUAL Estágio 1 (opcional)")
    .button("Fechar");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection !== 0 || got || p.getDynamicProperty("aetheria_kit_" + k) === true) return;
  p.setDynamicProperty("aetheria_kit_" + k, true);
  for (const s of ["capacete", "peitoral", "calcas", "botas", "arma"]) addItem(p, `aetheria:${k}_1_${s}`, 1);
  msg(p, `§aConjunto 3D VISUAL de ${cls} recebido (cosmético — o bônus de classe já é virtual e automático).`);
  sound(p.dimension, p.location, "random.levelup");
}

async function classForm(p) {
  const r = await openForm(p, () => {
    const f = new ActionFormData()
      .title("⚔ Escolha sua Classe")
      .body(summary(p) + "\n\n8 classes! Atalhos sem abrir GUI: botões ⚡1/⚡2 na tela (abaixo do pular) ou Agache + Arma/Amuleto. Sua armadura de classe é VIRTUAL e evolui nos Nv 10/20.");
    for (const c of CLASSES) f.button(`${CLASS_ICONS[c.id] ?? "✨"} ${c.id}\n§8${c.desc}`, UI_ICONS["cls_" + CLASS_KEY[c.id]]);
    return f;
  });
  if (!r || r.canceled || r.selection === undefined) return;
  const c = CLASSES[r.selection];
  p.setDynamicProperty("aetheria_class", c.id);
  p.setDynamicProperty("aetheria_quick_skill", c.abilities[0].k);
  p.setDynamicProperty("aetheria_quick_skill2", (c.abilities[3] || c.abilities[1] || c.abilities[0]).k);
  const k = CLASS_KEY[c.id];
  addItem(p, c.weapon, 1);
  giveQuickCastTokens(p);
  msg(p, `§aVocê escolheu §e${c.id}§a! Arma 3D inicial entregue + §bArmadura de classe VIRTUAL (Estágio 1)§a — evolui nos Nv 10 e 20. Atalhos: botões ⚡1/⚡2 na tela (abaixo do pular) ou agachar + usar arma/amuleto.`);
  sound(p.dimension, p.location, "random.levelup");
}

function useAbility(p, key) {
  const a = COST[key]; if (!a) return;
  const wait = ready(p, key, a.cd); if (wait > 0) { bar(p, `§c${a.n} em recarga: ${wait}s`); return; }
  if (a.ult && (p.getDynamicProperty("aetheria_level") ?? 1) < 5) { cooldowns.delete(p.id + ":" + key); bar(p, "§d👑 Ultimate requer Nível 5."); return; }
  if (!spendMana(p, a.cost, a.n)) { cooldowns.delete(p.id + ":" + key); return; }
  const dim = p.dimension, loc = p.location, view = p.getViewDirection();
  bar(p, `§b⚡ ${a.n} §7(-${a.cost} mana)`);
  try {
    if (key === "spin") { damageArea(p, loc, 4, 9, "minecraft:basic_crit_particle"); p.applyImpulse({ x: view.x * 0.4, y: 0.25, z: view.z * 0.4 }); }
    else if (key === "dash" || key === "shadowstep") { p.applyImpulse({ x: view.x * 1.9, y: 0.35, z: view.z * 1.9 }); particles(dim, loc, key === "dash" ? "minecraft:basic_crit_particle" : "minecraft:endrod", 8); sound(dim, loc, "mob.player.jump"); }
    else if (key === "fury") { p.addEffect("strength", 400, { amplifier: 1 }); p.addEffect("speed", 400, { amplifier: 0 }); }
    else if (key === "focus") { p.addEffect("strength", 400, { amplifier: 0 }); p.addEffect("speed", 400, { amplifier: 1 }); }
    else if (key === "fireball") { const t = lookPoint(p); try { dim.createExplosion(t, 2, { breakBlocks: false, allowUnderwater: true }); } catch (e) {} damageArea(p, t, 5, 14, "minecraft:basic_flame_particle"); }
    else if (key === "rain") { const t = lookPoint(p); for (let i = 0; i < 5; i++) system.runTimeout(() => { const c2 = { x: t.x + (Math.random() - 0.5) * 6, y: t.y, z: t.z + (Math.random() - 0.5) * 6 }; damageArea(p, c2, 2.5, 8, "minecraft:basic_flame_particle"); }, i * 4); }
    else if (key === "arrowrain") { const t = lookPoint(p); for (let i = 0; i < 6; i++) system.runTimeout(() => { try { dim.spawnEntity("minecraft:arrow", { x: t.x + (Math.random() - 0.5) * 8, y: t.y + 9, z: t.z + (Math.random() - 0.5) * 8 }); } catch (e) {} }, i * 3); damageArea(p, t, 4, 6, "minecraft:basic_crit_particle"); }
    else if (key === "blink") { const t = lookPoint(p, 12); const y = surfaceY(dim, t.x, t.z); particles(dim, loc, "minecraft:endrod", 10); p.teleport({ x: t.x, y, z: t.z }); particles(dim, p.location, "minecraft:endrod", 10); }
    else if (key === "heal") { for (const q of world.getPlayers({ location: loc, maxDistance: 8 })) { try { q.addEffect("instant_health", 1, { amplifier: 2 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 8); }
    else if (key === "judgment") { damageArea(p, lookPoint(p), 5, 13, "minecraft:endrod"); }
    else if (key === "aegis") { p.addEffect("resistance", 400, { amplifier: 1 }); p.addEffect("regeneration", 400, { amplifier: 0 }); }
    else if (key === "quake") { damageArea(p, loc, 7, 20, "minecraft:explosion_particle"); try { for (const e of dim.getEntities({ location: loc, maxDistance: 7 })) if (e.id !== p.id) { try { e.applyImpulse({ x: 0, y: 0.9, z: 0 }); } catch (err) {} } } catch (e) {} sound(dim, loc, "random.explode"); }
    else if (key === "nova") { particles(dim, loc, "minecraft:endrod", 16); damageArea(p, loc, 8, 18, "minecraft:basic_flame_particle"); }
    else if (key === "snipe") { const t = lookPoint(p, 20); damageArea(p, t, 2.5, 34, "minecraft:basic_crit_particle"); sound(dim, t, "random.bow"); }
    else if (key === "ascension") { for (const q of world.getPlayers({ location: loc, maxDistance: 12 })) { try { q.addEffect("instant_health", 1, { amplifier: 3 }); q.addEffect("resistance", 300, { amplifier: 1 }); } catch (e) {} } damageArea(p, loc, 12, 16, "minecraft:endrod"); particles(dim, loc, "minecraft:heart_particle", 12); }
    else if (key === "drain") { damageArea(p, lookPoint(p), 4, 11, "minecraft:basic_flame_particle"); try { p.addEffect("instant_health", 1, { amplifier: 1 }); } catch (e) {} }
    else if (key === "curse") { const t = lookPoint(p); damageArea(p, t, 5, 9, "minecraft:basic_flame_particle"); try { for (const e of dim.getEntities({ location: t, maxDistance: 5 })) if (e.id !== p.id && !e.typeId.startsWith("aetheria:npc_")) { try { e.addEffect("weakness", 300, { amplifier: 1 }); e.addEffect("poison", 200, { amplifier: 0 }); } catch (err) {} } } catch (e) {} }
    else if (key === "portal") { const t = lookPoint(p, 12); const y = surfaceY(dim, t.x, t.z); particles(dim, loc, "minecraft:endrod", 10); p.teleport({ x: t.x, y, z: t.z }); damageArea(p, p.location, 3.5, 8, "minecraft:basic_flame_particle"); }
    else if (key === "tentacles") { const t = lookPoint(p); for (let i = 0; i < 6; i++) system.runTimeout(() => { const c2 = { x: t.x + (Math.random() - 0.5) * 8, y: t.y, z: t.z + (Math.random() - 0.5) * 8 }; damageArea(p, c2, 2.5, 10, "minecraft:basic_flame_particle"); }, i * 5); }
    else if (key === "leech") { const hits = damageArea(p, loc, 3.5, 10, "minecraft:basic_crit_particle"); if (hits > 0) { try { p.addEffect("instant_health", 1, { amplifier: Math.min(3, hits) }); } catch (e) {} } }
    else if (key === "mist") { p.addEffect("invisibility", 200, { amplifier: 0 }); p.addEffect("speed", 200, { amplifier: 1 }); particles(dim, loc, "minecraft:endrod", 8); }
    else if (key === "bloodfury") { p.addEffect("strength", 400, { amplifier: 1 }); p.addEffect("regeneration", 400, { amplifier: 1 }); }
    else if (key === "crimson") { const hits = damageArea(p, loc, 7, 18, "minecraft:basic_crit_particle"); if (hits > 0) { try { p.addEffect("instant_health", 1, { amplifier: 3 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 14); }
    else if (key === "songheal") { for (const q of world.getPlayers({ location: loc, maxDistance: 10 })) { try { q.addEffect("instant_health", 1, { amplifier: 1 }); q.addEffect("regeneration", 200, { amplifier: 0 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 10); sound(dim, loc, "random.levelup"); }
    else if (key === "warsong") { for (const q of world.getPlayers({ location: loc, maxDistance: 10 })) { try { q.addEffect("strength", 300, { amplifier: 0 }); q.addEffect("speed", 300, { amplifier: 0 }); } catch (e) {} } particles(dim, loc, "minecraft:endrod", 8); }
    else if (key === "inspire") { p.addEffect("speed", 400, { amplifier: 1 }); p.addEffect("jump_boost", 400, { amplifier: 0 }); awardXp(p, 15, "Solo Inspirador"); }
    else if (key === "symphony") { damageArea(p, loc, 9, 15, "minecraft:endrod"); for (const q of world.getPlayers({ location: loc, maxDistance: 12 })) { try { q.addEffect("instant_health", 1, { amplifier: 2 }); } catch (e) {} } particles(dim, loc, "minecraft:heart_particle", 16); }
    else if (key === "silentcut") { const t = lookPoint(p, 14); const y = surfaceY(dim, t.x, t.z); p.teleport({ x: t.x, y, z: t.z }); damageArea(p, p.location, 2.5, 16, "minecraft:basic_crit_particle"); }
    else if (key === "venom") { const t = lookPoint(p); damageArea(p, t, 4, 7, "minecraft:basic_flame_particle"); try { for (const e of dim.getEntities({ location: t, maxDistance: 4 })) if (e.id !== p.id && !e.typeId.startsWith("aetheria:npc_")) { try { e.addEffect("poison", 300, { amplifier: 1 }); } catch (err) {} } } catch (e) {} }
    else if (key === "vanish") { p.addEffect("invisibility", 300, { amplifier: 0 }); p.addEffect("speed", 300, { amplifier: 2 }); }
    else if (key === "daggerstorm") { const t = lookPoint(p); for (let i = 0; i < 7; i++) system.runTimeout(() => { const c2 = { x: t.x + (Math.random() - 0.5) * 7, y: t.y, z: t.z + (Math.random() - 0.5) * 7 }; damageArea(p, c2, 2, 9, "minecraft:basic_crit_particle"); }, i * 4); }
  } catch (e) { bar(p, "§cA habilidade falhou. Tente olhar para um alvo mais perto."); }
}

async function quickSkillForm(p, c) {
  const q1 = getQuickAbility(p), q2 = getQuickAbility2(p);
  const slotPick = new ActionFormData()
    .title("⚡ Dual Quick-Cast Mobile")
    .body(`Configure seus 2 atalhos instantâneos de combate (sem abrir menu!):\n• §e⚡1 Arma (Agachar + Botão)§r: §b${q1?.n ?? "-"}\n• §d⚡2 Amuleto (Agachar + Botão)§r: §b${q2?.n ?? "-"}`)
    .button(`⚡1 Slot da Arma\n§8Atual: ${q1?.n ?? "-"}`, UI_ICONS["cls_" + CLASS_KEY[c.id]])
    .button(`⚡2 Slot do Amuleto\n§8Atual: ${q2?.n ?? "-"}`, UI_ICONS.hub_skills);
  const sr = await openForm(p, () => slotPick);
  if (!sr || sr.canceled || sr.selection === undefined) return;
  const isSlot2 = sr.selection === 1;
  const cur = isSlot2 ? q2 : q1;
  const f = new ActionFormData()
    .title(isSlot2 ? "⚡2 Magia do Amuleto" : "⚡1 Magia da Arma")
    .body(`Escolha qual habilidade será lançada ao §eAgachar + Toque no Botão§r segurando ${isSlot2 ? "o §dAmuleto" : "sua §eArma"}§r:`);
  for (const a of c.abilities) f.button(`${a.n}${cur?.k === a.k ? " §a[ATIVA]" : ""}\n§8Mana ${a.cost} · Recarga ${Math.round(a.cd / 20)}s`, UI_ICONS.hub_skills);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const chosen = c.abilities[r.selection];
  p.setDynamicProperty(isSlot2 ? "aetheria_quick_skill2" : "aetheria_quick_skill", chosen.k);
  bar(p, `§a${isSlot2 ? "⚡2 Amuleto" : "⚡1 Arma"} definido: ${chosen.n}`);
  sound(p.dimension, p.location, "random.orb");
}

async function abilityForm(p) {
  const cls = p.getDynamicProperty("aetheria_class") || "";
  const c = CLASSES.find(x => x.id === cls);
  if (!c) { msg(p, "§eVocê ainda não tem classe. Use o §bPergaminho de Classe§e ou fale com o Treinador Kael."); classForm(p); return; }
  const q1 = getQuickAbility(p), q2 = getQuickAbility2(p), realm = currentRealm(p);
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1, xp = p.getDynamicProperty("aetheria_xp") ?? 0;
  const mana = Math.round(p.getDynamicProperty("aetheria_mana") ?? 100);
  const f = new ActionFormData()
    .title(`✦ ${c.id} — Central RPG`)
    .body(`Reino: ${realm.color}${realm.name}§r · Nv.§e${lvl}§r (${xp}/${lvl * 100} XP)\n💧 Mana: ${meterBar(mana, 100, 10, "§b", "§8")} §f${mana}/100\n⚡1 Arma: §e${q1?.n ?? "-"}§r · ⚡2 Amuleto: §d${q2?.n ?? "-"}§r`);
  const clsIcon = UI_ICONS["cls_" + CLASS_KEY[c.id]] || UI_ICONS.hub_skills;
  for (const a of c.abilities) {
    const cd = left(p, a.k);
    const badge = a.ult && lvl < 5 ? "§8🔒 Nv.5" : cd > 0 ? `§c⏳ ${cd}s` : "§a● PRONTA";
    f.button(`${a.n}  ${badge}\n§8Mana ${a.cost}${q1?.k === a.k ? " · ⚡1" : ""}${q2?.k === a.k ? " · ⚡2" : ""}`, clsIcon);
  }
  f.button("⚡ Configurar Dual Quick-Cast\n§8Atalhos ⚡1 (Arma) e ⚡2 (Amuleto)", UI_ICONS.hub_skills);
  f.button("🌀 Portal dos 4 Reinos\n§8Overworld · Ignis · Éter Celeste · Abismo", UI_ICONS.hub_portal);
  f.button("🌳 Árvore de Talentos\n§8Gaste pontos de nível", UI_ICONS.hub_tree);
  f.button("⚒ Forja Rúnica Mobile\n§8Raridade, Elementos e Reparo", UI_ICONS.hub_forge);
  f.button("🌀 Fenda Arcana (5 Ondas)\n§8Arena progressiva de recompensas", UI_ICONS.hub_rift);
  f.button("⚙ Layout HUD & Performance\n§8Card Top-Left / Compacto / FPS", UI_ICONS.hub_hud);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const n = c.abilities.length;
  if (r.selection < n) useAbility(p, c.abilities[r.selection].k);
  else if (r.selection === n) quickSkillForm(p, c);
  else if (r.selection === n + 1) dimensionForm(p);
  else if (r.selection === n + 2) skillForm(p);
  else if (r.selection === n + 3) forgeForm(p);
  else if (r.selection === n + 4) riftForm(p);
  else perfForm(p);
}

// ---------- Forja Rúnica Mobile (Raridade, Lore Colorido, Elementos e Reparo) ----------
const RARITIES = [
  { name: "Comum", color: "§7", bonus: 0 },
  { name: "Incomum +1", color: "§a", bonus: 15 },
  { name: "Raro +2", color: "§9", bonus: 30 },
  { name: "Épico +3", color: "§5", bonus: 45 },
  { name: "Lendário +4", color: "§6", bonus: 60 },
  { name: "MÍTICO +5", color: "§d✦ ", bonus: 75 }
];
const ELEMENTS = {
  flame: { label: "§c🔥 Chama Solar", rune: "aetheria:rune_flame", desc: "Incendeia inimigos por 4s no golpe" },
  bolt: { label: "§b⚡ Trovão Etéreo", rune: "aetheria:rune_speed", desc: "Choque crítico + Velocidade curta no golpe" },
  blood: { label: "§4🩸 Sangue Vital", rune: "aetheria:rune_vitality", desc: "Drena vida do alvo a cada golpe" },
  force: { label: "§6💥 Impacto Rúnico", rune: "aetheria:rune_power", desc: "+3 de dano físico puro ao golpear" }
};

function prettyId(typeId) {
  return typeId.replace("aetheria:", "").replace("minecraft:", "").replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
}

function updateWeaponLore(item, rank, elemKey) {
  const rar = RARITIES[Math.min(5, rank)];
  const baseName = (item.nameTag || prettyId(item.typeId)).replace(/^§.[✦ ]*|\s*\[.*\]$/g, "").trim();
  item.nameTag = `${rar.color}${baseName} [${rar.name.replace("✦ ", "")}]`;
  const lore = [`§7Raridade: ${rar.color}${rar.name}`, `§7Poder de Habilidade: §a+${rar.bonus}%`];
  if (elemKey && ELEMENTS[elemKey]) {
    lore.push(`§7Elemento: ${ELEMENTS[elemKey].label}`);
    lore.push(`§8» ${ELEMENTS[elemKey].desc}`);
  }
  try { item.setLore(lore); } catch (e) {}
}

async function forgeForm(p) {
  const c = inv(p); if (!c) return;
  const found = [];
  for (let i = 0; i < c.size; i++) {
    const it = c.getItem(i);
    if (it && isForgeableWeapon(it.typeId)) found.push({ slot: i, item: it });
  }
  if (!found.length) {
    msg(p, "§eTenha pelo menos uma arma de Aetheria no inventário para usar a Forja Rúnica!");
    return;
  }
  let target = found[0];
  if (found.length > 1) {
    const pick = new ActionFormData().title("⚒ Forja Rúnica — Escolha a Arma").body("Selecione qual arma do seu inventário deseja aprimorar:");
    for (const w of found) pick.button(`${w.item.nameTag || prettyId(w.item.typeId)}\nSlot ${w.slot + 1}`);
    const pr = await openForm(p, () => pick);
    if (!pr || pr.canceled || pr.selection === undefined) return;
    target = found[pr.selection];
  }
  const curRank = p.getDynamicProperty("aetheria_rune_stacks") ?? 0;
  const curElem = p.getDynamicProperty("aetheria_weapon_elem") || "";
  const f = new ActionFormData()
    .title("⚒ Forja Rúnica Mobile")
    .body(`Arma: §e${target.item.nameTag || prettyId(target.item.typeId)}§r\nNível de Forja atual: §d+${curRank}/5§r (${RARITIES[Math.min(5, curRank)].name})\nElemento ativo: ${ELEMENTS[curElem]?.label ?? "§7Nenhum"}\n\nPepitas de Mithril: §b${countItem(p, "aetheria:mithril_nugget")}§r · Barras: §b${countItem(p, "aetheria:mithril_ingot")}§r`)
    .button(curRank >= 5 ? "✦ Raridade no MÁXIMO (+5)" : `⬆ Reforjar Raridade (+${curRank + 1})\n§8Custo: ${curRank < 3 ? "2 Pepitas de Mithril" : "1 Barra de Mithril"}`, UI_ICONS.hub_forge)
    .button("🔥 Infundir Chama Solar\n§81 Runa de Chama", "textures/items/rune_flame.png")
    .button("⚡ Infundir Trovão Etéreo\n§81 Runa de Velocidade", "textures/items/rune_speed.png")
    .button("🩸 Infundir Sangue Vital\n§81 Runa de Vitalidade", "textures/items/rune_vitality.png")
    .button("💥 Infundir Impacto Rúnico\n§81 Runa de Poder", "textures/items/rune_power.png")
    .button("🔧 Reparar Durabilidade 100%\n§81 Pepita de Mithril", "textures/items/mithril_nugget.png");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const fresh = c.getItem(target.slot);
  if (!fresh || fresh.typeId !== target.item.typeId) return;

  if (r.selection === 0) {
    if (curRank >= 5) { bar(p, "§d✦ Sua Forja Rúnica já está no nível MÍTICO +5!"); return; }
    const payId = curRank < 3 ? "aetheria:mithril_nugget" : "aetheria:mithril_ingot";
    const payAmt = curRank < 3 ? 2 : 1;
    if (!takeItem(p, payId, payAmt)) { bar(p, `§cFaltam materiais (${payAmt}x ${prettyId(payId)}).`); return; }
    const nextRank = curRank + 1;
    p.setDynamicProperty("aetheria_rune_stacks", nextRank);
    updateWeaponLore(fresh, nextRank, curElem);
    c.setItem(target.slot, fresh);
    particles(p.dimension, p.location, "minecraft:endrod", 14);
    sound(p.dimension, p.location, "random.anvil_use");
    title(p, `${RARITIES[nextRank].color}${RARITIES[nextRank].name}!`, `§7Poder de Habilidade +${RARITIES[nextRank].bonus}%`);
  } else if (r.selection >= 1 && r.selection <= 4) {
    const eKey = ["flame", "bolt", "blood", "force"][r.selection - 1];
    const info = ELEMENTS[eKey];
    if (!takeItem(p, info.rune, 1)) { bar(p, `§cVocê precisa de 1x ${prettyId(info.rune)}.`); return; }
    p.setDynamicProperty("aetheria_weapon_elem", eKey);
    updateWeaponLore(fresh, Math.max(1, curRank), eKey);
    if (curRank < 1) p.setDynamicProperty("aetheria_rune_stacks", 1);
    c.setItem(target.slot, fresh);
    particles(p.dimension, p.location, "minecraft:basic_flame_particle", 12);
    sound(p.dimension, p.location, "block.enchanting_table.use");
    msg(p, `§a⚒ Elemento ${info.label}§a infundido na sua arma! (${info.desc})`);
  } else if (r.selection === 5) {
    if (!takeItem(p, "aetheria:mithril_nugget", 1)) { bar(p, "§cVocê precisa de 1x Pepita de Mithril para reparar."); return; }
    try {
      const dur = fresh.getComponent(EntityComponentTypes.Durability) ?? fresh.getComponent("minecraft:durability");
      if (dur) dur.damage = 0;
    } catch (e) {}
    c.setItem(target.slot, fresh);
    sound(p.dimension, p.location, "random.anvil_use");
    bar(p, "§a🔧 Arma totalmente reparada!");
  }
}

// ---------- Fenda Arcana (Desafio Procedural de 5 Ondas) ----------
const RIFT_WAVES = [
  [["aetheria:goblin_scout", 4]],
  [["aetheria:goblin_scout", 3], ["aetheria:shadow_skeleton", 2]],
  [["aetheria:shadow_skeleton", 3], ["aetheria:crystal_golem", 2]],
  [["aetheria:crystal_golem", 3], ["aetheria:shadow_skeleton", 3]],
  [["aetheria:crystal_golem", 2], ["aetheria:ancient_golem", 1]]
];

function spawnRiftWave(p, state) {
  const dim = p.dimension, center = state.center;
  state.entities = [];
  const waveDef = RIFT_WAVES[state.wave - 1];
  title(p, `§d🌀 FENDA — ONDA ${state.wave}/5`, state.wave === 5 ? "§c⚠ GUARDIÃO DA FENDA DESPERTOU!" : "§eDerrote todos os monstros da fenda!");
  sound(dim, center, "mob.evocation_illager.prepare_summon");
  for (let a = 0; a < 12; a++) {
    const ang = (a / 12) * Math.PI * 2;
    particles(dim, { x: center.x + Math.cos(ang) * 8, y: center.y + 0.5, z: center.z + Math.sin(ang) * 8 }, "minecraft:endrod", 2);
  }
  for (const [mobId, count] of waveDef) {
    for (let i = 0; i < count; i++) {
      const ang = Math.random() * Math.PI * 2, dist = 5 + Math.random() * 4;
      const x = center.x + Math.cos(ang) * dist, z = center.z + Math.sin(ang) * dist;
      try {
        const m = dim.spawnEntity(mobId, { x, y: surfaceY(dim, x, z), z });
        m.nameTag = state.wave === 5 && mobId === "aetheria:ancient_golem" ? "§5⚡ Guardião da Fenda" : `§d[Fenda ${state.wave}/5] §f${MOB_NAMES[mobId] ?? "Invasor"}`;
        try { m.addTag("aetheria_rift_mob"); } catch (e) {}
        if (mobId === "aetheria:ancient_golem") bosses.add(m);
        state.entities.push(m);
      } catch (e) {}
    }
  }
}

async function riftForm(p) {
  const clears = p.getDynamicProperty("aetheria_rift_clears") ?? 0;
  const cur = activeRifts.get(p.id);
  const f = new ActionFormData()
    .title("🌀 Fenda Arcana — Arena de Ondas")
    .body(`Fendas concluídas: §d${clears}§r\n${cur ? `§eOnda ativa: ${cur.wave}/5 (${cur.entities.filter(valid).length} inimigos restantes)§r\n` : ""}\nEnfrente 5 ondas crescentes de monstros sem sair da arena (raio de 45 blocos) para ganhar §bXP massivo, Mithril, Runas e Adamantita§r!`)
    .button(cur ? "⚠ Cancelar Fenda Atual" : "🌀 Abrir Fenda Arcana Aqui!")
    .button("Fechar");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection !== 0) return;
  if (cur) {
    for (const e of cur.entities) { if (valid(e)) { try { e.remove(); } catch (err) {} } }
    activeRifts.delete(p.id);
    msg(p, "§eFenda Arcana encerrada.");
    return;
  }
  const state = { wave: 1, center: { x: p.location.x, y: p.location.y, z: p.location.z }, entities: [] };
  activeRifts.set(p.id, state);
  spawnRiftWave(p, state);
}

const SKILL_BRANCHES = [
  { key: "power", name: "⚔ Fúria Bélica (Combate)", desc: "+8% dano das habilidades/nível · Java v4.3: 6 nós (Crítico, Frenesi, Ultimate)" },
  { key: "vital", name: "🛡 Bastião Imortal (Guardião)", desc: "+4 vida máxima/nível · Java v4.3: 6 nós (Armadura, Espinhos, Égide Fênix)" },
  { key: "arcane", name: "🔮 Fluxo Astral (Arcano)", desc: "+mana/s e recargas −6%/nível · Java v4.3: 6 nós (Mana, CDR, Ressonância)" },
  { key: "wise", name: "🏹 Senda do Caçador (Exploração)", desc: "+15% XP/nível · Java v4.3: 6 nós (Esquiva, Drops, Martelo +12%)" }
];
async function skillForm(p) {
  const pts = p.getDynamicProperty("aetheria_points") ?? 0;
  const f = new ActionFormData().title("🌳 Árvore de Habilidades (4 Ramos)").body(`Pontos disponíveis: §d${pts}§r (1 por nível)\n\n4 ramos sincronizados com Java v4.3:\n§cFúria Bélica§r · §bFluxo Astral§r · §6Bastião Imortal§r · §aSenda do Caçador§r\n\nDesbloqueie cada ramo em ordem (I → II → III).`);
  for (const b of SKILL_BRANCHES) {
    const t = skillTierSafe(p, b.key);
    f.button(`${b.name} — Nível ${t}/3\n§8${b.desc}${t >= 3 ? " · MÁXIMO" : pts >= 1 ? " · Aprimorar (1 ponto)" : " · Sem pontos"}`, UI_ICONS["branch_" + b.key]);
  }
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const b = SKILL_BRANCHES[r.selection], t = skillTierSafe(p, b.key), cur = p.getDynamicProperty("aetheria_points") ?? 0;
  if (t >= 3) { bar(p, "§cEsse ramo já está no máximo."); return; }
  if (cur < 1) { bar(p, "§cSem pontos. Suba de nível para ganhar pontos."); return; }
  p.setDynamicProperty("aetheria_points", cur - 1);
  p.setDynamicProperty("aetheria_skill_" + b.key, t + 1);
  if (b.key === "vital") applyMaxHealth(p);
  msg(p, `§d🌳 ${b.name} → Nível ${t + 1}/3 desbloqueado! Pontos restantes: ${cur - 1}`);
  sound(p.dimension, p.location, "random.levelup");
}

const SUBCLASSES = [
  { id: "Minerador", desc: "Detector de mithril e pele de pedra no subsolo.", abilities: [{ k: "miner_scan", n: "⛏ Detectar Minérios", cost: 20, cd: 200 }, { k: "miner_skin", n: "🪨 Pele de Pedra", cost: 20, cd: 600 }] },
  { id: "Lenhador", desc: "Força da floresta e cura natural.", abilities: [{ k: "lumber_fury", n: "🌲 Fúria da Floresta", cost: 20, cd: 600 }, { k: "lumber_call", n: "🍃 Chamada da Natureza", cost: 25, cd: 400 }] },
  { id: "Explorador", desc: "Velocidade, salto e mapas do tesouro.", abilities: [{ k: "explorer_swift", n: "🧭 Passo do Viajante", cost: 15, cd: 600 }, { k: "explorer_treasure", n: "🗺 Marcar Tesouro", cost: 10, cd: 1200 }] },
  { id: "Lutador", desc: "Dano corpo a corpo e postura defensiva.", abilities: [{ k: "fighter_fist", n: "👊 Punho de Aço", cost: 20, cd: 200 }, { k: "fighter_stance", n: "🛡 Postura", cost: 20, cd: 600 }] },
  { id: "Comerciante", desc: "−1 no preço de tudo na Mira e sorte nos negócios.", abilities: [{ k: "merchant_luck", n: "🍀 Sorte do Mercado", cost: 10, cd: 600 }, { k: "merchant_bargain", n: "🪙 Pechincha (passiva)", cost: 0, cd: 0 }] }
];
async function subclassForm(p) {
  const cur = p.getDynamicProperty("aetheria_subclass") || "nenhuma";
  const f = new ActionFormData().title("🎓 Subclasse / Profissão").body(`Atual: §e${cur}§r\n\nAs subclasses são profissões secundárias: qualquer classe pode ter uma.`);
  for (const s of SUBCLASSES) f.button(`${s.id}\n${s.desc}`);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  p.setDynamicProperty("aetheria_subclass", SUBCLASSES[r.selection].id);
  msg(p, `§aProfissão escolhida: §e${SUBCLASSES[r.selection].id}§a! Fale com Kael para usar as habilidades dela.`);
  sound(p.dimension, p.location, "random.levelup");
}
function trySub(p, key, cd, cost, label) {
  const w = ready(p, key, cd);
  if (w > 0) { bar(p, `§c${label} em recarga: ${w}s`); return false; }
  if (cost > 0 && !spendMana(p, cost, label)) { cooldowns.delete(p.id + ":" + key); return false; }
  return true;
}
function minerScan(p) {
  if (minerScans.has(p.id)) { bar(p, "§e⛏ Varredura de minérios em andamento..."); return; }
  const dim = p.dimension, ox = Math.floor(p.location.x), oy = Math.floor(p.location.y), oz = Math.floor(p.location.z);
  const ORES = { "aetheria:mithril_ore": "Mithril", "aetheria:aco_ore": "Aço Rochoso", "aetheria:ambar_ore": "Âmbar", "aetheria:adamantita_ore": "Adamantita" };
  const coords = [];
  for (let dx = -28; dx <= 28; dx += 4) for (let dz = -28; dz <= 28; dz += 4) for (let y = oy - 32; y <= oy + 12; y += 3) coords.push({ x: ox + dx, y, z: oz + dz });
  let i = 0, best = null, bestD = 1e18;
  bar(p, "§b⛏ Varrendo minérios (fatiado para não travar no celular)...");
  const handle = system.runInterval(() => {
    const per = perfPresetOf(p) === "low" ? 80 : 200;
    const end = Math.min(coords.length, i + per);
    for (; i < end; i++) { const c = coords[i]; try { const b = dim.getBlock(c); if (b && ORES[b.typeId]) { const d2 = (c.x - ox) ** 2 + (c.z - oz) ** 2 + (c.y - oy) ** 2; if (d2 < bestD) { bestD = d2; best = { loc: b.location, name: ORES[b.typeId] }; } } } catch (e) {} }
    if (i >= coords.length) {
      system.clearRun(handle); minerScans.delete(p.id);
      if (best) { particles(dim, best.loc, "minecraft:endrod", 12); sound(dim, best.loc, "random.anvil_use"); msg(p, `§b⛏ ${best.name} detectado perto de §eX ${best.loc.x}, Y ${best.loc.y}, Z ${best.loc.z}§b!`); }
      else bar(p, "§cNenhum minério a 28 blocos. Profundidades: Aço −20..45 · Âmbar 5..65 · Mithril −55..−8 · Adamantita −55..−25.");
    }
  }, 1);
  minerScans.set(p.id, handle);
}
function subAbility(p, key) {
  const dim = p.dimension, loc = p.location;
  if (key === "merchant_bargain") { bar(p, "§e🪙 Pechincha ativa: −1 no preço de qualquer item da Mira."); return; }
  const defs = { miner_scan: [200, 20, "Detectar Minérios"], miner_skin: [600, 20, "Pele de Pedra"], lumber_fury: [600, 20, "Fúria da Floresta"], lumber_call: [400, 25, "Chamada da Natureza"], explorer_swift: [600, 15, "Passo do Viajante"], explorer_treasure: [1200, 10, "Marcar Tesouro"], fighter_fist: [200, 20, "Punho de Aço"], fighter_stance: [600, 20, "Postura"], merchant_luck: [600, 10, "Sorte do Mercado"] };
  const d = defs[key]; if (!d || !trySub(p, key, d[0], d[1], d[2])) return;
  try {
    if (key === "miner_scan") minerScan(p);
    else if (key === "miner_skin") p.addEffect("resistance", 400, { amplifier: 1 });
    else if (key === "lumber_fury") { p.addEffect("strength", 400, { amplifier: 1 }); p.addEffect("speed", 400, { amplifier: 0 }); }
    else if (key === "lumber_call") { p.addEffect("instant_health", 1, { amplifier: 2 }); p.addEffect("regeneration", 300, { amplifier: 1 }); particles(dim, loc, "minecraft:heart_particle", 10); }
    else if (key === "explorer_swift") { p.addEffect("speed", 600, { amplifier: 1 }); p.addEffect("jump_boost", 600, { amplifier: 0 }); }
    else if (key === "explorer_treasure") giveTreasure(p);
    else if (key === "fighter_fist") { damageArea(p, loc, 3.5, 13, "minecraft:basic_crit_particle"); p.addEffect("strength", 200, { amplifier: 0 }); }
    else if (key === "fighter_stance") p.addEffect("resistance", 400, { amplifier: 1 });
    else if (key === "merchant_luck") { const n = 1 + Math.floor(Math.random() * 3); addItem(p, "minecraft:emerald", n); awardXp(p, 10, "Sorte do Mercado"); msg(p, `§a🍀 O mercado sorriu: +${n} esmeralda(s)!`); }
  } catch (e) { bar(p, "§cA habilidade da profissão falhou aqui."); }
}
async function subAbilityForm(p) {
  const cur = p.getDynamicProperty("aetheria_subclass") || "";
  const s = SUBCLASSES.find(x => x.id === cur);
  if (!s) { msg(p, "§eEscolha uma subclasse/profissão com o Treinador Kael."); return; }
  const f = new ActionFormData().title(`🎓 ${s.id}`).body(s.desc + "\n\n" + summary(p));
  for (const a of s.abilities) f.button(`${a.n}\nMana ${a.cost}${a.cd ? ` · Recarga ${left(p, a.k)}s` : " · passiva"}`);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  subAbility(p, s.abilities[r.selection].k);
}

const EMOTES = [{ k: "dance", n: "💃 Dançar" }, { k: "wave", n: "👋 Acenar" }, { k: "bow", n: "🎩 Reverência" }, { k: "cheer", n: "🎉 Comemorar" }, { k: "spin", n: "🌀 Girar" }];
function emote(p, key) {
  try { p.playAnimation("animation.playeranim." + key, { blendOutTime: 0.2, stopExpression: "query.any_animation_finished || query.modified_move_speed > 0.1", controller: "aetheria_emote" }); } catch (e) {}
  if (key === "cheer") { particles(p.dimension, p.location, "minecraft:endrod", 6); sound(p.dimension, p.location, "random.levelup"); }
  bar(p, `§d🎬 ${EMOTES.find(e => e.k === key)?.n ?? key}`);
}
async function animatorForm(p) {
  const f = new ActionFormData().title("🎬 PlayerAnimator Mobile").body("Escolha um emote 3D (visível em 3ª pessoa e multiplayer, sem alterar sua skin!):");
  for (const e of EMOTES) f.button(e.n);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  emote(p, EMOTES[r.selection].k);
}

async function perfForm(p) {
  const preset = perfPresetOf(p), mode = hudModeOf(p);
  const modeLabel = mode === "card" ? "§aCard RPG Top-Left (3 linhas)" : mode === "compact" ? "§eBarra Compacta (1 linha)" : "§cOculto (apenas alertas)";
  const presetLabel = preset === "low" ? "§cBaixo (Android fraco)" : preset === "high" ? "§aAlto" : "§eMédio";
  const r = await openForm(p, () => new ActionFormData()
    .title("⚙ Layout HUD & Performance")
    .body(`• Layout do HUD: ${modeLabel}\n• Preset de performance: ${presetLabel}\n\nBaixo = sem partículas, HUD espaçado e scans fatiados (ideal p/ Android de entrada). Alto = tudo ligado. No Android, combine com Distância de Renderização 6–8 e Gráficos “Fancy” desligado nas configurações do jogo.`)
    .button("📱 HUD: Card RPG Top-Left (3 linhas)\n§8Barras de Vida/Mana + Reino + Dual Quick-Cast", UI_ICONS.hub_hud)
    .button("📱 HUD: Barra Compacta (1 linha)\n§8Econômica e discreta", UI_ICONS.hub_hud)
    .button("📱 HUD: Apenas Alertas de Combate\n§8Tela 100% limpa", UI_ICONS.hub_hud)
    .button(`🐢 Performance BAIXO${preset === "low" ? " ✓" : ""}\n§8Sem partículas · HUD 4s · scans leves`, "textures/items/performance_charm.png")
    .button(`⚡ Performance MÉDIO${preset === "med" ? " ✓" : ""}\n§8Partículas reduzidas · HUD 2s`, "textures/items/performance_charm.png")
    .button(`🚀 Performance ALTO${preset === "high" ? " ✓" : ""}\n§8Tudo ligado · HUD 1s`, "textures/items/performance_charm.png"));
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection <= 2) {
    const nextMode = ["card", "compact", "off"][r.selection];
    p.setDynamicProperty("aetheria_hud_mode", nextMode);
    p.setDynamicProperty("aetheria_hud_off", nextMode === "off");
    msg(p, `§aLayout do HUD alterado para: §b${nextMode.toUpperCase()}§a.`);
  } else {
    const next = ["low", "med", "high"][r.selection - 3];
    p.setDynamicProperty("aetheria_perf_preset", next);
    world.setDynamicProperty("aetheria_perf_preset", next);
    world.setDynamicProperty("aetheria_perf", next === "low");
    msg(p, `§aPreset de performance: §e${next.toUpperCase()}§a (vale para o mundo/host).`);
  }
}

// %%DIMENSIONS_JS%%

// %%BOSS_POWERS_JS%%

function spawnBoss(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (lvl < 3) { msg(p, "§cO Golem Ancestral desperta apenas para aventureiros de Nível 3+. Suba de nível caçando goblins ou na Fenda Arcana!"); return; }
  const v = p.getViewDirection(); const x = p.location.x + v.x * 10, z = p.location.z + v.z * 10;
  try {
    const b = p.dimension.spawnEntity("aetheria:ancient_golem", { x, y: surfaceY(p.dimension, x, z), z });
    b.nameTag = "§4Golem Ancestral"; bosses.add(b);
    title(p, "§c⚠ GOLEM ANCESTRAL", "§7O guardião de pedra despertou!");
    sound(p.dimension, p.location, "random.explode");
  } catch (e) { msg(p, "§cNão foi possível despertar o chefe aqui. Tente um local aberto."); }
}

function spawnShadowQueen(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (world.getDynamicProperty("aetheria_boss_down") !== true) { msg(p, "§cDerrote primeiro o Golem Ancestral."); return; }
  if (lvl < 8) { msg(p, "§cA Rainha Sombria só desperta para aventureiros de Nível 8+."); return; }
  const v = p.getViewDirection(); const x = p.location.x + v.x * 10, z = p.location.z + v.z * 10;
  try {
    const b = p.dimension.spawnEntity("aetheria:shadow_queen", { x, y: surfaceY(p.dimension, x, z), z });
    b.nameTag = "§5Rainha Sombria"; bosses.add(b);
    title(p, "§5🌑 RAINHA SOMBRIA", "§dAs sombras se curvam diante dela!");
    sound(p.dimension, p.location, "mob.evocation_illager.cast_spell");
  } catch (e) { msg(p, "§cNão foi possível despertar a Rainha aqui. Tente um local aberto."); }
}

function spawnEclipseArchon(p) {
  const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
  if (world.getDynamicProperty("aetheria_queen_down") !== true) { msg(p, "§cDerrote primeiro a Rainha Sombria para romper o selo astral."); return; }
  if (lvl < 12) { msg(p, "§cO Arconte do Eclipse exige Nível 12+."); return; }
  const v = p.getViewDirection(); const x = p.location.x + v.x * 11, z = p.location.z + v.z * 11;
  try {
    const b = p.dimension.spawnEntity("aetheria:eclipse_archon", { x, y: surfaceY(p.dimension, x, z), z });
    b.nameTag = "§b✦ Arconte do Eclipse ✦"; bosses.add(b);
    title(p, "§b✦ ARCONTE DO ECLIPSE ✦", "§eO céu escurece... o julgamento final começou!");
    sound(p.dimension, p.location, "mob.wither.spawn");
  } catch (e) { msg(p, "§cNão foi possível despertar o Arconte aqui. Tente um local aberto."); }
}

function giveTreasure(p) {
  let sp; try { sp = p.getSpawnPoint() ?? p.location; } catch (e) { sp = p.location; }
  const ang = Math.random() * Math.PI * 2, dist = 140 + Math.random() * 280;
  const x = Math.round(sp.x + Math.cos(ang) * dist), z = Math.round(sp.z + Math.sin(ang) * dist);
  p.setDynamicProperty("aetheria_treasure_x", x); p.setDynamicProperty("aetheria_treasure_z", z); p.setDynamicProperty("aetheria_treasure_state", 1);
  msg(p, `§e🗺 Mapa do tesouro marcado! Procure o brilho em §bX ${x}, Z ${z}§e (chegue perto para desenterrar).`);
}

function spawnNpcs(dim, origin) {
  const spots = [["aetheria:npc_elder", 3, 0, 0, "Ancião Rowan"], ["aetheria:npc_merchant", -3, 0, 2, "Mira — Mercador"], ["aetheria:npc_trainer", 0, 0, 4, "Treinador Kael"]];
  for (const [id, dx, , dz, name] of spots) {
    const x = origin.x + dx, z = origin.z + dz;
    try { const e = dim.spawnEntity(id, { x, y: surfaceY(dim, x, z), z }); e.nameTag = name; } catch (err) {}
  }
}

async function elderMenu(p) {
  const stage = p.getDynamicProperty("aetheria_quest") ?? 0, prog = p.getDynamicProperty("aetheria_quest_prog") ?? 0;
  if (stage === 2) { p.setDynamicProperty("aetheria_quest", 3); addItem(p, "aetheria:mithril_ingot", 3); addItem(p, "minecraft:diamond", 1); awardXp(p, 120, "Quest concluída"); msg(p, "§aAncião Rowan: 'Você derrotou os goblins! Tome esta recompensa.' §e+3 Mithril, +1 Diamante"); return; }
  const q2 = p.getDynamicProperty("aetheria_quest2") ?? 0, bossDown = world.getDynamicProperty("aetheria_boss_down") === true, queenDown = world.getDynamicProperty("aetheria_queen_down") === true, archonDown = world.getDynamicProperty("aetheria_archon_down") === true;
  const crystals = countItem(p, "minecraft:amethyst_shard");
  if (q2 === 1 && crystals >= 3) { takeItem(p, "minecraft:amethyst_shard", 3); p.setDynamicProperty("aetheria_quest2", 3); addItem(p, "aetheria:runestone_block", 2); addItem(p, "minecraft:diamond", 1); awardXp(p, 150, "Ritual concluído"); msg(p, "§aRowan: 'Os cristais brilham! O ritual está completo.' §e+2 Blocos de Runestone, +1 Diamante"); return; }
  let body = stage === 0 ? "Rowan: 'Os goblins do norte roubam nossas caravanas. Derrote 5 Batedores Goblins e volte. Recompensa: 3 barras de Mithril e 1 diamante.'" : stage === 1 ? `Rowan: 'Goblins derrotados: ${prog}/5. Eles surgem à noite ou na Fenda Arcana!'` : "Rowan: 'A terra treme a leste. Se estiver pronto (Nível 3+), desperte o Golem Ancestral.'";
  if (bossDown && q2 === 0) body += "\n\nRowan: 'O Golem caiu! Traga-me 3 Fragmentos de Amatista para o ritual.'";
  else if (q2 === 1) body += `\n\nRowan: 'Cristais com você: ${crystals}/3.'`;
  if (queenDown && !archonDown) body += "\n\n§bRowan: 'Além das sombras, o Arconte do Eclipse aguarda heróis de Nível 12+...'§r";
  if (archonDown) body += "\n\n§6Rowan: 'Você venceu o Arconte do Eclipse! Lenda eterna de Aetheria!'§r";
  const f = new ActionFormData()
    .title("🧙 Ancião Rowan")
    .body(body)
    .button(stage === 0 ? "Aceitar quest: Caça aos Goblins" : q2 === 0 && bossDown ? "Aceitar quest: Cristais do Ritual" : "Status das quests")
    .button("🏔 Despertar Golem Ancestral (Nv 3+)")
    .button("🌑 Despertar Rainha Sombria (Nv 8+)")
    .button("✦ Despertar Arconte do Eclipse (Nv 12+)")
    .button("🗺 Abrir Mapa de Aetheria");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection === 0 && stage === 0) { p.setDynamicProperty("aetheria_quest", 1); p.setDynamicProperty("aetheria_quest_prog", 0); msg(p, "§aQuest aceita: derrote 5 Batedores Goblins."); }
  else if (r.selection === 0 && q2 === 0 && bossDown) { p.setDynamicProperty("aetheria_quest2", 1); msg(p, "§aQuest aceita: colete 3 Fragmentos de Amatista e volte."); }
  else if (r.selection === 1) spawnBoss(p);
  else if (r.selection === 2) spawnShadowQueen(p);
  else if (r.selection === 3) spawnEclipseArchon(p);
  else if (r.selection === 4) mapForm(p);
}

async function merchantMenu(p) {
  const f = new ActionFormData()
    .title("🛒 Mira — Mercador")
    .body(`Esmeraldas: §a${countItem(p, "minecraft:emerald")}§r · Mithril: §b${countItem(p, "aetheria:mithril_ingot")}§r\n\nCompre runas, cristais de fenda, portais e relíquias:`)
    .button("🌀 Núcleo de Portal Dimensional\n§85 esmeraldas · Coloque no chão da base", UI_ICONS.hub_portal)
    .button("🌀 Cristal da Fenda Arcana\n§84 esmeraldas", "textures/items/rift_crystal.png")
    .button("⚒ Martelo da Forja Rúnica\n§82 esmeraldas", "textures/items/runic_hammer.png")
    .button("🔵 Runa de Velocidade\n§83 esmeraldas", "textures/items/rune_speed.png")
    .button("🔴 Runa de Poder\n§83 esmeraldas", "textures/items/rune_power.png")
    .button("🟢 Runa de Vitalidade\n§83 esmeraldas", "textures/items/rune_vitality.png")
    .button("🟠 Runa de Chama\n§83 esmeraldas", "textures/items/rune_flame.png")
    .button("🏹 Arco do Crepúsculo\n§85 mithril", "textures/items/twilight_bow.png")
    .button("🐺 Amuleto do Companheiro\n§84 esmeraldas", "textures/items/companion_charm.png")
    .button("🌑 Totem Umbral\n§81 bloco de mithril", "textures/items/umbral_totem.png")
    .button("✦ Selo do Eclipse\n§82 blocos de mithril", "textures/items/eclipse_sigil.png")
    .button("🗺 Mapa do Tesouro\n§82 esmeraldas", "textures/items/aetheria_map.png")
    .button("🔩 Barra de Aço Rochoso\n§83 pepitas de mithril", "textures/items/aco_ingot.png")
    .button("🔮 Barra de Adamantita\n§81 bloco de mithril", "textures/items/adamantita_ingot.png");
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  const shop = [
    ["aetheria:portal_core_block", "minecraft:emerald", 5],
    ["aetheria:rift_crystal", "minecraft:emerald", 4],
    ["aetheria:runic_hammer", "minecraft:emerald", 2],
    ["aetheria:rune_speed", "minecraft:emerald", 3],
    ["aetheria:rune_power", "minecraft:emerald", 3],
    ["aetheria:rune_vitality", "minecraft:emerald", 3],
    ["aetheria:rune_flame", "minecraft:emerald", 3],
    ["aetheria:twilight_bow", "aetheria:mithril_ingot", 5],
    ["aetheria:companion_charm", "minecraft:emerald", 4],
    ["aetheria:umbral_totem", "aetheria:mithril_block", 1],
    ["aetheria:eclipse_sigil", "aetheria:mithril_block", 2],
    ["treasure", "minecraft:emerald", 2],
    ["aetheria:aco_ingot", "aetheria:mithril_nugget", 3],
    ["aetheria:adamantita_ingot", "aetheria:mithril_block", 1]
  ];
  const [item, pay, cost0] = shop[r.selection];
  const cost = p.getDynamicProperty("aetheria_subclass") === "Comerciante" ? Math.max(1, cost0 - 1) : cost0;
  if (item === "treasure") {
    if (takeItem(p, pay, cost)) giveTreasure(p);
    else msg(p, `§cVocê precisa de ${cost}x ${prettyId(pay)}.`);
    return;
  }
  if (takeItem(p, pay, cost)) { addItem(p, item, 1); msg(p, "§aCompra concluída!"); sound(p.dimension, p.location, "random.orb"); }
  else msg(p, `§cVocê precisa de ${cost}x ${prettyId(pay)}.`);
}

async function statsForm(p) {
  const combo = combos.get(p.id)?.n ?? 0;
  const elem = ELEMENTS[p.getDynamicProperty("aetheria_weapon_elem") || ""]?.label ?? "nenhum";
  const body = `${summary(p)}\n• Subclasse: ${p.getDynamicProperty("aetheria_subclass") || "nenhuma"} · Pontos: §d${p.getDynamicProperty("aetheria_points") ?? 0}§r\n• Magia Rápida (Agachar+Botão): §b${getQuickAbility(p)?.n ?? "nenhuma"}§r\n• Elemento da Forja: ${elem}\n• Árvore (4 Ramos) — Fúria Bélica ${skillTierSafe(p, "power")}/3 · Bastião Imortal ${skillTierSafe(p, "vital")}/3 · Fluxo Astral ${skillTierSafe(p, "arcane")}/3 · Senda do Caçador ${skillTierSafe(p, "wise")}/3\n\n• Fendas Arcanas vencidas: §d${p.getDynamicProperty("aetheria_rift_clears") ?? 0}§r\n• Combo atual: x${combo}\n• Quest Goblins: ${p.getDynamicProperty("aetheria_quest") ?? 0} (${p.getDynamicProperty("aetheria_quest_prog") ?? 0}/5)\n• Tesouro: ${p.getDynamicProperty("aetheria_treasure_state") === 1 ? `X ${p.getDynamicProperty("aetheria_treasure_x")}, Z ${p.getDynamicProperty("aetheria_treasure_z")}` : "nenhum ativo"}\n• Chefes: Golem [${world.getDynamicProperty("aetheria_boss_down") ? "§a✔§r" : "§7✖§r"}] · Rainha [${world.getDynamicProperty("aetheria_queen_down") ? "§a✔§r" : "§7✖§r"}] · Arconte [${world.getDynamicProperty("aetheria_archon_down") ? "§a✔§r" : "§7✖§r"}]\n• Lua Sangrenta: ${world.getDynamicProperty("aetheria_bloodmoon") === true ? "§cATIVA (XP x2)" : "inativa"}`;
  const f = new ActionFormData().title("📊 Ficha do Herói").body(body).button("Fechar");
  await openForm(p, () => f);
}

async function trainerMenu(p) {
  const f = new ActionFormData()
    .title("⚔ Treinador Kael")
    .body(summary(p) + `\nSubclasse: §e${p.getDynamicProperty("aetheria_subclass") || "nenhuma"}§r\n\nKael treina classes, profissões, conjuntos 3D e Forja Rúnica.`)
    .button("⚔ Escolher / trocar de classe", UI_ICONS.cls_guerreiro)
    .button("✨ Central RPG & Dual Quick-Cast", UI_ICONS.hub_skills)
    .button("⚒ Forja Rúnica (Raridade & Elementos)", UI_ICONS.hub_forge)
    .button("🛡 Conjunto 3D exclusivo da classe", UI_ICONS.hub_gear)
    .button("🎓 Escolher subclasse (profissão)", UI_ICONS.hub_tree)
    .button("🎓 Usar habilidade da subclasse", UI_ICONS.branch_arcane)
    .button("📊 Ficha completa do herói", UI_ICONS.hub_stats);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection === 0) classForm(p);
  else if (r.selection === 1) abilityForm(p);
  else if (r.selection === 2) forgeForm(p);
  else if (r.selection === 3) gearForm(p);
  else if (r.selection === 4) subclassForm(p);
  else if (r.selection === 5) subAbilityForm(p);
  else statsForm(p);
}

async function mapForm(p) {
  const sp = (() => { try { return p.getSpawnPoint() ?? p.location; } catch (e) { return p.location; } })();
  const f = new ActionFormData()
    .title("🗺 Mapa de Aetheria")
    .body("Viagem rápida instantânea:\n\n" + summary(p))
    .button("🏠 Vila Inicial (NPCs no spawn)", UI_ICONS.dim_overworld)
    .button("⛏ Montanhas de Mithril (+250, -180)", "textures/items/mithril_ingot.png")
    .button("🏔 Arena dos Chefões (+500, +320)", "textures/items/ancestral_totem.png")
    .button("🌀 Portal dos 4 Reinos (Nether / Éter / Abismo)", UI_ICONS.hub_portal)
    .button("🌀 Iniciar Fenda Arcana Aqui", UI_ICONS.hub_rift);
  const r = await openForm(p, () => f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection === 3) { dimensionForm(p); return; }
  if (r.selection === 4) { riftForm(p); return; }
  const dest = r.selection === 0 ? sp : r.selection === 1 ? { x: sp.x + 250, z: sp.z - 180 } : { x: sp.x + 500, z: sp.z + 320 };
  const y = surfaceY(p.dimension, dest.x, dest.z);
  particles(p.dimension, p.location, "minecraft:endrod", 8);
  p.teleport({ x: dest.x, y, z: dest.z });
  msg(p, "§aViagem concluída!");
}

async function helpForm(p) {
  const f = new ActionFormData()
    .title("📖 Guia Aetheria RPG v4.0")
    .body(`§lAETHERIA RPG v4.0 — EDIÇÃO MOBILE§r\n\n• §bBotões Touch Nativos (sem Cheats!)§r — botões §6⚡1/⚡2 abaixo do botão de pular§r disparam suas Magias Rápidas instantaneamente sem tirar sua arma da mão (via slots 8/9 da hotbar; use §e!aetheria qtokens§r se precisar restaurar os emblemas).\n• §d8 Classes + Armas 3D 32x32 + Armadura Virtual§r — ao escolher sua classe você recebe sua arma 3D exclusiva e armadura virtual evolutiva (Nv 10/20).\n• §c🔥 Umbra Pyra (Nether Remake)§r — 8 novos blocos, 4 minérios/estruturas naturais, 3 monstros nativos (Demônio das Brasas, Rastejador de Magma, Ceifador de Almas) e catedral abobadada!\n• §b4 Chefões 3D Não-Humanoides§r — Golem Ancestral, Ignaroth, Rainha Sombria e Arconte do Eclipse com poderes especiais telegrafados!\n• §6⚒ Forja Rúnica & 🌀 Fenda Arcana§r — suba armas até §dMÍTICO +5§r e encare 5 ondas épicas!\n\n${summary(p)}`)
    .button("Entendi!");
  await openForm(p, () => f);
}

// ------------------------------------------------------------- eventos
world.afterEvents.playerSpawn.subscribe((ev) => {
  const p = ev.player;
  if (p.getDynamicProperty("aetheria_first") !== true) {
    p.setDynamicProperty("aetheria_first", true);
    p.setDynamicProperty("aetheria_level", 1);
    p.setDynamicProperty("aetheria_xp", 0);
    p.setDynamicProperty("aetheria_mana", 100);
    addItem(p, "aetheria:class_scroll", 1);
    addItem(p, "aetheria:ability_amulet", 1);
    addItem(p, "aetheria:dimensional_compass", 1);
    addItem(p, "aetheria:runic_hammer", 1);
    addItem(p, "aetheria:rift_crystal", 1);
    addItem(p, "aetheria:aetheria_map", 1);
    addItem(p, "aetheria:aetheria_guide", 1);
    addItem(p, "aetheria:animator_orb", 1);
    addItem(p, "minecraft:bread", 5);
    giveQuickCastTokens(p);
    system.runTimeout(() => {
      title(p, "§b⚔ AETHERIA RPG v4.0", "§eUmbra Pyra · 4 Bosses 3D · Quick-Cast Nativo!");
      msg(p, "§aBem-vindo a §bAetheria RPG v4.0§a! Use o §bPergaminho de Classe§a, o §dOrbe dos Reinos§a e os botões §e⚡1/⚡2§a abaixo do Pulo.");
    }, 30);
  }
  giveQuickCastTokens(p);
  const today = new Date().toDateString();
  if (ev.initialSpawn && p.getDynamicProperty("aetheria_daily") !== today) {
    if (p.getDynamicProperty("aetheria_daily") !== undefined) {
      addItem(p, "minecraft:bread", 2);
      addItem(p, "minecraft:emerald", 2);
      msg(p, "§e☀ Bônus diário: +2 pães, +2 esmeraldas!");
    }
    p.setDynamicProperty("aetheria_daily", today);
  }
  system.runTimeout(() => applyMaxHealth(p), 20);
  if (world.getDynamicProperty("aetheria_npcs") !== true) {
    system.runTimeout(() => {
      if (world.getDynamicProperty("aetheria_npcs") === true) return;
      try { world.setDynamicProperty("aetheria_npcs", true); spawnNpcs(p.dimension, p.location); } catch (e) {}
    }, 100);
  }
});

// --- Mochilas Portáteis v4.4 (5 tiers · armazenamento rápido via ActionFormData) ---
const BACKPACK_TIERS = {
  "aetheria:backpack_leather":   { key: "leather",   name: "Mochila de Couro",     slots: 27, icon: "textures/items/backpack_leather.png" },
  "aetheria:backpack_iron":      { key: "iron",      name: "Mochila de Ferro",     slots: 36, icon: "textures/items/backpack_iron.png" },
  "aetheria:backpack_gold":      { key: "gold",      name: "Mochila de Ouro",      slots: 45, icon: "textures/items/backpack_gold.png" },
  "aetheria:backpack_diamond":   { key: "diamond",   name: "Mochila de Diamante",  slots: 54, icon: "textures/items/backpack_diamond.png" },
  "aetheria:backpack_netherite": { key: "netherite", name: "Mochila de Netherita", slots: 54, icon: "textures/items/backpack_netherite.png", magnet: true }
};
const QUICK_STORE_IDS = new Set([
  "minecraft:raw_iron", "minecraft:iron_ingot", "minecraft:raw_gold", "minecraft:gold_ingot",
  "minecraft:raw_copper", "minecraft:copper_ingot", "minecraft:coal", "minecraft:diamond",
  "minecraft:emerald", "minecraft:lapis_lazuli", "minecraft:redstone", "minecraft:amethyst_shard",
  "minecraft:quartz", "minecraft:netherite_scrap", "minecraft:netherite_ingot",
  "minecraft:bone", "minecraft:rotten_flesh", "minecraft:string", "minecraft:gunpowder",
  "minecraft:ender_pearl", "minecraft:blaze_rod", "minecraft:blaze_powder", "minecraft:leather",
  "aetheria:raw_aco", "aetheria:aco_ingot", "aetheria:raw_mithril", "aetheria:mithril_ingot",
  "aetheria:mithril_nugget", "aetheria:raw_adamantita", "aetheria:adamantita_ingot", "aetheria:ambar",
  "aetheria:ignis_shard", "aetheria:ignis_ingot", "aetheria:aether_essence"
]);
function readBpStash(p, bpKey) {
  try {
    const raw = p.getDynamicProperty("aetheria_bp_" + bpKey);
    if (typeof raw !== "string" || !raw) return [];
    const arr = JSON.parse(raw);
    return Array.isArray(arr) ? arr.filter((e) => e && typeof e.id === "string" && e.amt > 0) : [];
  } catch (e) { return []; }
}
function writeBpStash(p, bpKey, list) {
  try { p.setDynamicProperty("aetheria_bp_" + bpKey, JSON.stringify(list)); return true; } catch (e) { return false; }
}
function bpNiceName(id) {
  return (id.split(":")[1] ?? id).replace(/_/g, " ");
}
function bpMaxStack(id) {
  try { return Math.max(1, new ItemStack(id, 1).maxAmount ?? 64); } catch (e) { return 1; }
}
async function backpackForm(p, bpId) {
  const meta = BACKPACK_TIERS[bpId];
  if (!meta) return;
  const stash = readBpStash(p, meta.key);
  const used = stash.length;
  const perk = meta.magnet ? "\n§6✦ Edição Netherita: §7resistente ao fogo · (Ímã nativo no Java Fabric v4.4)" : "";
  const f = new ActionFormData()
    .title(`🎒 ${meta.name}`)
    .body(`Espaço usado: §b${used}/${meta.slots}§r lotes empilháveis.${perk}\n\nGuarde minérios, drops e recursos sem lotar seu inventário!`)
    .button("⚡ Guardar Tudo (Minérios/Drops)", meta.icon)
    .button("📥 Guardar Item do Inventário", meta.icon)
    .button(`📤 Retirar Item (${used})`, meta.icon)
    .button("📦 Retirar Tudo", meta.icon);
  const r = await openForm(p, () => f);
  if (!r || r.canceled) return;
  if (r.selection === 0) {
    const c = inv(p); if (!c) return;
    let moved = 0;
    for (let i = 0; i < c.size; i++) {
      const st = c.getItem(i);
      if (!st || !QUICK_STORE_IDS.has(st.typeId)) continue;
      if (stash.length >= meta.slots && !stash.find((e) => e.id === st.typeId)) continue;
      const ex = stash.find((e) => e.id === st.typeId);
      if (ex) ex.amt += st.amount;
      else stash.push({ id: st.typeId, amt: st.amount });
      moved += st.amount;
      c.setItem(i, undefined);
    }
    if (moved > 0 && writeBpStash(p, meta.key, stash)) {
      sound(p.dimension, p.location, "random.pop");
      bar(p, `§a🎒 ${moved} item(ns) guardados na ${meta.name}!`);
    } else bar(p, "§eNenhum minério/drop elegível encontrado ou mochila cheia.");
  } else if (r.selection === 1) {
    const c = inv(p); if (!c) return;
    const picks = [];
    for (let i = 0; i < c.size; i++) {
      const st = c.getItem(i);
      if (!st || BACKPACK_TIERS[st.typeId] || st.typeId === "aetheria:quick_cast_1" || st.typeId === "aetheria:quick_cast_2") continue;
      picks.push({ slot: i, id: st.typeId, amt: st.amount });
    }
    if (!picks.length) { bar(p, "§eInventário sem itens elegíveis para guardar."); return; }
    const pf = new ActionFormData().title(`📥 Guardar em ${meta.name}`).body("Escolha uma pilha para mover para a mochila:");
    for (const pk of picks) pf.button(`${pk.amt}× ${bpNiceName(pk.id)}`, meta.icon);
    const pr = await openForm(p, () => pf);
    if (!pr || pr.canceled) return;
    const pk = picks[pr.selection];
    const st = c.getItem(pk.slot);
    if (!st || st.typeId !== pk.id) return;
    const ex = stash.find((e) => e.id === pk.id);
    if (!ex && stash.length >= meta.slots) { bar(p, "§cMochila cheia!"); return; }
    if (ex) ex.amt += st.amount;
    else stash.push({ id: pk.id, amt: st.amount });
    if (writeBpStash(p, meta.key, stash)) {
      c.setItem(pk.slot, undefined);
      sound(p.dimension, p.location, "random.pop");
      bar(p, `§aGuardou ${pk.amt}× ${bpNiceName(pk.id)}.`);
    } else bar(p, "§cLimite de armazenamento atingido.");
  } else if (r.selection === 2) {
    if (!stash.length) { bar(p, "§eSua mochila está vazia."); return; }
    const wf = new ActionFormData().title(`📤 Retirar de ${meta.name}`).body("Toque para retirar até 1 pilha de volta ao inventário:");
    for (const e of stash) wf.button(`${e.amt}× ${bpNiceName(e.id)}`, meta.icon);
    const wr = await openForm(p, () => wf);
    if (!wr || wr.canceled) return;
    const e = stash[wr.selection];
    if (!e) return;
    const take = Math.min(bpMaxStack(e.id), e.amt);
    addItem(p, e.id, take);
    e.amt -= take;
    const next = stash.filter((x) => x.amt > 0);
    writeBpStash(p, meta.key, next);
    sound(p.dimension, p.location, "random.pop");
    bar(p, `§aRetirou ${take}× ${bpNiceName(e.id)}.`);
  } else if (r.selection === 3) {
    if (!stash.length) { bar(p, "§eSua mochila está vazia."); return; }
    let moved = 0;
    for (const e of stash) {
      const cap = bpMaxStack(e.id);
      let rem = e.amt;
      while (rem > 0) { const n = Math.min(cap, rem); addItem(p, e.id, n); rem -= n; moved += n; }
    }
    writeBpStash(p, meta.key, []);
    sound(p.dimension, p.location, "random.pop");
    bar(p, `§aRetirou ${moved} item(ns) da ${meta.name}!`);
  }
}

world.afterEvents.itemUse.subscribe((ev) => {
  const p = ev.source, id = ev.itemStack?.typeId;
  if (!p || !id) return;
  if (BACKPACK_TIERS[id]) { backpackForm(p, id); return; }
  const w = weaponInfo(id);
  const myKey = CLASS_KEY[p.getDynamicProperty("aetheria_class")];
  if (w && w[0] !== "*" && w[0] !== myKey) {
    bar(p, "§cEsta arma pertence a outra classe.");
    return;
  }
  // Dual Quick-Cast Mobile: Agachar + Arma = ⚡1 · Agachar + Amuleto = ⚡2!
  if (w || id === "aetheria:ability_amulet") {
    if (p.isSneaking) {
      const qa = id === "aetheria:ability_amulet" ? getQuickAbility2(p) : getQuickAbility(p);
      if (qa) { useAbility(p, qa.k); return; }
    }
    abilityForm(p);
    return;
  }
  if (id === "aetheria:quick_cast_1") { castQuick(p, 1); return; }
  if (id === "aetheria:quick_cast_2") { castQuick(p, 2); return; }
  if (id === "aetheria:class_scroll") classForm(p);
  else if (id === "aetheria:dimensional_compass") dimensionForm(p);
  else if (id === "aetheria:aetheria_map") mapForm(p);
  else if (id === "aetheria:aetheria_guide") helpForm(p);
  else if (id === "aetheria:performance_charm") perfForm(p);
  else if (id === "aetheria:animator_orb") animatorForm(p);
  else if (id === "aetheria:runic_hammer") forgeForm(p);
  else if (id === "aetheria:rift_crystal") riftForm(p);
  else if (id === "aetheria:ancestral_totem") spawnBoss(p);
  else if (id === "aetheria:umbral_totem") spawnShadowQueen(p);
  else if (id === "aetheria:eclipse_sigil") spawnEclipseArchon(p);
  else if (id === "aetheria:companion_charm") {
    const wait = ready(p, "companion", 1200);
    if (wait > 0) bar(p, `§cCompanheiro em recarga: ${wait}s`);
    else {
      try {
        const wolf = p.dimension.spawnEntity("minecraft:wolf", { x: p.location.x + 1.5, y: p.location.y + 1, z: p.location.z });
        wolf.nameTag = "§e🐺 Guardião de Aetheria";
        try { wolf.addTag("aetheria_companion"); } catch (e) {}
        try { const t = wolf.getComponent(EntityComponentTypes.Tameable) ?? wolf.getComponent("minecraft:tameable"); if (t && typeof t.tame === "function") t.tame(p); } catch (e) {}
        msg(p, "§a🐺 Seu Guardião Lobo chegou!");
        sound(p.dimension, p.location, "mob.wolf.bark");
      } catch (e) { cooldowns.delete(p.id + ":companion"); msg(p, "§cNão foi possível invocar o companheiro aqui."); }
    }
  }
  else if (id.startsWith("aetheria:rune_")) {
    const eff = {
      "aetheria:rune_speed": ["speed", 600, 1],
      "aetheria:rune_power": ["strength", 600, 1],
      "aetheria:rune_vitality": ["regeneration", 600, 1],
      "aetheria:rune_flame": ["fire_resistance", 1200, 0]
    }[id];
    if (eff) {
      try { p.addEffect(eff[0], eff[1], { amplifier: eff[2] }); } catch (e) {}
      if (p.getGameMode?.() !== "creative") takeItem(p, id, 1);
      particles(p.dimension, p.location, "minecraft:endrod", 8);
      bar(p, "§b🔮 Runa consumida! (Dica: use a Forja Rúnica para gravar elementos permanentes na arma)");
    }
  }
});

world.beforeEvents.playerInteractWithEntity.subscribe((ev) => {
  const id = ev.target?.typeId;
  if (!id || !id.startsWith("aetheria:npc_")) return;
  ev.cancel = true;
  const p = ev.player;
  system.run(() => {
    if (id === "aetheria:npc_elder") elderMenu(p);
    else if (id === "aetheria:npc_merchant") merchantMenu(p);
    else if (id === "aetheria:npc_trainer") trainerMenu(p);
  });
});

world.afterEvents.entityDie.subscribe((ev) => {
  const dead = ev.deadEntity, src = ev.damageSource?.damagingEntity;
  if (!dead || !src || src.typeId !== "minecraft:player") return;
  const blood = world.getDynamicProperty("aetheria_bloodmoon") === true;
  const combo = combos.get(src.id)?.n ?? 0;
  if (combo >= 5) { awardXp(src, 20, `Combo x${combo}`); bar(src, `§6🔥 Bônus Combo x${combo}!`); }
  combos.delete(src.id);
  let xp = XP_TABLE[dead.typeId];
  if (xp) {
    if (blood) xp *= 2;
    awardXp(src, xp, (MOB_NAMES[dead.typeId] ?? "Monstro") + (blood ? " ☠ Lua Sangrenta x2" : ""));
    try { for (const q of world.getPlayers({ location: src.location, maxDistance: 16 })) if (q.id !== src.id) awardXp(q, Math.floor(xp / 2), "XP de grupo"); } catch (e) {}
  }
  if (dead.typeId === "aetheria:goblin_scout" && (src.getDynamicProperty("aetheria_quest") ?? 0) === 1) {
    const n = (src.getDynamicProperty("aetheria_quest_prog") ?? 0) + 1;
    src.setDynamicProperty("aetheria_quest_prog", n);
    if (n >= 5) { src.setDynamicProperty("aetheria_quest", 2); msg(src, "§aQuest pronta! Volte ao Ancião Rowan no spawn."); }
    else bar(src, `§eGoblins: ${n}/5`);
  }
  if (dead.typeId === "aetheria:ancient_golem" && !dead.hasTag?.("aetheria_rift_mob")) {
    world.setDynamicProperty("aetheria_boss_down", true);
    addItem(src, "aetheria:runeblade", 1);
    addItem(src, "aetheria:runestone_block", 4);
    title(src, "§6🏆 GOLEM DERROTADO!", "§e+Lâmina Rúnica & 4 Runestones");
  }
  if (dead.typeId === "aetheria:shadow_queen") {
    world.setDynamicProperty("aetheria_queen_down", true);
    addItem(src, "aetheria:mithril_block", 1);
    addItem(src, "aetheria:runestone_block", 8);
    addItem(src, "aetheria:eclipse_sigil", 1);
    title(src, "§d🏆 RAINHA DERROTADA!", "§bVocê obteve o Selo do Eclipse!");
  }
  if (dead.typeId === "aetheria:ignis_overlord") {
    world.setDynamicProperty("aetheria_ignis_down", true);
    addItem(src, "aetheria:ignis_greatsword", 1, (st) => {
      st.nameTag = "§c🔥 Espada Infernal de Ignis [LENDÁRIO]";
      st.setLore(["§7Relíquia do Submundo — Todas as Classes", "§7Dano Base: §c19 §7· Incendeia inimigos em área"]);
    });
    addItem(src, "aetheria:ignis_ingot", 3);
    title(src, "§c🔥 IGNAROTH DERROTADO!", "§6Espada Infernal de Ignis conquistada!");
  }
  if (dead.typeId === "aetheria:eclipse_archon") {
    world.setDynamicProperty("aetheria_archon_down", true);
    addItem(src, "aetheria:celestial_blade", 1, (st) => {
      st.nameTag = "§d✦ Lâmina Celestial de Aetheria [MÍTICO]";
      st.setLore([
        "§7Relíquia Suprema — Compatível com Todas as Classes",
        "§7Dano Base: §b22 §7· Poder Cósmico: §a+20%",
        "§b» Golpes invocam luz estelar nos inimigos",
        "§e» Agache + Botão: Dispara sua Magia Rápida"
      ]);
    });
    addItem(src, "aetheria:adamantita_ingot", 3);
    addItem(src, "aetheria:runestone_block", 12);
    title(src, "§b✦ ECLIPSE VENCIDO! ✦", "§dRelíquia Mítica: Lâmina Celestial obtida!");
    msg(src, "§b✦ O ARCONTE DO ECLIPSE CAIU! Você conquistou a §dLâmina Celestial de Aetheria§b!");
  }
});

// Combos + Efeitos Elementais da Forja Rúnica + Lâmina Celestial + Roubo de Vida Vampiro
world.afterEvents.entityHitEntity?.subscribe((ev) => {
  const p = ev.damagingEntity, t = ev.hitEntity;
  if (!p || p.typeId !== "minecraft:player" || !t || t.typeId.startsWith("aetheria:npc_")) return;

  // Combo
  if (t.typeId.startsWith("aetheria:") || t.hasTag?.("aetheria_rift_mob")) {
    const now = system.currentTick, cur = combos.get(p.id);
    const n = cur && now - cur.last < 70 ? Math.min(99, cur.n + 1) : 1;
    combos.set(p.id, { n, last: now });
    if (n >= 3) bar(p, `§6🔥 Combo x${n}`, 30);
  }

  // Vampiro Set Life Steal
  if (p.getDynamicProperty("aetheria_class") === "Vampiro") {
    const g = gearOf(p);
    if (g.pieces >= 2) {
      try { const h = p.getComponent(EntityComponentTypes.Health); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + (g.pieces >= 4 ? 1 : 0.5) * g.tier)); } catch (e) {}
    }
  }

  // Arma equipada: Lâmina Celestial e Elementos da Forja Rúnica
  try {
    const eq = p.getComponent(EntityComponentTypes.Equippable);
    const main = eq?.getEquipment(EquipmentSlot.Mainhand);
    if (!main || !isForgeableWeapon(main.typeId)) return;

    if (main.typeId === "aetheria:celestial_blade") {
      particles(t.dimension, t.location, "minecraft:endrod", 6);
      try { t.applyDamage(5, { cause: EntityDamageCause.magic, damagingEntity: p }); } catch (e) {}
    } else if (main.typeId === "aetheria:ignis_greatsword" || main.typeId === "aetheria:ignis_battleaxe") {
      try { t.setOnFire(5, true); } catch (e) {}
      particles(t.dimension, t.location, "minecraft:basic_flame_particle", 6);
    } else if (main.typeId === "aetheria:aether_lance") {
      particles(t.dimension, t.location, "minecraft:endrod", 5);
      try { t.applyImpulse({ x: 0, y: 0.45, z: 0 }); } catch (e) {}
    }

    const elem = p.getDynamicProperty("aetheria_weapon_elem");
    if (elem === "flame") {
      try { t.setOnFire(4, true); } catch (e) {}
      particles(t.dimension, t.location, "minecraft:basic_flame_particle", 4);
    } else if (elem === "bolt") {
      particles(t.dimension, t.location, "minecraft:basic_crit_particle", 5);
      buff(p, "speed", 1);
    } else if (elem === "blood") {
      try { const h = p.getComponent(EntityComponentTypes.Health); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 1.5)); } catch (e) {}
      particles(t.dimension, t.location, "minecraft:heart_particle", 2);
    } else if (elem === "force") {
      try { t.applyDamage(3, { cause: EntityDamageCause.entityAttack, damagingEntity: p }); } catch (e) {}
    }
  } catch (e) {}
});

// Diagnóstico de compatibilidade (útil no Android, onde não há console visível)
async function diagForm(p) {
  const has = (label, ok) => `${ok ? "§a✔" : "§c✖"} ${label}`;
  let top = false, eqOk = false, near = "?";
  try { top = typeof p.dimension.getTopmostBlock === "function"; } catch (e) {}
  try { eqOk = !!p.getComponent(EntityComponentTypes.Equippable); } catch (e) {}
  try { near = p.dimension.getEntities({ location: p.location, maxDistance: 32 }).length; } catch (e) {}
  let dynBytes = "?"; try { dynBytes = world.getDynamicPropertyTotalByteCount?.() ?? "?"; } catch (e) {}
  const body = [
    has("Combos/Forja (entityHitEntity)", !!world.afterEvents.entityHitEntity),
    has("Comandos /scriptevent", !!system.afterEvents.scriptEventReceive),
    has("Comandos por chat !aetheria", !!world.beforeEvents.chatSend),
    has("getTopmostBlock (teleportes)", top),
    has("getDay (Lua Sangrenta)", typeof world.getDay === "function"),
    has("playAnimation (PlayerAnimator)", typeof p.playAnimation === "function"),
    has("Atalhos por gesto (playerButtonInput)", !!world.afterEvents.playerButtonInput),
    has("Equippable (trava de nível)", eqOk),
    "",
    `Preset: §e${perfPresetOf(p)}§r · HUD: §e${hudModeOf(p)}§r · Jogadores: §e${world.getPlayers().length}§r`,
    `Chefes rastreados: §e${bosses.size}§r · Entidades a ≤32 blocos: §e${near}§r`,
    `Bytes em dynamic properties (mundo): §e${dynBytes}§r`,
    "",
    "Se algo estiver ✖, o recurso ligado a ele fica desativado sem travar o addon. Tire um print desta tela ao reportar problemas no Android."
  ].join("\n");
  const f = new ActionFormData().title("🩺 Diagnóstico Android/Compatibilidade").body(body).button("Fechar");
  await openForm(p, () => f);
}
const BOSS_TYPES = new Set(["aetheria:ancient_golem", "aetheria:shadow_queen", "aetheria:eclipse_archon", "aetheria:ignis_overlord"]);
function addonCommand(p, cmd) {
  const cmds = {
    help: helpForm, classes: classForm, skills: abilityForm, perf: perfForm, diag: diagForm,
    boss: spawnBoss, queen: spawnShadowQueen, archon: spawnEclipseArchon, ignaroth: spawnIgnisOverlord,
    stats: statsForm, tree: skillForm, sub: subclassForm, emote: animatorForm,
    forge: forgeForm, rift: riftForm, reinos: dimensionForm, portal: dimensionForm,
    qcast1: (p) => castQuick(p, 1), qcast2: (p) => castQuick(p, 2),
    qtokens: (p) => { giveQuickCastTokens(p, true); bar(p, "§a⚡ Emblemas Quick-Cast restaurados nos slots 8 e 9!"); }
  };
  const fn = cmds[cmd]; if (!fn) return false; fn(p); return true;
}
try { world.afterEvents.entitySpawn?.subscribe((ev) => { const e = ev.entity; if (e && BOSS_TYPES.has(e.typeId)) bosses.add(e); }); } catch (e) {}
// Comandos via /scriptevent aetheria:help (exige cheats) — assinatura protegida
system.afterEvents.scriptEventReceive?.subscribe((ev) => {
  const p = ev.sourceEntity;
  if (!p || p.typeId !== "minecraft:player" || !ev.id.startsWith("aetheria:")) return;
  addonCommand(p, ev.id.slice(9));
});
// Comandos via chat !aetheria (sem cheats; fallback oficial)
try {
  world.beforeEvents.chatSend?.subscribe((ev) => {
    const m = ev.message.trim(); if (!m.startsWith("!aetheria")) return;
    const cmd = m.slice(9).trim().split(/\s+/)[0];
    if (addonCommand(ev.sender, cmd)) { try { ev.cancel = true; } catch (e) {} }
  });
} catch (e) {}

// Quick-Cast nativo mobile (sem Cheats): botões ⚡1/⚡2 selecionam slot 9/8 -> dispara skill e volta à arma!
try {
  world.afterEvents.playerHotbarSelectedSlotChange?.subscribe((ev) => {
    const p = ev.player;
    if (!p || p.typeId !== "minecraft:player") return;
    const item = ev.itemStack ?? inv(p)?.getItem(ev.newSlotSelected);
    const id = item?.typeId;
    if (id !== "aetheria:quick_cast_1" && id !== "aetheria:quick_cast_2") return;
    castQuick(p, id === "aetheria:quick_cast_1" ? 1 : 2);
    const prev = ev.previousSlotSelected;
    const prevId = typeof prev === "number" ? inv(p)?.getItem(prev)?.typeId : undefined;
    const back = (typeof prev === "number" && prev >= 0 && prev <= 8 && prev !== ev.newSlotSelected && prevId !== "aetheria:quick_cast_1" && prevId !== "aetheria:quick_cast_2") ? prev : 0;
    try { p.selectedSlotIndex = back; } catch (e) {}
  });
} catch (e) {}

// Atalhos por gesto (fallback dos botões ⚡1/⚡2 na tela): Pular agachado = ⚡1 · Agachar caindo = ⚡2
try {
  world.afterEvents.playerButtonInput?.subscribe((ev) => {
    if (ev.newButtonState !== "Pressed") return;
    const p = ev.player; if (!p || p.typeId !== "minecraft:player") return;
    if (ev.button === "Jump" && p.isSneaking) castQuick(p, 1);
    else if (ev.button === "Sneak") { let vy = 0; try { vy = p.getVelocity?.().y ?? 0; } catch (e) {} if (vy < -0.05) castQuick(p, 2); }
  });
} catch (e) {}

// ---------------------------------------------- loop escalonado (alta performance mobile)
let tick = 0;
system.runInterval(() => {
  tick += 10;
  const players = world.getPlayers();

  if (tick % 20 === 0) {
    // 1. Trava de nível + regeneração de mana + HUD Ao Vivo Mobile
    for (const p of players) {
      const lvl = p.getDynamicProperty("aetheria_level") ?? 1;
      try {
        const eq = p.getComponent(EntityComponentTypes.Equippable);
        if (eq) {
          for (const slot of [EquipmentSlot.Mainhand, EquipmentSlot.Offhand, EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet]) {
            const it = eq.getEquipment(slot);
            if (!it) continue;
            const req = LEVEL_REQ[it.typeId.split(":")[1]] ?? 0;
            if (req > lvl) {
              const copy = it.clone();
              const c = inv(p);
              const leftOver = c ? c.addItem(copy) : copy;
              if (leftOver) { try { p.dimension.spawnItem(leftOver, p.location); } catch (e) {} }
              eq.setEquipment(slot, undefined);
              const now = system.currentTick;
              if ((gearWarn.get(p.id) ?? -1) < now) {
                gearWarn.set(p.id, now + 400);
                msg(p, `§c🔒 ${prettyId(it.typeId)} requer Nível ${req} (você está no ${lvl}).`);
              }
            }
          }
        }
      } catch (e) {}

      // Regeneração de Mana (gearOf uma única vez por jogador/tick)
      const curMana = p.getDynamicProperty("aetheria_mana") ?? 100;
      const gNow = p.getDynamicProperty("aetheria_class") === "Mago" ? gearOf(p) : null;
      const newMana = Math.min(100, curMana + 2 + skillTierSafe(p, "arcane") + (gNow && gNow.pieces >= 2 ? gNow.tier : 0));
      if (newMana !== curMana) p.setDynamicProperty("aetheria_mana", newMana);

      // HUD RPG Ao Vivo Top-Left FIXO (JSON UI 9-slice): alertas de combate aparecem dentro do card, sem escondê-lo
      const hudInt = perfPresetOf(p) === "low" ? 80 : perfPresetOf(p) === "high" ? 20 : 40;
      const alertNow = hudAlerts.get(p.id);
      const alertTxt = alertNow && alertNow.until > system.currentTick ? alertNow.text : "";
      const alertFresh = !!alertTxt && hudAlertShown.get(p.id) !== alertNow.until;
      if (hudModeOf(p) !== "off" && ((hudNext.get(p.id) ?? 0) <= system.currentTick || alertFresh)) {
        hudNext.set(p.id, system.currentTick + hudInt);
        if (alertTxt) hudAlertShown.set(p.id, alertNow.until);
        const cls = p.getDynamicProperty("aetheria_class");
        if (cls) {
          let hpCur = 20, hpMax = 20;
          try { const h = p.getComponent(EntityComponentTypes.Health); if (h) { hpCur = h.currentValue; hpMax = h.effectiveMax; } } catch (e) {}
          const q1 = getQuickAbility(p), q2 = getQuickAbility2(p);
          const q1Short = q1 ? q1.n.split(" ").slice(1).join(" ") : "";
          const q2Short = q2 ? q2.n.split(" ").slice(1).join(" ") : "";
          const rift = activeRifts.get(p.id);
          const extra = rift ? ` §d🌀${rift.wave}/5 (${rift.entities.filter(valid).length})` : (world.getDynamicProperty("aetheria_bloodmoon") ? " §4🌑x2" : "");
          const txt = formatHudCard(p, cls, lvl, hpCur, hpMax, newMana, q1Short, q1 ? left(p, q1.k) : 0, q2Short, q2 ? left(p, q2.k) : 0, currentRealm(p), extra, classStageOf(p), alertTxt);
          if (txt && hudLast.get(p.id) !== txt) { hudLast.set(p.id, txt); try { p.onScreenDisplay.setActionBar(txt); } catch (e) {} }
        }
      }

      // Progresso da Fenda Arcana
      const rift = activeRifts.get(p.id);
      if (rift) {
        const dx = p.location.x - rift.center.x, dz = p.location.z - rift.center.z;
        if (dx * dx + dz * dz > 2200) {
          for (const e of rift.entities) if (valid(e)) { try { e.remove(); } catch (err) {} }
          activeRifts.delete(p.id);
          msg(p, "§c🌀 Você se afastou demais e a Fenda Arcana se fechou.");
        } else {
          rift.entities = rift.entities.filter(valid);
          if (rift.entities.length === 0) {
            if (rift.wave < 5) {
              rift.wave++;
              awardXp(p, 45 * rift.wave, `Onda ${rift.wave - 1} vencida`);
              addItem(p, "minecraft:emerald", 1);
              spawnRiftWave(p, rift);
            } else {
              activeRifts.delete(p.id);
              const clears = (p.getDynamicProperty("aetheria_rift_clears") ?? 0) + 1;
              p.setDynamicProperty("aetheria_rift_clears", clears);
              awardXp(p, 450, "Fenda Arcana Concluída!");
              addItem(p, "aetheria:mithril_ingot", 4);
              addItem(p, "minecraft:emerald", 6);
              addItem(p, clears % 2 === 0 ? "aetheria:adamantita_ingot" : "aetheria:rune_power", 1);
              title(p, "§6🏆 FENDA CONQUISTADA!", `§a+450 XP, +4 Mithril, +6 Esmeraldas (Total: ${clears})`);
              sound(p.dimension, p.location, "random.levelup");
            }
          }
        }
      }
    }
  }

  if (tick % 40 === 0) {
    for (const p of players) { try { applySet(p); } catch (e) {} }
  }

  if (tick % 200 === 0) {
    for (const p of players) {
      const cls = p.getDynamicProperty("aetheria_class"), lvl = p.getDynamicProperty("aetheria_level") ?? 1, amp = lvl >= 10 ? 1 : 0;
      try {
        if (cls === "Guerreiro" && lvl >= 5) p.addEffect("strength", 220, { amplifier: amp });
        else if (cls === "Mago" && lvl >= 5) p.addEffect("regeneration", 220, { amplifier: 0 });
        else if (cls === "Arqueiro" && lvl >= 5) p.addEffect("speed", 220, { amplifier: amp });
        else if (cls === "Paladino" && lvl >= 5) p.addEffect("resistance", 220, { amplifier: 0 });
        else if (cls === "Bruxo" && lvl >= 5) {
          for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 6 })) {
            if (e.id !== p.id && !e.typeId.startsWith("aetheria:npc_") && e.typeId !== "minecraft:player") {
              try { e.addEffect("poison", 120, { amplifier: 0 }); } catch (err) {}
            }
          }
        }
        else if (cls === "Vampiro") {
          let night = false;
          try { const t = world.getTimeOfDay?.(); night = typeof t === "number" && t > 13000; } catch (e) {}
          if (night || world.getDynamicProperty("aetheria_bloodmoon") === true) p.addEffect("regeneration", 220, { amplifier: lvl >= 5 ? 1 : 0 });
        }
        else if (cls === "Bardo" && lvl >= 5) {
          for (const q of world.getPlayers({ location: p.location, maxDistance: 10 })) { try { q.addEffect("regeneration", 220, { amplifier: 0 }); } catch (e) {} }
        }
        else if (cls === "Assassino" && lvl >= 5 && p.isSneaking) p.addEffect("speed", 220, { amplifier: 1 });

        const sub = p.getDynamicProperty("aetheria_subclass");
        if (sub === "Minerador" && p.location.y < 20) p.addEffect("resistance", 220, { amplifier: 0 });
        else if (sub === "Lenhador" && p.location.y >= 60) p.addEffect("regeneration", 220, { amplifier: 0 });
        else if (sub === "Explorador") p.addEffect("speed", 220, { amplifier: 0 });
        else if (sub === "Lutador") p.addEffect("strength", 220, { amplifier: 0 });
      } catch (e) {}
    }
  }

  if (tick % 60 === 0) {
    // Mecânicas dos chefões rastreados (spawn/evento). Reconciliação completa só a cada ~60 s.
    if (tick % 1200 === 0) {
      for (const type of BOSS_TYPES) {
        try { for (const e of world.getDimension("overworld").getEntities({ type })) if (![...bosses].some(b => b.id === e.id)) bosses.add(e); } catch (e) {}
      }
    }
    for (const b of [...bosses]) {
      if (!valid(b)) { bosses.delete(b); continue; }
      const now = system.currentTick;
      if ((bossCd.get(b.id) ?? 0) > now) continue;
      const isArchon = b.typeId === "aetheria:eclipse_archon";
      const isQueen = b.typeId === "aetheria:shadow_queen";
      let near = false;
      try {
        for (const p of world.getPlayers({ location: b.location, maxDistance: isArchon ? 9 : 7 })) {
          near = true;
          try {
            p.applyDamage(isArchon ? 13 : 10, { cause: EntityDamageCause.entityAttack, damagingEntity: b });
            const d = p.location;
            p.applyKnockback(d.x - b.location.x, d.z - b.location.z, isArchon ? 1.7 : 1.4, 0.6);
          } catch (e) {}
        }
      } catch (e) {}
      if (near) {
        bossCd.set(b.id, now + (isArchon ? 85 : 100));
        particles(b.dimension, b.location, isArchon ? "minecraft:endrod" : "minecraft:explosion_particle", 8);
        sound(b.dimension, b.location, "random.explode");
      }
      try {
        const h = b.getComponent(EntityComponentTypes.Health);
        if (!h) continue;
        const ratio = h.currentValue / h.effectiveMax;
        if (ratio < 0.65 && b.getDynamicProperty("summoned") !== true) {
          b.setDynamicProperty("summoned", true);
          const minion = isArchon ? "aetheria:crystal_golem" : isQueen ? "aetheria:shadow_skeleton" : "aetheria:crystal_golem";
          for (let i = 0; i < 3; i++) b.dimension.spawnEntity(minion, { x: b.location.x + (i - 1) * 3, y: b.location.y + 1, z: b.location.z + 2 });
          if (isQueen || isArchon) {
            const pl = world.getPlayers({ location: b.location, maxDistance: 24 })[0];
            if (pl) b.teleport({ x: pl.location.x + 3, y: pl.location.y + 1, z: pl.location.z });
          }
          for (const pl of world.getPlayers({ location: b.location, maxDistance: 32 })) {
            msg(pl, isArchon ? "§b✦ FASE 2: O Arconte rasga o espaço e convoca Guardiões Astrais!" : isQueen ? "§5A Rainha invoca Esqueletos Sombrios e pisca até você!" : "§cO Golem invoca Golems de Cristal!");
          }
        }
        if (isArchon && ratio < 0.30 && b.getDynamicProperty("phase3") !== true) {
          b.setDynamicProperty("phase3", true);
          for (let i = 0; i < 3; i++) b.dimension.spawnEntity("aetheria:shadow_skeleton", { x: b.location.x + (i - 1) * 2.5, y: b.location.y + 1, z: b.location.z - 2 });
          for (const pl of world.getPlayers({ location: b.location, maxDistance: 36 })) {
            title(pl, "§b✦ ECLIPSE TOTAL! ✦", "§cFase Final do Arconte!");
            particles(pl.dimension, pl.location, "minecraft:endrod", 16);
          }
        }
      } catch (e) {}
    }
  }

  if (tick % 40 === 0) {
    try {
      const t = world.getTimeOfDay(), night = t > 13000 && t < 23000, day = world.getDay(), blood = world.getDynamicProperty("aetheria_bloodmoon") === true;
      if (night && world.getDynamicProperty("aetheria_moon_day") !== day) {
        world.setDynamicProperty("aetheria_moon_day", day);
        if (Math.random() < 0.25) {
          world.setDynamicProperty("aetheria_bloodmoon", true);
          for (const p of players) { title(p, "§4🌑 LUA SANGRENTA", "§cXP em dobro durante toda a noite!"); sound(p.dimension, p.location, "mob.evocation_illager.cast_spell"); }
        }
      } else if (!night && blood) {
        world.setDynamicProperty("aetheria_bloodmoon", false);
        for (const p of players) msg(p, "§a☀ A Lua Sangrenta se dissipou.");
      }
    } catch (e) {}

    for (const p of players) {
      if (p.getDynamicProperty("aetheria_treasure_state") === 1) {
        const dx = p.location.x - (p.getDynamicProperty("aetheria_treasure_x") ?? 1e9), dz = p.location.z - (p.getDynamicProperty("aetheria_treasure_z") ?? 1e9);
        if (dx * dx + dz * dz < 25) {
          p.setDynamicProperty("aetheria_treasure_state", 2);
          addItem(p, "aetheria:mithril_ingot", 2); addItem(p, "minecraft:emerald", 3); addItem(p, "minecraft:diamond", 1);
          if (Math.random() < 0.5) addItem(p, "aetheria:rune_power", 1);
          awardXp(p, 100, "Tesouro encontrado");
          particles(p.dimension, p.location, "minecraft:endrod", 14);
          sound(p.dimension, p.location, "random.levelup");
          title(p, "§6💰 TESOURO ENCONTRADO!", "§e+2 Mithril, +3 Esmeraldas, +1 Diamante");
        }
      }
    }
  }

  if (tick % 1200 === 0 && !perfMode()) {
    for (const p of players) {
      try {
        const near = p.dimension.getEntities({ type: "aetheria:goblin_scout", location: p.location, maxDistance: 48 }).length;
        if (near < 5 && Math.random() < 0.6) {
          const a = Math.random() * Math.PI * 2, x = p.location.x + Math.cos(a) * 24, z = p.location.z + Math.sin(a) * 24;
          p.dimension.spawnEntity("aetheria:goblin_scout", { x, y: surfaceY(p.dimension, x, z), z });
        }
      } catch (e) {}
    }
  }
  tickDimensions(tick);
  tickBossPowers(tick);
}, 10);
'''

if __name__ == "__main__":
    main()
