"""Editable black-ink objects and a single comparison scene. Leave the original card reference intact."""
import math
from pathlib import Path
from runpy import run_path
import sys

kit = run_path(str(Path(__file__).with_name('style-kits.py')))
ROOT,Scene,db,write,CLEAR = (kit[k] for k in ['ROOT','Scene','db','write','CLEAR'])
KEY='minimal-sketch'
kit['COLORS'][KEY]='101114 65717c d2d6dc 0b826d 30363c 111111 ffffff ffffff ffffff'
INK='#121416'
GREEN='#0f9979'
GREY='#d6dbe0'
NAMES=['数据库','分布式锁','断路器','消息队列','浏览器','手机','服务器','缓存','Agent','模型芯片','工具箱','文档']

def icon(s,name,x,y):
    s.group='ink-'+str(NAMES.index(name)+1)
    s.role=name
    def line(*ps,c=INK):
        return s.path([(x+a,y+b) for a,b in ps],c,1)
    def box(a,b,w,h,fill=CLEAR):
        return s.rect(x+a,y+b,w,h,INK,fill,0,1)
    def ring(a,b,r,fill=CLEAR):
        return s.dot(x+a,y+b,r,INK,fill,1)
    def arc(a,b,rx,ry,sign):
        pts=[(a+rx*math.cos(t*math.pi/16),b+sign*ry*math.sin(t*math.pi/16)) for t in range(17)]
        line(*pts)
    if name=='数据库':
        s.add('ellipse',x-58,y-67,116,44,INK,width=1)
        for a in (-58,58):line((a,-45),(a,45))
        arc(0,45,58,22,1)
    elif name=='分布式锁':
        arc(0,-25,35,44,-1)
        for a in (-35,35):line((a,-25),(a,-8))
        box(-54,-8,108,74)
        ring(0,19,8,INK)
        line((0,25),(0,44))
    elif name=='断路器':
        line((-82,20),(-44,20));line((44,20),(82,20))
        line((-36,14),(28,-34))
        for a in (-38,38):ring(a,20,6)
    elif name=='消息队列':
        for b in (-40,40):line((-88,b),(88,b))
        for a in [-63,-17,29]:box(a,-22,34,44,GREY if a==29 else CLEAR)
    elif name=='浏览器':
        box(-82,-60,164,120);line((-82,-31),(82,-31))
        for a in [-68,-54,-40]:ring(a,-45,3)
        line((-20,2),(-36,15),(-20,28));line((20,2),(36,15),(20,28))
        line((7,-6),(-7,36))
    elif name=='手机':
        box(-38,-72,76,144);line((-38,-50),(38,-50));line((-38,48),(38,48))
        ring(0,60,5);line((-10,-61),(10,-61))
    elif name=='服务器':
        for b in [-56,-15,26]:
            box(-66,b,132,30)
            ring(-49,b+15,4,GREEN)
            line((24,b+15),(52,b+15))
    elif name=='缓存':
        for b in [29,0,-29]:
            line((-76,b),(0,b-29),(76,b),(0,b+29),(-76,b))
    elif name=='Agent':
        box(-68,-40,136,96);line((0,-40),(0,-62));ring(0,-70,8,GREEN)
        for a in [-29,29]:ring(a,0,7,INK)
        line((-15,29),(15,29))
        for a in [-68,68]:line((a,-9),(a*1.18,-9),(a*1.18,21),(a,21))
    elif name=='模型芯片':
        box(-54,-54,108,108)
        for v in [-32,0,32]:
            for t in [-1,1]:
                line((v,t*54),(v,t*70));line((t*54,v),(t*70,v))
        for a,b in [(-26,-22),(-26,22),(26,0)]:
            ring(a,b,6)
            if a<0:line((a+6,b),(20,0))
    elif name=='工具箱':
        box(-75,-32,150,92)
        line((-30,-32),(-30,-56),(30,-56),(30,-32))
        line((-75,1),(-12,1));line((12,1),(75,1));box(-12,-10,24,24,GREY)
    elif name=='文档':
        line((-48,-65),(16,-65),(48,-33),(48,65),(-48,65),(-48,-65))
        line((16,-65),(16,-33),(48,-33))
        for b in [-10,12,34]:line((-30,b),(28 if b<34 else 4,b))
    s.group=None

def atlas(dest):
    s=Scene(KEY)
    s.text(45,16,'极简手绘风',34)
    s.text(965,25,'可编辑组件',22,s.muted)
    s.path([(45,89),(1130,89)],s.rule,1)
    idx={}
    for i,name in enumerate(NAMES):
        x,y=165+285*(i%4),195+236*(i//4)
        icon(s,name,x,y)
        idx[name]=s.elements[-1]['groupIds'][0]
        s.text(x,y+87,name,24,center=True)
    write(dest/'components.json',idx)
    s.save(dest/'source.excalidraw')
    db('render',dest/'source.excalidraw','--out',dest/'components.png')

def example(dest,scratch):
    s=Scene(KEY)
    s.rect(0,0,1440,814,CLEAR,'#ffffff',lw=1,locked=True,roughness=0)
    s.text(720,32,'AI Agent 服务架构',48,center=True)
    nodes=[]
    for i,(x,y,obj,title) in enumerate([(178,268,'浏览器','接入层'),(720,268,'Agent','Agent 编排层'),(1262,268,'模型芯片','模型服务'),(720,627,'工具箱','工具层')]):
        start=len(s.elements)
        icon(s,obj,x,y)
        parts=s.elements[start:]
        node='node-'+str(i)
        for e in parts:e['groupIds'].append(node)
        a=s.rect(x-88,y-80,176,160,CLEAR,lw=1,groupIds=[node])
        nodes.append(a)
        s.text(x,y-137 if i==1 else y+94,title,30,center=True)
        s.elements[-1]['groupIds']=[node]
    def edge(i,j,start,end,label,back=False):
        x,y=start;u,v=end
        col=GREEN if back else INK
        e=s.path([start,end],col,1,arrow=True,dash=back)
        for k,node,px,py in [('startBinding',nodes[i],x,y),('endBinding',nodes[j],u,v)]:
            a=max(0,min(1,(px-node['x'])/node['width']))
            b=max(0,min(1,(py-node['y'])/node['height']))
            f=2*b-1 if a==1 else 1-2*b if a==0 else 1-2*a if b==1 else 2*a-1
            e[k]=dict(elementId=node['id'],mode='orbit',fixedPoint=[a,b],gap=6,focus=f)
            node['boundElements'].append(dict(type='arrow',id=e['id']))
        s.text((x+u)/2,(y+v)/2-15,label,23,col,True)
        t=s.elements[-1]
        t.update(containerId=e['id'],verticalAlign='middle')
        e['boundElements'].append(dict(type='text',id=t['id']))
    edge(0,1,(272,231),(626,231),'提交任务')
    edge(1,0,(626,305),(272,305),'返回结果',True)
    edge(1,2,(814,231),(1168,231),'推理请求')
    edge(2,1,(1168,305),(814,305),'文本或指令',True)
    edge(1,3,(652,354),(652,541),'调用工具')
    edge(3,1,(788,541),(788,354),'执行结果',True)
    scene=scratch/'agent.excalidraw'
    s.save(scene)
    db('check',scene)
    db('render',scene,'--out',dest)

if __name__=='__main__':
    scratch=Path(sys.argv[1])
    scratch.mkdir(exist_ok=True,parents=True)
    atlas(ROOT/'assets/kits'/KEY)
    example(ROOT/'assets/styles/minimal-sketch.png',scratch)
