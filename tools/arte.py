import json,random,os,shutil,math
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R='AetheriaRPG_RP'; B='AetheriaRPG_BP'
def h(c): return tuple(int(c[i:i+2],16) for i in (0,2,4))
def sh(c,f): return tuple(max(0,min(255,int(v*f+(10 if f>1 else 0)))) for v in c)
def save(f,d):
    os.makedirs(os.path.dirname(f),exist_ok=True); json.dump(d,open(f,'w'),indent=1,ensure_ascii=False)
# ---------- ITENS 16x16 ----------
def icon(draw,pal):
    im=Image.new('RGBA',(16,16)); d=ImageDraw.Draw(im); draw(d,pal)
    a=im.load(); out=im.copy(); o=out.load()
    for x in range(16):
        for y in range(16):
            if a[x,y][3]==0 and any(0<=x+i<16 and 0<=y+j<16 and a[x+i,y+j][3] for i,j in((1,0),(-1,0),(0,1),(0,-1))): o[x,y]=(24,18,30,255)
    return out
def P(m): l,b,dk=m; return {'l':h(l),'m':h(b),'d':h(dk)}
M={'aco':('f0d9b5','b58b62','6e4f38'),'mithril':('e8fdff','6fd6f0','2b7fa6'),'runica':('e9c9ff','a64cf0','55208f'),
'adamantita':('c7b8ff','6a57c9','2f2668'),'abismo':('8a6bb0','3b2a55','150f24'),'carmesim':('ffb3a8','e0433f','861b2c'),
'sombra':('b9c6d3','65768a','323c4c'),'ouro':('fff3a8','f4bf32','a86a12'),'madeira':('b98752','84572f','4e311c'),
'celestial':('ffffff','7df9ff','f4bf32'),'eclipse':('ff9ef5','9b3df0','240b4c')}
W=P(M['madeira']); G=P(M['ouro'])
def blade(d,p,short=False,gem=None):
    e=10 if short else 13
    for x in range(5,e+2):
        for y in range(1,11):
            t=x+y
            if t in(14,15,16) and x-y>=-3 and x-y<=2*e-14: d.point((x,y),fill=p['l' if t==14 else 'm' if t==15 else 'd'])
    d.point((e+1,14-e),fill=p['l'])
    d.line([(3,7),(8,12)],fill=G['m']); d.point((3,7),fill=G['l']); d.point((8,12),fill=G['d'])
    d.line([(2,13),(4,11)],fill=W['m']); d.point((3,13),fill=W['d']); d.point((1,14),fill=gem or p['m'])
def axe(d,p):
    d.line([(2,14),(10,6)],fill=W['m']); d.line([(3,14),(11,6)],fill=W['d'])
    d.polygon([(7,3),(10,1),(14,5),(12,8),(10,6),(9,5)],fill=p['m']); d.line([(10,1),(14,5),(12,8)],fill=p['l']); d.line([(7,3),(10,6)],fill=p['d'])
def hammer(d,p):
    d.line([(2,14),(9,7)],fill=W['m']); d.line([(3,14),(10,7)],fill=W['d'])
    d.polygon([(6,4),(9,1),(15,7),(12,10)],fill=p['m']); d.line([(6,4),(9,1)],fill=p['l']); d.line([(12,10),(15,7)],fill=p['d']); d.line([(9,5),(11,7)],fill=G['m'])
def staff(d,p):
    d.line([(2,14),(10,6)],fill=W['m']); d.line([(3,14),(10,7)],fill=W['d'])
    d.ellipse([8,1,14,7],fill=p['m']); d.rectangle([10,2,11,3],fill=p['l']); d.line([(10,7),(13,6)],fill=p['d'])
    d.point((8,7),fill=G['m']); d.point((7,5),fill=G['m']); d.point((11,8),fill=G['m'])
def bow(d,p):
    for a,b in (((13,2),(8,2)),((8,2),(4,4)),((4,4),(2,8)),((2,8),(2,13))): d.line([a,b],fill=W['m'],width=2)
    d.line([(13,3),(3,13)],fill=(235,235,245)); d.rectangle([4,4,5,5],fill=p['m']); d.point((13,2),fill=p['l']); d.point((2,13),fill=p['l'])
def helmet(d,p):
    d.polygon([(4,3),(11,3),(13,5),(13,12),(10,12),(10,8),(5,8),(5,12),(2,12),(2,5)],fill=p['m'])
    d.line([(4,3),(11,3)],fill=p['l']); d.line([(3,5),(3,10)],fill=p['l']); d.line([(12,6),(12,11)],fill=p['d']); d.line([(5,7),(10,7)],fill=p['d']); d.line([(7,3),(7,6)],fill=G['m']); d.line([(8,3),(8,6)],fill=G['d'])
def chest(d,p):
    d.polygon([(1,3),(5,2),(6,4),(9,4),(10,2),(14,3),(14,7),(12,7),(12,14),(3,14),(3,7),(1,7)],fill=p['m'])
    d.line([(2,3),(5,3)],fill=p['l']); d.line([(10,3),(13,3)],fill=p['l']); d.line([(4,6),(4,12)],fill=p['l']); d.line([(11,6),(11,13)],fill=p['d']); d.line([(3,11),(12,11)],fill=p['d']); d.rectangle([7,6,8,8],fill=G['m']); d.point((7,6),fill=G['l'])
def boots(d,p):
    for x in (1,9):
        d.polygon([(x+1,3),(x+4,3),(x+4,10),(x+5,11),(x+5,13),(x+1,13)],fill=p['m']); d.line([(x+1,3),(x+4,3)],fill=G['m']); d.line([(x+2,5),(x+2,11)],fill=p['l']); d.line([(x+1,13),(x+5,13)],fill=p['d'])
def ingot(d,p):
    d.polygon([(1,9),(8,4),(14,6),(14,9),(7,13),(1,11)],fill=p['m']); d.polygon([(2,9),(8,5),(13,6),(7,10)],fill=p['l']); d.polygon([(7,11),(14,7),(14,9),(7,13)],fill=p['d'])
def nugget(d,p):
    d.polygon([(4,8),(7,5),(11,7),(12,10),(8,12),(5,11)],fill=p['m']); d.line([(5,8),(7,6),(9,7)],fill=p['l']); d.line([(8,12),(12,10)],fill=p['d'])
def raw(d,p):
    d.polygon([(2,8),(5,3),(9,4),(13,7),(12,12),(7,14),(3,12)],fill=(110,103,104))
    for poly in ([(5,4),(8,5),(6,8)],[(9,8),(13,8),(11,11)],[(4,10),(7,10),(6,13)]): d.polygon(poly,fill=p['m']); d.point(poly[0],fill=p['l'])
def gem(d,p): d.polygon([(8,1),(13,6),(8,14),(3,6)],fill=p['m']); d.polygon([(8,1),(3,6),(8,6)],fill=p['l']); d.polygon([(8,6),(13,6),(8,14)],fill=p['d'])
def rune(sym):
    def f(d,p):
        d.polygon([(4,1),(11,1),(13,4),(13,12),(10,14),(5,14),(2,12),(2,4)],fill=(92,90,104)); d.line([(4,1),(11,1)],fill=(140,138,155)); d.line([(5,14),(10,14)],fill=(55,52,66))
        d.line(sym,fill=p['m'],width=2); d.point(sym[0],fill=p['l'])
    return f
def amulet(d,p): d.arc([3,0,12,9],180,360,fill=G['m']); d.line([(3,4),(6,8)],fill=G['m']); d.line([(12,4),(9,8)],fill=G['m']); d.ellipse([4,7,11,14],fill=G['m']); d.ellipse([6,9,9,12],fill=p['m']); d.point((6,9),fill=p['l'])
def totem(d,p): d.rectangle([5,1,10,7],fill=p['m']); d.rectangle([3,8,12,9],fill=G['m']); d.rectangle([6,10,9,14],fill=p['d']); d.line([(5,1),(10,1)],fill=p['l']); d.point((6,4),fill=(80,255,220)); d.point((9,4),fill=(80,255,220)); d.line([(6,6),(9,6)],fill=p['d'])
def scroll(d,p): d.rectangle([3,3,12,12],fill=(232,212,160)); d.rectangle([2,1,13,3],fill=(196,160,104)); d.rectangle([2,12,13,14],fill=(196,160,104)); [d.line([(5,y),(10,y)],fill=(120,86,50)) for y in (5,7,9)]; d.rectangle([9,10,11,13],fill=p['m'])
def book(d,p): d.rectangle([3,2,12,13],fill=p['m']); d.line([(4,14),(12,14)],fill=(230,222,200)); d.line([(4,2),(4,13)],fill=p['d']); d.polygon([(8,5),(10,7),(8,10),(6,7)],fill=G['m']); d.line([(5,2),(12,2)],fill=p['l'])
def mapa(d,p): d.rectangle([2,2,13,13],fill=(226,204,148)); d.polygon([(4,4),(9,3),(11,8),(7,12),(3,9)],fill=(104,166,78)); d.line([(10,2),(8,7),(10,13)],fill=(70,140,220)); d.line([(4,6),(6,8)],fill=p['m']); d.line([(6,6),(4,8)],fill=p['m'])
def orb(d,p): d.ellipse([2,2,13,13],fill=p['m']); d.ellipse([4,3,7,6],fill=p['l']); d.polygon([(6,5),(11,8),(6,11)],fill=G['l'])
def lyre(d,p): d.arc([3,0,12,12],0,180,fill=G['m'],width=2); d.line([(3,2),(3,7)],fill=G['l'],width=2); d.line([(11,2),(11,7)],fill=G['d'],width=2); d.line([(3,4),(12,4)],fill=W['m']); [d.line([(x,5),(x,10)],fill=(245,245,245)) for x in (6,8)]; d.rectangle([6,12,9,14],fill=G['m'])
def mat(n):
    for k in M:
        if k in n: return P(M[k])
    return P(M['sombra'])
def draw_item(n):
    p=mat(n)
    for suf,fn in (('_helmet',helmet),('_chestplate',chest),('_boots',boots),('_ingot',ingot),('_nugget',nugget),('_sword',blade),('_axe',axe)):
        if n.endswith(suf): return icon(fn,p)
    if n.startswith('raw_'): return icon(raw,p)
    C=lambda k:P(M[k])
    sp={'runeblade':(blade,C('runica')),'lamina_do_abismo':(lambda d,p:blade(d,p,gem=(255,60,130)),C('abismo')),
    'punhal_carmesim':(lambda d,p:blade(d,p,True),C('carmesim')),'adaga_do_assassino':(lambda d,p:blade(d,p,True),C('sombra')),
    'machado_do_guerreiro':(axe,C('mithril')),'ignis_battleaxe':(axe,C('carmesim')),'martelo_do_paladino':(hammer,C('sombra')),'mage_staff':(staff,C('mithril')),
    'cajado_sombrio':(staff,C('runica')),'varinha_simples':(staff,C('adamantita')),'twilight_bow':(bow,C('runica')),
    'elmo_do_abismo':(helmet,C('abismo')),'manto_sombrio':(chest,C('abismo')),'ambar':(gem,C('ouro')),
    'rune_speed':(rune([(9,3),(6,8),(9,8),(6,12)]),C('mithril')),'rune_power':(rune([(7,3),(7,12),(5,6),(10,6)]),C('carmesim')),
    'rune_vitality':(rune([(7,4),(7,11),(7,7),(4,7),(11,7)]),P(('d0ffd8','3fd86a','1d7a3a'))),'rune_flame':(rune([(8,3),(5,8),(7,11),(10,9),(8,6)]),P(('ffe58a','ff8c1a','a83c08'))),
    'ability_amulet':(amulet,C('runica')),'companion_charm':(amulet,C('ouro')),'performance_charm':(amulet,C('mithril')),
    'ancestral_totem':(totem,C('aco')),'umbral_totem':(totem,C('abismo')),'class_scroll':(scroll,C('carmesim')),
    'aetheria_guide':(book,C('runica')),'aetheria_map':(mapa,C('carmesim')),'animator_orb':(orb,C('runica')),'lira_do_bardo':(lyre,C('ouro')),
    'rift_crystal':(gem,C('eclipse')),'eclipse_sigil':(totem,C('eclipse')),'runic_hammer':(hammer,C('ouro')),
    'celestial_blade':(lambda d,p:blade(d,p,gem=(125,249,255)),C('celestial'))}
    if n not in sp: return None
    fn,p=sp[n]; return icon(fn,p)
os.makedirs('tools/previas',exist_ok=True); shutil.copy(R+'/textures/items/aetheria_map.png','tools/previas/mapa.png')
for f in os.listdir(R+'/textures/items'):
    res=draw_item(f[:-4])
    if res is not None: res.save(R+'/textures/items/'+f)
# ---------- BLOCOS ----------
def noise(base,amp=.12,size=16):
    im=Image.new('RGBA',(size,size))
    for x in range(size):
        for y in range(size): im.putpixel((x,y),sh(h(base),1+random.uniform(-amp,amp))+(255,))
    return im
random.seed(7)
for n,base,k in (('aco_ore','7f7f7f','aco'),('mithril_ore','7f7f7f','mithril'),('ambar_ore','7f7f7f','ouro'),('adamantita_ore','4a4a52','adamantita')):
    im=noise(base); d=ImageDraw.Draw(im); p=P(M[k])
    for x,y in ((2,2),(10,1),(6,6),(12,8),(2,11),(9,12)):
        d.polygon([(x+1,y),(x+3,y+1),(x+2,y+3),(x,y+2)],fill=p['m']); d.point((x+1,y+1),fill=p['l']); d.line([(x,y+3),(x+2,y+4)],fill=p['d'])
    im.save(f'{R}/textures/blocks/{n}.png')
im=noise('6fd6f0',.05); d=ImageDraw.Draw(im); p=P(M['mithril'])
d.line([(0,15),(15,15),(15,0)],fill=p['d']); d.line([(0,14),(0,0),(14,0)],fill=p['l']); d.rectangle([3,3,12,12],outline=p['d']); d.line([(4,11),(4,4),(11,4)],fill=p['l']); im.save(R+'/textures/blocks/mithril_block.png')
im=noise('4a3a66'); d=ImageDraw.Draw(im); d.rectangle([0,0,15,15],outline=(38,28,58)); d.line([(8,2),(4,8),(8,13),(12,8),(8,2)],fill=(120,230,255)); d.line([(8,5),(8,10)],fill=(220,250,255)); im.save(R+'/textures/blocks/runestone_block.png')
# ---------- MOBS: geometria + textura 128x128 ----------
def cube(o,s,col,face=None,rot=None,piv=None): return dict(o=o,s=s,col=col,face=face,rot=rot,piv=piv)
def build(name,cfg):
    skin,shirt,pants,boot,hair,eye=[h(c) for c in cfg['pal']]
    wa,ha,bw,hw,leg,bh,aw=cfg['prop']  # largura da perna, -, largura tronco, cabeça, altura perna, altura tronco, braço
    hy=leg+bh; hz=hw/2; bx=bw/2
    def face(px,W,H):  # olhos e boca
        ey=H//2-1
        for x in (1,W-3):
            px(x,ey,(255,255,255) if not cfg.get('glow') else eye); px(x+1,ey,eye)
            px(x,ey-1,sh(skin,.6)); px(x+1,ey-1,sh(skin,.6))
        for x in range(W//2-1,W//2+1): px(x,ey+3,sh(skin,.45))
        px(W//2,ey+1,sh(skin,.82))
        for x in range(W): px(x,0,hair)
        if cfg.get('beard'):
            for y in range(ey+2,H):
                for x in range(1,W-1):
                    if not(y==ey+3 and W//2-1<=x<=W//2): px(x,y,sh(hair,1-.04*((x+y)%3)))
    def torso(px,W,H):
        for x in range(W): px(x,H-3,sh(boot,1.1)); px(x,0,sh(shirt,1.25))
        px(W//2,H-3,(244,191,50)); px(W//2-1,H-3,(244,191,50))
        g=h(cfg.get('gem','f4bf32'))
        for x,y in ((W//2,2),(W//2-1,3),(W//2,3),(W//2,4)): px(x,y,g)
    def legf(px,W,H):
        for x in range(W):
            for y in range(H-3,H): px(x,y,sh(boot,1 if y>H-3 else 1.3))
    def armf(px,W,H):
        for x in range(W):
            for y in range(H-3,H): px(x,y,skin)
            px(x,H-4,sh(boot,1.2))
    bones={'root':(None,[0,0,0],[]),
     'body':('root',[0,leg,0],[cube([-bx,leg,-2.5],[bw,bh,5],shirt,torso)]),
     'head':('body',[0,hy,0],[cube([-hz,hy,-hz],[hw,hw,hw],skin,face)]),
     'hat':('head',[0,hy,0],[]),
     'rightArm':('body',[-bx,hy-2,0],[cube([-bx-aw,leg,-2],[aw,bh,4],shirt,armf)]),
     'leftArm':('body',[bx,hy-2,0],[cube([bx,leg,-2],[aw,bh,4],shirt,armf)]),
     'rightLeg':('root',[-wa/2,leg,0],[cube([-wa,0,-2],[wa,leg,4],pants,legf)]),
     'leftLeg':('root',[wa/2,leg,0],[cube([0,0,-2],[wa,leg,4],pants,legf)]),
     'rightItem':('rightArm',[-bx-aw/2,leg+1,0],[]),'leftItem':('leftArm',[bx+aw/2,leg+1,0],[])}
    hat=bones['hat'][2]; body=bones['body'][2]; top=hy+hw
    for e in cfg['extra']:
        if e=='ears': hat+= [cube([-hz-4,hy+4,-1],[4,2,1],skin),cube([hz,hy+4,-1],[4,2,1],skin),cube([-1,hy+2,-hz-2],[2,2,2],sh(skin,.85))]
        if e=='hair': hat+= [cube([-hz-.3,top-2,-hz-.3],[hw+.6,2.5,hw+.6],hair),cube([-hz-.3,hy+1,hz-1],[hw+.6,hw-3,1.4],hair)]
        if e=='hood': hat+= [cube([-hz-.5,top-1,-hz-.5],[hw+1,2,hw+1],shirt),cube([-hz-.5,hy,hz-.5],[hw+1,hw,1.5],shirt),cube([-hz-.5,hy,-hz],[1,hw-1,hw],shirt),cube([hz-.5,hy,-hz],[1,hw-1,hw],shirt)]
        if e=='crown':
            g=(244,191,50); hat+= [cube([-hz-.3,top-1,-hz-.3],[hw+.6,2,hw+.6],g)]+[cube([x,top+1,z],[1,3,1],g) for x in (-hz,hz-1) for z in (-hz,hz-1)]+[cube([-.5,top+1,-hz-.3],[1,4,1],(220,60,120))]
        if e=='spikes': body+= [cube([x,hy-1,-1],[2,5,2],eye) for x in (-bx-2,bx)]+[cube([-1,leg+3,2.5],[2,6,2],eye)]
        if e=='shoulders':
            for a,x in (('rightArm',-bx-aw-.8),('leftArm',bx-.8)): bones[a][2].append(cube([x,hy-4,-3],[aw+1.6,5,6],sh(shirt,.8)))
        if e=='robe': body+= [cube([-bx-.4,leg-leg*.65,-2.9],[bw+.8,leg*.65+1,5.8],shirt)]
        if e=='cape': body+= [cube([-bx,3,2.6],[bw,hy-4,1],sh(boot,1.3))]
        if e=='bag': body+= [cube([-bx+1,leg+2,2.5],[bw-2,bh-3,3],boot)]
    # empacota UVs por face e pinta
    rects=[]
    for bn,(par,pv,cs) in bones.items():
        for c in cs:
            W,H,D=[max(1,int(round(v))) for v in c['s']]
            c['uv']={}
            for f,(u,v) in dict(north=(W,H),south=(W,H),east=(D,H),west=(D,H),up=(W,D),down=(W,D)).items(): rects.append((v,u,c,f))
    TS=128
    while True:
        x=y=rowh=0; ok=True
        for v,u,c,f in sorted(rects,key=lambda r:-r[0]):
            if x+u>TS: x=0; y+=rowh; rowh=0
            if y+v>TS: ok=False; break
            c['uv'][f]={'uv':[x,y],'uv_size':[u,v]}; x+=u; rowh=max(rowh,v)
        if ok: break
        TS*=2
    tex=Image.new('RGBA',(TS,TS)); random.seed(name)
    shade=dict(up=1.18,north=1.0,south=.86,east=.92,west=.92,down=.68)
    for v,u,c,f in rects:
        ox,oy=c['uv'][f]['uv']
        def px(x,y,col,ox=ox,oy=oy,u=u,v=v):
            if 0<=x<u and 0<=y<v: tex.putpixel((ox+int(x),oy+int(y)),tuple(col[:3])+(255,))
        for i in range(u):
            for j in range(v):
                k=shade[f]*(1+random.uniform(-.05,.05))
                if f not in('up','down'): k*=1.06-.16*j/max(1,v-1)
                if i in(0,u-1) and u>2: k*=.88
                px(i,j,sh(c['col'],k))
        if cfg.get('stone') and c['col']!=eye:
            for _ in range(u*v//14):
                i,j=random.randrange(u),random.randrange(v); px(i,j,sh(c['col'],.6)); px(i+1,j+1,sh(c['col'],.65))
        if f=='north' and c['face']: c['face'](px,u,v)
        if c['face'] in (legf,armf) and f in('south','east','west'): c['face'](px,u,v)
    tex.save(f'{R}/textures/entity/{name}.png')
    out=[]
    for bn,(par,pv,cs) in bones.items():
        b={'name':bn,'pivot':pv}
        if par: b['parent']=par
        if cs: b['cubes']=[{'origin':c['o'],'size':c['s'],'uv':c['uv']} for c in cs]
        out.append(b)
    save(f'{R}/models/entity/{name}.geo.json',{'format_version':'1.16.0','minecraft:geometry':[{'description':{'identifier':f'geometry.aetheria.{name}','texture_width':TS,'texture_height':TS,'visible_bounds_width':5,'visible_bounds_height':6,'visible_bounds_offset':[0,2,0]},'bones':out}]})
    # prévia frontal
    cv=Image.new('RGBA',(40,52))
    cubes=sorted([c for _,_,cs in bones.values() for c in cs],key=lambda c:-c['o'][2])
    for c in cubes:
        r=c['uv']['north']; (a,b),(u,v)=r['uv'],r['uv_size']
        cv.alpha_composite(tex.crop((a,b,a+u,b+v)),(int(round(20+c['o'][0])),int(round(50-c['o'][1]-v))))
    return cv
# pal: pele, roupa, calça, bota, cabelo, olhos | prop: perna_larg, _, tronco, cabeça, perna_alt, tronco_alt, braço
mobs={
'goblin_scout':dict(pal=['7cb342','7a4a2a','4e3524','33241a','2e4a1c','d32f2f'],prop=(3,0,7,8,8,9,3),extra=['ears']),
'shadow_skeleton':dict(pal=['cfd2d6','2c3440','9ba0a8','1b2028','14171d','29e7ff'],prop=(3,0,7,8,12,11,3),extra=['hood','cape'],glow=True,gem='29e7ff'),
'crystal_golem':dict(pal=['8fa3b5','6f8598','5a6d7e','47586a','46d9ee','7df9ff'],prop=(5,0,11,8,9,12,5),extra=['spikes','shoulders'],glow=True,stone=True,gem='7df9ff'),
'ancient_golem':dict(pal=['77808a','5f6b74','4c565e','394149','4f7d32','ffb21e'],prop=(6,0,14,9,11,14,6),extra=['spikes','shoulders'],glow=True,stone=True,gem='ffb21e'),
'shadow_queen':dict(pal=['d9c8ee','3a1d63','27124a','1a0c33','150a28','ff2e88'],prop=(3,0,7,8,12,11,3),extra=['hair','crown','robe','cape'],glow=True,gem='ff2e88'),
'eclipse_archon':dict(pal=['efe6ff','1c1038','0e0720','f4bf32','120826','00f0ff'],prop=(4,0,10,8,13,13,4),extra=['crown','spikes','shoulders','robe','cape'],glow=True,gem='00f0ff'),
'npc_elder':dict(pal=['dcaa82','c9cfd6','7b8791','5a4632','f2f2f2','3a6ea5'],prop=(4,0,8,8,12,12,3),extra=['hair','robe'],beard=True,gem='29c8f0'),
'npc_merchant':dict(pal=['eab18a','7b2d8e','47304f','6b4423','a8571f','2e7d32'],prop=(4,0,8,8,12,12,3),extra=['hair','robe','bag']),
'npc_trainer':dict(pal=['c98f66','1565c0','37474f','4e342e','3b2b20','263238'],prop=(4,0,9,8,12,12,4),extra=['hair','shoulders','cape'])}
prev=Image.new('RGBA',(40*len(mobs),52),(150,185,215,255))
for i,(n,c) in enumerate(mobs.items()): im=build(n,c); im.resize((160,208),0).save(f'tools/previas/{n}.png'); prev.alpha_composite(im,(40*i,0))
prev.resize((prev.width*5,prev.height*5),0).save('tools/previas/mobs.png')
for f in os.listdir(R+'/entity'):
    d=json.load(open(R+'/entity/'+f)); s=d['minecraft:client_entity']['description']['scripts']
    s['animate']=[a for a in s['animate'] if 'attack' not in a]+[{'attack':'variable.attack_time > 0.0'}]; save(R+'/entity/'+f,d)
# ---------- ARMADURA VISÍVEL (attachables) ----------
def armor_tex(p):
    im=Image.new('RGBA',(64,32)); random.seed(str(p))
    def box(u,v,w,hh,dp,keep=lambda f,x,y:True):
        for f,(x0,y0,a,b,k) in dict(up=(u+dp,v,w,dp,1.1),down=(u+dp+w,v,w,dp,.7),east=(u,v+dp,dp,hh,.85),north=(u+dp,v+dp,w,hh,1),west=(u+dp+w,v+dp,dp,hh,.85),south=(u+2*dp+w,v+dp,w,hh,.8)).items():
            for x in range(a):
                for y in range(b):
                    if not keep(f,x,y): continue
                    c=p['m']
                    if y==0: c=p['l']
                    elif y==b-1 or x in(0,a-1): c=p['d']
                    im.putpixel((x0+x,y0+y),sh(c,k*(1+random.uniform(-.05,.05)))+(255,))
    return im,box
os.makedirs(R+'/textures/models/armor',exist_ok=True)
slots={'helmet':('head','geometry.humanoid.armor.helmet'),'chestplate':('torso','geometry.humanoid.armor.chestplate'),'boots':('feet','geometry.humanoid.armor.boots')}
items=[(f'{s}_{k}',s,k) for s in ('aco','mithril','runica','adamantita') for k in slots]+[('elmo_do_abismo','abismo','helmet'),('manto_sombrio','abismo','chestplate')]
for item,s,k in items:
    p=P(M[s]); im,box=armor_tex(p)
    if k=='helmet':
        box(0,0,8,8,8,lambda f,x,y: f!='down' and not(f=='north' and y>=3 and 1<=x<=6))
        for x in (11,12): [im.putpixel((x,y),G['m']+(255,)) for y in (8,9,10)]
    elif k=='chestplate':
        box(16,16,8,12,4); box(40,16,4,12,4,lambda f,x,y: f=='up' or (f!='down' and y<6))
        for x in (23,24): [im.putpixel((x,y),G['m']+(255,)) for y in (23,24,25)]
    else: box(0,16,4,12,4,lambda f,x,y: f=='down' or (f!='up' and y>=7))
    im.save(f'{R}/textures/models/armor/{item}.png')
    slot,geo=slots[k]
    save(f'{R}/attachables/{item}.json',{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':'aetheria:'+item,
      'materials':{'default':'armor','enchanted':'armor_enchanted'},'textures':{'default':'textures/models/armor/'+item,'enchanted':'textures/misc/enchanted_actor_glint'},
      'geometry':{'default':geo},'scripts':{'parent_setup':f"variable.{ {'helmet':'helmet','chestplate':'chest','boots':'boot'}[k]}_layer_visible = 0.0;"},
      'render_controllers':['controller.render.armor']}}})
# ícone do pack
ic=Image.new('RGBA',(32,32),(28,20,48,255)); d=ImageDraw.Draw(ic); d.rectangle([1,1,30,30],outline=(244,191,50))
ic.alpha_composite(draw_item('lamina_do_abismo').resize((28,28),0),(2,2))
for f in (R,B): ic.resize((256,256),0).save(f+'/pack_icon.png')

import sys; sys.path.insert(0,'tools')
import classes_gen; classes_gen.gerar(globals())
