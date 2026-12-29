"""Conjuntos exclusivos de classe: 8 classes x 3 estágios x (4 peças 3D + arma)."""
import json,random,os
from PIL import Image,ImageDraw
# id: nome, material, cor principal, escura, detalhe, emblema de receita, estágios, arma
C={
'guerreiro':('Guerreiro','8d96a3','4a515e','d63a2f','flint',('Recruta','Berserker','Senhor da Guerra'),'Machado'),
'bruxo':('Bruxo','4b2a6b','231336','6dff5a','spider_eye',('Iniciado','Ocultista','Arquibruxo'),'Cajado'),
'mago':('Mago','2b55b8','152c6b','ffd84a','lapis_lazuli',('Aprendiz','Conjurador','Arquimago'),'Cajado'),
'paladino':('Paladino','e9e6dc','a7a08c','f4bf32','gold_ingot',('Escudeiro','Cruzado','Serafim'),'Martelo'),
'vampiro':('Vampiro','2a1a22','120a10','c3132f','redstone',('Neófito','Nobre','Lorde Carmesim'),'Punhal'),
'bardo':('Bardo','2e8b6e','175443','ff8c3a','copper_ingot',('Trovador','Menestrel','Lenda Viva'),'Alaúde'),
'arqueiro':('Arqueiro','4f7a32','2c4a1c','c99a5b','feather',('Batedor','Patrulheiro','Guardião Silvestre'),'Arco'),
'assassino':('Assassino','30343f','14161d','8a5cff','string',('Gatuno','Sombra','Ceifador'),'Adaga')}
SLOTS={'capacete':('head','armor_head',(1,3,4),'helmet',2),'peitoral':('chest','armor_torso',(3,7,9),'chest',4),
       'calcas':('legs','armor_legs',(2,5,7),'leg',3),'botas':('feet','armor_feet',(1,3,4),'boot',1)}
HEADNAME={'guerreiro':'Elmo Chifrudo','bruxo':'Chapéu de Bruxo','mago':'Chapéu Arcano','paladino':'Elmo Alado','vampiro':'Coroa Noturna','bardo':'Boina Emplumada','arqueiro':'Capuz Galhado','assassino':'Capuz Velado'}
PECA={'peitoral':'Traje','calcas':'Calças','botas':'Botas'}
def c(o,s,col,inf=0,rot=None,piv=None): return dict(o=o,s=s,col=col,inf=inf,rot=rot,piv=piv)

def modelo(k,t,slot,m,dk,ac):
    b={}
    def add(bone,*cs): b.setdefault(bone,[]).extend(cs)
    gold=(244,191,50); bone=(235,226,200); white=(245,246,250); glow=ac
    pair=lambda f:[f(-1),f(1)]
    if slot=='capacete':
        def horns(col,n):
            for sd in(-1,1):
                x=-6.5 if sd<0 else 3.5
                add('head',c([x,28,-1],[3,2,2],col))
                add('head',c([-7.5 if sd<0 else 5.5,29,-1],[2,2+n,2],col,rot=[0,0,-18*sd],piv=[x+1.5,29,0]))
                if n>2: add('head',c([-7 if sd<0 else 6,31+n,-.5],[1,3,1],ac,rot=[0,0,-6*sd],piv=[x+1.5,31,0]))
        def hat(tall,brim):
            add('head',c([-6-brim,31,-6-brim],[12+2*brim,1,12+2*brim],dk),c([-4,32,-4],[8,3,8],m),c([-4,32,-4],[8,1,8],ac,.15),
                c([-3,35,-3],[6,3,6],m),c([-2,38,-2],[4,tall,4],m,rot=[10,0,0],piv=[0,38,0]),c([-1,37+tall,-.5],[2,3,2],m,rot=[35,0,8],piv=[0,37+tall,0]))
        def hood():
            add('head',c([-4,31,-4],[8,1,8],m,.7),c([-4,24,3],[8,8,1],m,.7),c([-4,24,-4],[1,8,7],m,.6),c([3,24,-4],[1,8,7],m,.6),c([-4,31,-4.8],[8,1,1],ac,.4))
        if k=='guerreiro':
            add('head',c([-4,28,-4],[8,4,8],m,.6),c([-4,24,3],[8,4,1],dk,.6),c([-.5,25,-4.8],[1,5,1],dk,.1)); horns(bone,t)
            if t==3: add('head',c([-1,32,-4],[2,4,9],ac),c([-4,28,-4],[8,1,8],gold,.75))
        if k=='bruxo':
            hat(1+t,t-1)
            if t>=2: add('head',c([-1.5,32,-5],[3,3,1],bone),c([-1,33,-5.2],[2,1,1],glow))
            if t==3: horns((40,24,52),2); add('head',*pair(lambda s:c([8*s-1,36,0],[2,2,2],glow,rot=[45,45,0],piv=[8*s,37,1])))
        if k=='mago':
            hat(2+2*t,t-2 if t>1 else 0); add('head',c([-1,33,-5],[2,2,1],ac))
            if t>=2: add('head',c([-.5,32.5,-5],[1,3,1],ac,.05,rot=[0,0,45],piv=[0,34,-4.5]))
            if t==3: add('head',*[c([x,35,z],[2,3,2],(125,235,255),rot=[0,45,20],piv=[x+1,36,z+1]) for x,z in((-10,-1),(8,-1),(-1,8))])
        if k=='paladino':
            add('head',c([-4,28,-4],[8,4,8],m,.6),c([-4,24,3],[8,4,1],m,.6),c([-4,24,-4],[1,4,7],m,.6),c([3,24,-4],[1,4,7],m,.6),c([-.5,28,-5],[1,4,1],gold,.2))
            for sd in(-1,1):
                for i in range(t+1): add('head',c([(-6 if sd<0 else 5),27+i*1.6,-1+i*1.4],[1,2,5],white if t>1 else gold,rot=[18,0,0],piv=[5*sd,28,0]))
            if t==3: add('head',c([-5,37,-5],[10,1,2],gold),c([-5,37,3],[10,1,2],gold),c([-5,37,-3],[2,1,6],gold),c([3,37,-3],[2,1,6],gold))
        if k=='vampiro':
            add('head',c([-4,31,-4],[8,2,8],dk,.4))
            for i,x in enumerate((-4,-1,2)): add('head',c([x+.5,33,-4],[1,1+t+(i==1),1],gold if t>1 else m),c([x+.5,33,3],[1,t,1],gold if t>1 else m))
            add('head',c([-1,31,-5],[2,2,1],ac))
            if t==3: add('head',*pair(lambda s:c([(-6 if s<0 else 5),29,0],[1,8,2],ac,rot=[-20,0,22*s],piv=[5*s,29,1])))
        if k=='bardo':
            add('head',c([-5,31,-5],[10,2,10],m,0,rot=[0,0,-7],piv=[0,31,0]),c([-4,33,-3],[7,2,7],m),c([-4,31,-4],[8,1,8],dk,.6))
            for i in range(t): add('head',c([4+i,33,-2+i*2],[1,6+2*t-i,3],(ac,white,gold)[i],rot=[-30,0,28-6*i],piv=[4,33,0]))
        if k=='arqueiro':
            hood()
            if t>=2:
                for sd in(-1,1):
                    add('head',c([3*sd-.5,32,0],[1,3+t,1],(150,108,66),rot=[0,0,22*sd],piv=[3*sd,32,0]),c([(-7 if sd<0 else 4),34,0],[3,1,1],(150,108,66)))
                    if t==3: add('head',c([(-8 if sd<0 else 7),36,0],[1,4,1],bone),c([(-10 if sd<0 else 8),37,0],[2,1,1],bone))
        if k=='assassino':
            hood(); add('head',c([-4,24,-4],[8,3,8],dk,.35),c([-3,28,-4.3],[2,1,1],glow),c([1,28,-4.3],[2,1,1],glow))
            if t==3: horns(dk,2)
    elif slot=='peitoral':
        add('body',c([-4,12,-2],[8,12,4],m,.55),c([-4,13,-2],[8,2,4],dk,.7),c([-1.5,18,-3.2],[3,3,1],ac if t>1 else dk,(t-1)*.2))
        for arm,x,sd in(('rightArm',-8,-1),('leftArm',4,1)):
            add(arm,c([x,18,-2],[4,6,4],m,.55),c([x,12,-2],[4,4,4],dk,.45))
            if t>=2: add(arm,c([x-.5+sd*.5,22,-3],[5,3,6],m if k!='guerreiro' else dk,.3),c([x-.5+sd*.5,21.5,-3],[5,1,6],gold,.4))
            if t==3: add(arm,c([x+1.5+sd*1.5,25,-.5],[1,4,1],ac,.2,rot=[0,0,25*sd],piv=[x+2,25,0]))
        cape={'guerreiro':3,'vampiro':1,'assassino':3,'mago':2,'bruxo':3,'bardo':3}
        if k in cape and t>=cape[k]-0: add('body',c([-4.5,6 if t<3 else 2,3],[9,18 if t<3 else 22,1],ac if k in('guerreiro','vampiro') else dk,rot=[8,0,0],piv=[0,24,3]))
        if k=='vampiro': add('body',*pair(lambda s:c([(-5 if s<0 else 4),23,-1],[1,3+t,4],ac,rot=[0,0,20*s],piv=[4.5*s,23,0])))
        if k in('paladino','vampiro') and t==3:
            wc=white if k=='paladino' else (110,10,30)
            for sd in(-1,1):
                for i in range(4):
                    x=3+i*4; add('body',c([x if sd>0 else -x-4,19+(i<2)*i*3-(i>=2)*(i-2)*1,3.5+i*.3],[4,9-i,1],wc if i<3 else gold,rot=[0,-22*sd,0],piv=[2*sd,22,3]))
        if k=='arqueiro': add('body',c([0,12,2.5],[4,11,3],(122,84,46),rot=[0,0,-22],piv=[2,18,3]),*[c([x,23,3],[1,2+t,1],white if t<3 else gold,rot=[0,0,-22],piv=[2,18,3]) for x in range(t)])
        if k=='bardo': add('body',c([0,13,3],[5,6,2],(170,105,50),rot=[0,0,-35],piv=[2,16,3]),c([2,19,3.3],[1,8,1],(90,55,30),rot=[0,0,-35],piv=[2,16,3]))
        if k in('mago','bruxo'): add('body',c([-4.5,8,-2.5],[9,5,5],m,.3),c([-1,8,-3],[2,10,1],ac,.1))
    elif slot=='calcas':
        add('body',c([-4,12,-2],[8,3,4],dk,.62),c([-1,12,-3.1],[2,2,1],gold if t>1 else ac))
        for leg,x,sd in(('rightLeg',-3.9,-1),('leftLeg',-.1,1)):
            add(leg,c([x,4,-2],[4,8,4],m,.35))
            if t>=2: add(leg,c([x+.5,5,-3],[3,3,1],dk,.25),c([x+1.5,6,-3.4],[1,1,1],ac,.2))
            if t==3: add(leg,c([x+(sd>0)*3.5,7,-2.5],[1,6,5],ac,.3,rot=[0,0,-12*sd],piv=[x+2,12,0]))
    else:
        for leg,x,sd in(('rightLeg',-3.9,-1),('leftLeg',-.1,1)):
            add(leg,c([x,0,-2],[4,5,4],dk,.6),c([x,4.5,-2],[4,1,4],gold if t>1 else ac,.75))
            if t>=2: add(leg,c([x+.5,0,-3.6],[3,2,2],m,.1))
            if t==3: add(leg,*[c([x+(sd>0)*3.8,2+i*1.5,i],[1,1,4],ac if k!='paladino' else white,rot=[20,0,0],piv=[x+2,2,0]) for i in range(3)])
    return b

PIV={'head':[0,24,0],'body':[0,24,0],'rightArm':[-5,22,0],'leftArm':[5,22,0],'rightLeg':[-1.9,12,0],'leftLeg':[1.9,12,0]}

def empacotar(G,bones,seed,glow):
    rects=[]
    for cs in bones.values():
        for q in cs:
            W,H,D=[max(1,int(round(v))) for v in q['s']]; q['uv']={}
            for f,(u,v) in dict(north=(W,H),south=(W,H),east=(D,H),west=(D,H),up=(W,D),down=(W,D)).items(): rects.append((v,u,q,f))
    TS=64
    while True:
        x=y=rh=0; ok=True
        for v,u,q,f in sorted(rects,key=lambda r:-r[0]):
            if x+u>TS: x=0; y+=rh; rh=0
            if y+v>TS or u>TS: ok=False; break
            q['uv'][f]={'uv':[x,y],'uv_size':[u,v]}; x+=u; rh=max(rh,v)
        if ok: break
        TS*=2
    tex=Image.new('RGBA',(TS,TS)); random.seed(seed); sh=G['sh']
    for v,u,q,f in rects:
        ox,oy=q['uv'][f]['uv']; k={'up':1.18,'down':.65,'north':1,'south':.84}.get(f,.9)
        for i in range(u):
            for j in range(v):
                l=k*(1+random.uniform(-.04,.04))*(1.08-.18*j/max(1,v-1))
                if u>2 and v>2 and (i in(0,u-1) or j==v-1): l*=.8
                if u>2 and j==0: l*=1.18
                tex.putpixel((ox+i,oy+j),sh(q['col'],l)+(255,))
    return tex,TS

def icone(G,k,t,slot,pal):
    icon,P,M,h=G['icon'],G['P'],G['M'],G['h']
    def head(d,p):
        g=G['G']; a=p['a']
        if k in('mago','bruxo'):
            d.polygon([(8,1 if t>1 else 3),(12,11),(4,11)],fill=p['m']); d.line([(8,2),(5,10)],fill=p['l']); d.line([(2,12),(14,12)],fill=p['d'],width=2); d.line([(5,10),(11,10)],fill=a)
            if t>1: d.point((8,6),fill=a)
            if t>2: d.point((2,4),fill=a); d.point((14,5),fill=a); d.point((13,2),fill=a)
        elif k=='bardo':
            d.ellipse([2,7,13,12],fill=p['m']); d.line([(3,12),(12,12)],fill=p['d']); [d.line([(10+i,8),(12+i,2+i)],fill=(a,(245,246,250),g['m'])[i]) for i in range(t)]
        else:
            d.polygon([(4,5),(11,5),(13,8),(13,13),(10,13),(10,10),(5,10),(5,13),(2,13),(2,8)],fill=p['m']); d.line([(4,5),(11,5)],fill=p['l']); d.line([(5,9),(10,9)],fill=a)
            horn=(235,226,200) if k=='guerreiro' else (150,108,66) if k=='arqueiro' else g['m'] if k in('paladino','vampiro') else p['d']
            if k!='assassino' or t>2:
                d.line([(3,7),(1,5),(1,5-t)],fill=horn); d.line([(12,7),(14,5),(14,5-t)],fill=horn)
            if t>2: d.line([(7,1),(8,4)],fill=a,width=2)
    def legs(d,p):
        d.rectangle([3,2,12,5],fill=p['m']); d.rectangle([3,5,6,14],fill=p['m']); d.rectangle([9,5,12,14],fill=p['d']); d.line([(3,2),(12,2)],fill=p['a'],width=1)
        if t>1: d.rectangle([4,8,5,10],fill=p['a'])
        if t>2: d.point((10,9),fill=p['a']); d.line([(2,4),(2,9)],fill=G['G']['m'])
    def extra(fn):
        def f(d,p):
            fn(d,p)
            if t>1: d.point((8,7),fill=p['a']); d.point((7,7),fill=p['a'])
            if t>2: [d.point(q,fill=p['a']) for q in((1,1),(2,1),(1,2),(14,13),(13,14),(14,14))]
        return f
    if slot=='capacete': return icon(head,pal)
    if slot=='calcas': return icon(legs,pal)
    if slot=='peitoral': return icon(extra(G['chest']),pal)
    if slot=='botas': return icon(extra(G['boots']),pal)
    ac=dict(pal,m=pal['a'],l=G['sh'](pal['a'],1.4),d=G['sh'](pal['a'],.6))
    fn={'guerreiro':G['axe'],'bruxo':G['staff'],'mago':G['staff'],'paladino':G['hammer'],'vampiro':lambda d,p:G['blade'](d,p,True),
        'bardo':G['lyre'],'arqueiro':G['bow'],'assassino':lambda d,p:G['blade'](d,p,True)}[k]
    base=ac if t==3 or k in('bruxo','mago','vampiro') else pal
    return icon(extra(fn),base)

def previa(G,pecas):
    cv=Image.new('RGBA',(48,56))
    body=[((-4,24),(8,8)),((-4,12),(8,12)),((-8,12),(4,12)),((4,12),(4,12)),((-4,0),(8,12))]
    d=ImageDraw.Draw(cv)
    for (x,y),(w,hh) in body: d.rectangle([24+x,52-y-hh,24+x+w-1,52-y-1],fill=(214,162,122,255))
    d.point((22,24),fill=(60,40,40)); d.point((25,24),fill=(60,40,40))
    cubes=[(q,tex) for bones,tex in pecas for cs in bones.values() for q in cs]
    for q,tex in sorted(cubes,key=lambda a:-(a[0]['o'][2]-a[0]['inf'])):
        r=q['uv']['north']; (a,b),(u,v)=r['uv'],r['uv_size']; im=tex.crop((a,b,a+u,b+v))
        i=q['inf']; im=im.resize((max(1,round(u+2*i*.6)),max(1,round(v+2*i*.6))),0)
        x=24+q['o'][0]+q['s'][0]/2; y=52-q['o'][1]-q['s'][1]/2
        layer=Image.new('RGBA',cv.size); layer.paste(im,(round(x-im.width/2),round(y-im.height/2)))
        if q['rot'] and q['rot'][2]: layer=layer.rotate(-q['rot'][2],0,center=(24+q['piv'][0],52-q['piv'][1]))
        cv.alpha_composite(layer)
    return cv

def gerar(G):
    R,B,save,h=G['R'],G['B'],G['save'],G['h']
    names=[]; atlas={}
    os.makedirs(R+'/textures/models/classes',exist_ok=True)
    sheet=Image.new('RGBA',(48*8,56*3),(38,34,52,255))
    mats={1:'minecraft:leather',2:'aetheria:mithril_ingot',3:'aetheria:adamantita_ingot'}
    for col,(k,(cls,mc,dc,acc,emb,stages,arma)) in enumerate(C.items()):
        m,dk,ac=h(mc),h(dc),h(acc)
        for t in (1,2,3):
            mt=m if t<3 else G['sh'](m,1.12)
            pal={'l':G['sh'](mt,1.35),'m':mt,'d':dk,'a':ac}; worn=[]
            for slot in list(SLOTS)+['arma']:
                iid=f'{k}_{t}_{slot}'
                nm=(f'{HEADNAME[k]} do {stages[t-1]}' if slot=='capacete' else f'{arma if slot=="arma" else PECA[slot]} do {stages[t-1]}')+f' ({cls})'
                names.append((iid,nm)); atlas[iid]={'textures':'textures/items/'+iid}
                icone(G,k,t,slot,pal).save(f'{R}/textures/items/{iid}.png')
                comps={'minecraft:icon':{'textures':{'default':iid}},'minecraft:display_name':{'value':nm},'minecraft:max_stack_size':1,
                       'minecraft:durability':{'max_durability':(400,1100,2200)[t-1]}}
                if slot=='arma':
                    comps.update({'minecraft:damage':{'value':(6,10,14)[t-1]},'minecraft:hand_equipped':True,'minecraft:enchantable':{'slot':'sword','value':14},'minecraft:interact_button':'action.interact.aetheria_cast'})
                else:
                    sl,ench,prot,layer,qtd=SLOTS[slot]
                    comps.update({'minecraft:wearable':{'slot':'slot.armor.'+sl,'protection':prot[t-1]},'minecraft:enchantable':{'slot':ench,'value':14}})
                    bones=modelo(k,t,slot,mt,dk,ac); tex,TS=empacotar(G,bones,iid,ac); tex.save(f'{R}/textures/models/classes/{iid}.png'); worn.append((bones,tex))
                    geo=[{'name':bn,'pivot':PIV[bn],'cubes':[{kk:vv for kk,vv in dict(origin=q['o'],size=q['s'],uv=q['uv'],inflate=q['inf'] or None,rotation=q['rot'],pivot=q['piv'] if q['rot'] else None).items() if vv is not None} for q in cs]} for bn,cs in bones.items()]
                    save(f'{R}/models/entity/classes/{iid}.geo.json',{'format_version':'1.16.0','minecraft:geometry':[{'description':{'identifier':'geometry.aetheria.'+iid,'texture_width':TS,'texture_height':TS,'visible_bounds_width':4,'visible_bounds_height':4,'visible_bounds_offset':[0,1.5,0]},'bones':geo}]})
                    save(f'{R}/attachables/{iid}.json',{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':'aetheria:'+iid,
                        'materials':{'default':'armor','enchanted':'armor_enchanted'},'textures':{'default':'textures/models/classes/'+iid,'enchanted':'textures/misc/enchanted_actor_glint'},
                        'geometry':{'default':'geometry.aetheria.'+iid},'scripts':{'parent_setup':f'variable.{layer}_layer_visible = 0.0;'},'render_controllers':['controller.render.armor']}}})
                save(f'{B}/items/{iid}.json',{'format_version':'1.21.40','minecraft:item':{'description':{'identifier':'aetheria:'+iid,'menu_category':{'category':'equipment'}},'components':comps}})
                qtd=2 if slot=='arma' else SLOTS[slot][4]
                base=[{'item':'minecraft:'+emb}]+([{'item':'minecraft:stick'}] if slot=='arma' else [])
                if t==1: ing=base+[{'item':mats[1]}]*qtd
                else: ing=[{'item':f'aetheria:{k}_{t-1}_{slot}'},{'item':'minecraft:'+emb}]+[{'item':mats[t]}]*qtd
                save(f'{B}/recipes/{iid}_recipe.json',{'format_version':'1.21.40','minecraft:recipe_shapeless':{'description':{'identifier':f'aetheria:{iid}_recipe'},'tags':['crafting_table'],'ingredients':ing,'unlock':[{'item':ing[0]['item']}],'result':{'item':'aetheria:'+iid,'count':1}}})
            im=previa(G,worn); sheet.alpha_composite(im,(48*col,56*(t-1)))
            os.makedirs('tools/previas',exist_ok=True); im.resize((192,224),0).save(f'tools/previas/set_{k}_{t}.png')
    sheet.resize((48*8*4,56*3*4),0).save('tools/previas/conjuntos.png')
    f=R+'/textures/item_texture.json'; d=json.load(open(f)); d['texture_data'].update(atlas); save(f,d)
    for lg in ('pt_BR','en_US'):
        with open(f'{R}/texts/{lg}.lang','a',encoding='utf-8') as o: o.write(''.join(f'item.aetheria:{i}.name={n}\n' for i,n in names))
