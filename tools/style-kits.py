"""Build original editable style kits and three-page visual references.

python3 tools/style-kits.py <scratch-dir> [style suffix ...]
The scratch directory keeps the editable series and all render plans.
Only the group atlas, its index and two PNGs go into the style bundle.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import subprocess

ROOT = Path(__file__).resolve().parent.parent
CLI = Path(os.environ.get('DRAWBUDDY_TEST_CLI', ROOT.parent / 'draw-cli-compat/draw.mjs'))
CLEAR = 'transparent'
WHITE = '#ffffff'

# Illustration palette for these examples, never a constraint on model output.
# Each row has text, caption, rule, three inks and three paper colors.
COLORS = {
    'apple': 'f9fafc b7bac6 383841 bfc7dc d2b9ff bfc7dc 18181d 2c1f43 18181d',
    'blueprint': 'ffffff b8e5ff 376391 98f4ff ffd777 98f4ff 103969 103969 103969',
    'clean': '1e293b 475569 dce4ed 475569 1d4ed8 475569 f8fafc eff6ff f8fafc',
    'dark': 'eaf5ff b2cbe8 27415e 55d9ff c5a3ff 52efc3 101f36 101f36 101f36',
    'doodle': '322947 574e62 e7dfcb 1266b2 ad316e 057667 fffef9 fffef9 fffef9',
    'outline': '172a43 38516b d1dae4 2665cc 8846c6 008472 ffffff ffffff ffffff',
    'pastel': '493f58 5d5369 e8dbda 91364b 654299 236650 ffdee4 e6deff c9f2e2',
    'pixel': '242147 4f4973 9486ab 242147 242147 242147 88dfff f598ac 85e0ad',
    'sticky': '292738 4f4a56 dbd9ca 343044 343044 343044 ffed8f b3ddff bff0b6',
}
ROLES = [('browser','浏览器',0), ('phone','手机',0), ('gateway','网关',1),
         ('service','服务',1), ('cache','缓存',2), ('queue','消息队列',2),
         ('database','数据库',2), ('replica','存储副本',2)]

def write(file, doc):
    file.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')

def db(*args):
    subprocess.run(['node', CLI, *args], check=True, stdout=subprocess.DEVNULL)

class Scene:
    def __init__(self, key):
        self.key = key
        self.rng = random.Random('drawbuddy/'+key)
        self.spec = json.loads((ROOT/'cloud'/('style-'+key)/'references/style.json').read_text())
        self.bg = self.spec['background']
        self.ink,self.muted,self.rule,*colors = ['#'+x for x in COLORS[key].split()]
        self.colors,self.paper = colors[:3],colors[3:]
        self.font = self.spec.get('fontFamily',2)
        self.rough = self.spec.get('roughness',0)
        self.elements = []
        self.group = self.frame = None
        self.offset = 0

    def save(self, file):
        write(file,dict(type='excalidraw',version=2,source='DrawBuddy',elements=self.elements,
                        appState=dict(viewBackgroundColor=self.bg),files={}))

    def add(self, typ, x,y,w,h, color, fill=CLEAR, width=2, **kw):
        e = dict(id=f'{self.key}-{len(self.elements)+1}', type=typ, x=x,y=y+self.offset,
                 width=w,height=h,angle=0,strokeColor=color,backgroundColor=fill,
                 strokeWidth=width,roughness=self.rough,fillStyle='solid',strokeStyle='solid',
                 opacity=100,roundness=None,groupIds=[self.group] if self.group else [],
                 frameId=self.frame,seed=self.rng.randrange(1,2**30),version=1,
                 versionNonce=self.rng.randrange(1,2**30),isDeleted=False,updated=1,
                 boundElements=[],link=None,locked=False)
        if self.group:
            e['customData']={'drawbuddyPart':True,'styleKit':self.key,'role':self.role}
        e.update(kw)
        self.elements.append(e)
        return e

    def rect(self,x,y,w,h,c,b=CLEAR,r=0,lw=2,**kw):
        return self.add('rectangle',x,y,w,h,c,b,lw,
                        roundness={'type':3,'value':r} if r else None,**kw)

    def dot(self,x,y,r,c,b=CLEAR,lw=2):
        return self.add('ellipse',x-r,y-r,2*r,2*r,c,b,lw)

    def path(self,pts,c,lw=2,arrow=False,dash=False,**kw):
        x,y=pts[0]
        xs,ys=zip(*pts)
        return self.add('arrow' if arrow else 'line',x,y,max(xs)-min(xs),max(ys)-min(ys),c,width=lw,
                        strokeStyle='dashed' if dash else 'solid',points=[[u-x,v-y] for u,v in pts],
                        startBinding=None,endBinding=None,startArrowhead=None,
                        endArrowhead='arrow' if arrow else None,lastCommittedPoint=None,**kw)

    def text(self,x,y,s,size,c=None,center=False):
        # Give Chinese text a little extra width for hand-drawn fonts.
        width=sum(1.04 if ord(v)>127 else .65 for v in s)*size+6
        self.add('text',x-width/2 if center else x,y,width,size*1.3,c or self.ink,
                 roughness=0,text=s,originalText=s,fontSize=size,fontFamily=self.font,
                 lineHeight=1.3,textAlign='center' if center else 'left',verticalAlign='top',
                 autoResize=True,containerId=None)

    def mark(self,x,y,role,tone):
        """One separable object. Labels and relationships never enter the group."""
        k=self.key
        self.group=f'{k}-{role}'
        self.role=role
        c,b=self.colors[tone],self.paper[tone]
        bare=k in ('outline','blueprint','doodle')
        if bare: b=CLEAR
        pixel=k=='pixel'
        radius=0 if k in ('pixel','blueprint','sticky') else 9
        lw=4 if pixel else 1.7 if k in ('blueprint','apple') else 2.5
        line=c
        tile=k in ('sticky','pastel','doodle','apple','dark','pixel')
        if tile:
            x0,y0=x-80,y-76
            if pixel or k=='sticky':
                self.rect(x0+7,y0+7,160,152,CLEAR,'#d5d1c8' if k=='sticky' else c,radius,roughness=0)
            rim=CLEAR if k in ('sticky','pastel') else self.rule if k=='apple' else c
            self.rect(x0,y0,160,152,rim,b,26 if k in ('apple','pastel') else radius,lw,roughness=1 if k=='doodle' else 0)
            if k=='sticky':
                self.dot(x,y0+9,7,'#8e3131','#f57569')
            elif k=='doodle':
                self.rect(x-29,y0-6,58,17,CLEAR,'#ffe896',angle=-.08,roughness=0)
            elif k=='dark':
                self.path([(x0+16,y0+11),(x0+44,y0+11)],c,3)
        scale=.87 if tile else 1.08
        if pixel: scale=1
        stroke=4 if pixel else 3 if tile else lw
        inner=CLEAR if tile else b
        def xy(u,v):return x+u*scale,y+v*scale
        def box(u,v,w,h,bg=inner,r=radius):
            self.rect(*xy(u,v),w*scale,h*scale,line,bg,r,stroke)
        def seg(*pts):
            self.path([xy(*pt) for pt in pts],line,stroke)
        def spot(u,v,r=4,solid=True):
            if pixel:
                self.rect(*xy(u-r,v-r),r*2,r*2,line,line if solid else CLEAR,0,2)
            else:self.dot(*xy(u,v),r*scale,line,line if solid and k!='outline' else CLEAR,2)
        if role=='browser':
            box(-64,-48,128,96)
            seg((-64,-24),(64,-24))
            for u in (-48,-32,-16):spot(u,-36,2.5)
            if pixel:
                for d in (-1,1):
                    seg((24*d,-4),(24*d,4),(32*d,4),(32*d,20),(24*d,20),(24*d,28))
                seg((8,-4),(8,4),(0,4),(0,20),(-8,20),(-8,28))
            else:
                seg((-24,0),(-36,12),(-24,24))
                seg((24,0),(36,12),(24,24))
                seg((6,-4),(-6,28))
        elif role=='phone':
            box(-33,-60,66,120,r=radius+3 if radius else 0)
            seg((-11,-48),(11,-48))
            seg((-12,47),(12,47))
            box(-20,-26,40,30,r=3 if radius else 0)
            if pixel:seg((-16,-24),(-16,-16),(-8,-16),(-8,-8),(8,-8),(8,-16),(16,-16),(16,-24))
            else:seg((-20,-24),(0,-9),(20,-24))
        elif role=='gateway':
            box(-59,-52,118,104)
            seg((-39,0),(-8,0))
            for v in (-29,29):
                if pixel:seg((-8,0),(-8,v),(35,v))
                else:seg((-8,0),(22,v),(35,v))
            for u,v in [(-39,0),(35,-29),(35,29)]:spot(u,v,6)
        elif role=='service':
            for v in (-46,6):
                box(-61,v,122,40)
                spot(-43,v+20)
                seg((-23,v+20),(12,v+20))
                for u in (35,44):seg((u,v+13),(u,v+27))
        elif role=='queue':
            seg((-67,-35),(67,-35))
            seg((-67,35),(67,35))
            for u in (-42,0,42):
                box(u-15,-21,30,42,r=3 if radius else 0)
                seg((u-6,-8),(u+6,-8))
                seg((u-6,3),(u+3,3))
        elif role=='cache':
            if pixel:
                for v in (-40,-8,24):box(-56,v,112,18)
            else:
                seg((-61,-24),(0,-51),(61,-24),(0,3),(-61,-24))
                for v in (1,26):seg((-61,v),(0,v+27),(61,v))
        elif role in ('database','replica'):
            if role=='replica':
                if pixel:
                    box(-60,-48,78,86)
                    box(-20,-20,80,76,b)
                    for v in (5,30):seg((-8,v),(47,v))
                else:
                    seg((-21,48),(-52,40),(-52,-40))
                    self.add('ellipse',*xy(-52,-54),74*scale,27*scale,line,inner,stroke)
                    seg((22,-40),(22,-34))
            if not pixel:
                dx,dy,w,h=(16,15,38,34) if role=='replica' else (0,0,48,43)
                self.add('ellipse',*xy(dx-w,dy-h-14),2*w*scale,28*scale,line,inner,stroke)
                seg((dx-w,dy-h),(dx-w,dy+h))
                seg((dx+w,dy-h),(dx+w,dy+h))
                for v in (dy,dy+h):
                    seg(*[(dx+w*u,v+14*t) for u,t in [(-1,0),(-.88,.48),(-.6,.82),(0,1),(.6,.82),(.88,.48),(1,0)]])
            elif role=='database':
                for v in (-48,-16,16):
                    box(-48,v,96,32)
                    seg((-32,v+16),(-16,v+16))
        self.group=None

    def atlas(self,title):
        self.rect(0,0,1240,752,CLEAR,self.bg,locked=True,roughness=0)
        self.text(56,38,title,36)
        self.text(1000,50,'可编辑组件',22,self.muted)
        self.path([(56,114),(1184,114)],self.rule,1,roughness=0)
        idx={}
        for i,(role,label,tone) in enumerate(ROLES):
            x,y=184+i%4*290,246+i//4*296
            self.mark(x,y,role,tone)
            self.text(x,y+102,label,25,self.ink,True)
            idx[label]=f'{self.key}-{role}'
        return idx

    def series(self, index):
        plan=[]
        k=self.key
        tint=self.colors[1]
        if k in ('apple','blueprint','dark'):
            tint=self.colors[0]
        split=k in ('outline','doodle','pastel','sticky')
        center=k in ('apple','dark')
        pages=[
            ('多端接入','不同终端共用一个入口','浏览器和手机通过网关提交任务。'),
            ('异步处理','消息排队，任务异步执行','接收服务把任务放入队列，处理服务取出后执行。'),
            ('查询结果','凭任务编号查询进度','服务查出任务状态，再返回给手机。')
        ]
        for i,(title,headline,desc) in enumerate(pages):
            self.offset=i*810
            frame=self.add('frame',0,0,1280,720,CLEAR,roughness=0,name=f'{i+1:02}  {title}')
            self.frame=frame['id']
            self.rect(0,0,1280,720,CLEAR,self.bg,roughness=0,locked=True)
            if k=='blueprint':
                self.rect(20,20,1240,680,self.rule,roughness=0,locked=True)
                for x in range(60,1240,40):
                    for y,d in [(20,1),(700,-1)]:
                        self.path([(x,y),(x,y+d*(14 if x%200==60 else 7))],self.rule,1,locked=True)
                for x in (42,1238):
                    for y in (42,678):
                        self.path([(x-9,y),(x+9,y)],self.colors[0],1,locked=True)
                        self.path([(x,y-9),(x,y+9)],self.colors[0],1,locked=True)
            if split:
                x1,x2,x3,mid,space,size=550,854,1150,345,157,124
                self.text(62,78,f'0{i+1}   /   异步任务',24,tint)
                self.text(60,226,title,57)
                if k=='doodle':
                    self.path([(64,309),(226,308)],'#ffd581',9)
                else:
                    self.path([(64,313),(191,313)],tint,3)
                self.text(62,357,headline,28,tint)
                lines=[['浏览器和手机通过网关，','把任务交给接收服务。'],
                       ['接收服务把任务放进队列，','处理服务按需取出执行。'],
                       ['手机带着任务编号查询，','服务读库后返回任务状态。']][i]
                for j,s in enumerate(lines):self.text(63,438+j*39,s,24,self.muted)
            else:
                x1,x2,x3,mid,space,size=214,640,1066,406,120,135
                if center:
                    self.text(640,42,f'异步任务     /     0{i+1}',22,tint,True)
                    self.text(640,84,headline,57 if k=='apple' else 50,self.ink,True)
                    self.text(640,623,desc,28,self.muted,True)
                else:
                    self.text(66,55,headline,42)
                    self.text(68,127,desc,25,self.muted)
                    self.text(1000,64,f'异步任务   /   0{i+1}',22,tint)
                    if k in ('blueprint','clean','pixel'):
                        self.path([(66,187),(1214,187)],self.rule,1)
                    if k=='pixel':
                        for j,col in enumerate(self.paper):
                            self.rect(1000+40*j,120,24,16,self.ink,col,0,3)
                    if k=='clean':
                        self.path([(66,643),(1214,643)],self.rule,1)
            def place(label,name,x,y,sz=size):
                plan.append(dict(group=index[label],x=x,y=self.offset+y,size=sz,frameId=self.frame))
                # A transparent hit area lets connectors follow an entire symbol,
                # including icons made solely of lines. The atlas stays label-free.
                outer=f'node-{len(plan)}'
                self.rect(x-sz/2,y-sz/2,sz,sz,CLEAR,roughness=0,
                          groupIds=[outer],customData={'anchor':len(plan)})
                self.text(x,y+sz/2+15,name,25,self.ink,True)
                self.elements[-1]['groupIds']=[outer]
            def link(a,b,label,reverse=False,offset=0,pivot=False):
                x,y=a;u,v=b
                margin=size/2+16
                start=(x+margin, y+offset)
                end=(u-margin, v+offset)
                pts=[start,end]
                if pivot:
                    elbow=(x+u)/2+(22 if split else 38)
                    pts=[start,(elbow,start[1]),(elbow,end[1]),end]
                col=self.colors[2] if reverse else tint
                self.path(pts[::-1] if reverse else pts,col,3 if k=='dark' else 2,
                          arrow=True,dash=reverse,roughness=min(self.rough,1),elbowed=False)
                tx=(x+u)/2-22 if pivot else (x+u)/2
                self.text(tx,y+offset+(10 if reverse else -43),label,21 if split else 23,col,True)
            left,core,right=(x1,mid),(x2,mid),(x3,mid)
            if i==0:
                for delta,role in [(-space,'浏览器'),(space,'手机')]:
                    place(role,role,x1,mid+delta,110)
                    link((x1,mid+delta),(x2,mid+delta*.21),'提交',pivot=True)
                place('网关','网关',*core)
                place('服务','接收服务',*right)
                link(core,right,'转发')
            elif i==1:
                place('服务','接收服务',*left)
                place('消息队列','消息队列',*core)
                place('服务','处理服务',*right)
                link(left,core,'入队')
                link(core,right,'投递')
            else:
                place('手机','手机',*left)
                place('服务','查询服务',*core)
                place('数据库','数据库',*right)
                for a,b,req,res in [(left,core,'查进度','返回'),(core,right,'读库','状态')]:
                    link(a,b,req,offset=-30)
                    link(a,b,res,True,offset=30)
            self.frame=None
        return plan

def bind_cards(file):
    """Bind to the icon at each end in this page, never to a region or decoration."""
    scene=json.loads(file.read_text())
    anchors=[]
    groups={}
    for e in scene['elements']:
        extra=e.get('customData',{})
        if extra.get('anchor'):
            anchors.append(e)
        if extra.get('drawbuddyPart'):
            groups.setdefault(e['groupIds'][-1],[]).append(e)
    assert len(anchors)==len(groups)
    for anchor,parts in zip(anchors,groups.values()):
        for part in parts:
            assert part['frameId']==anchor['frameId']
            part['groupIds'].extend(anchor['groupIds'])
    for e in scene['elements']:
        if e['type']!='arrow':continue
        candidates=[a for a in anchors if a['frameId']==e['frameId']]
        for side,(dx,dy) in [('start',e['points'][0]),('end',e['points'][-1])]:
            x,y=e['x']+dx,e['y']+dy
            a=min(candidates,key=lambda t:(x-t['x']-t['width']/2)**2+(y-t['y']-t['height']/2)**2)
            u=0 if x<a['x'] else 1
            v=(y-a['y'])/a['height']
            gap=abs(x-a['x']-u*a['width'])
            assert 0<v<1 and gap<40
            e[side+'Binding']=dict(elementId=a['id'],fixedPoint=[u,v],mode='orbit',focus=0,gap=gap)
            a['boundElements'].append(dict(type='arrow',id=e['id']))
        assert e['startBinding']['elementId']!=e['endBinding']['elementId']
    write(file,scene)

def build(item,scratch):
    k=item['name'].removeprefix('style-')
    dest=ROOT/'assets/kits'/k
    dest.mkdir(parents=True,exist_ok=True)
    temp=scratch/k
    temp.mkdir(parents=True,exist_ok=True)
    title=item['description'].split('，')[0]
    atlas=Scene(k)
    index=atlas.atlas(title)
    write(dest/'components.json',index)
    atlas.save(dest/'source.excalidraw')
    board=Scene(k)
    write(temp/'plan.json',board.series(index))
    board.save(temp/'base.excalidraw')
    scene=temp/'cards.excalidraw'
    scene.unlink(missing_ok=True)
    db('parts','place',dest/'source.excalidraw',temp/'plan.json',scene,temp/'base.excalidraw')
    bind_cards(scene)
    db('render',dest/'source.excalidraw','--out',dest/'components.png')
    db('render',scene,'--out',dest/'cards.png')
    print(k,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scratch',type=Path)
    ap.add_argument('keys',nargs='*',help='optional subset of the available kits')
    args=ap.parse_args()
    if set(args.keys)-COLORS.keys():ap.error('Unknown kit name')
    catalog=json.loads((ROOT/'references/catalog.json').read_text())
    items={item['name'][6:]:item for item in catalog if item['name'].startswith('style-')}
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda k:build(items[k],args.scratch),args.keys or COLORS.keys()))
