"""Render native showcase scenes with the same CLI used to draw user diagrams."""
from pathlib import Path
from runpy import run_path
import math
import sys
from concurrent.futures import ThreadPoolExecutor

kit = run_path(str(Path(__file__).with_name('style-kits.py')))
Scene, db, C = kit['Scene'],kit['db'],kit['CLEAR']
W='#ffffff'

class Art(Scene):
    def __init__(self,key):
        super().__init__(key)
        self.g=[]
        self.rect(0,0,1440,810,C,self.bg,locked=True,roughness=0)

    def add(self,*a,**kw):
        kw.setdefault('groupIds',self.g[:])
        return super().add(*a,**kw)

    def group_as(self,*names):
        self.g=[self.key+'-'+n for n in names]

    def box(self,x,y,w,h,b,r=0,c=C,lw=1,**kw):
        return self.rect(x,y,w,h,c,b,r,lw,**kw)

    def circ(self,x,y,r,b,c=C,lw=1,**kw):
        return self.add('ellipse',x-r,y-r,2*r,2*r,c,b,lw,**kw)

    def line(self,pts,c,lw=3,**kwargs):
        return self.path(pts,c,lw,**kwargs)

    def txt(self,x,y,s,size,c=None,align='center',font=None,**kw):
        self.text(x,y,s,size,c,align=='center')
        e=self.elements[-1]
        if align=='right':
            e.update(textAlign='right',x=x-e['width'])
        if font:e['fontFamily']=font
        e.update(kw)
        return e

    def anchor(self,x,y,w,h):
        return self.box(x,y,w,h,C,roughness=0)

    def link(self,a,b,c,offset=0,dash=False,width=3,elbow=None,gap=12):
        # Horizontal ports attach to the actual icon or its grouped hit area.
        right=a['x']<b['x']
        x=a['x']+(a['width']+gap if right else -gap)
        X=b['x']+(-gap if right else b['width']+gap)
        y=a['y']+a['height']/2+offset
        Y=b['y']+b['height']/2+offset
        pts=[(x,y)]+([(elbow,y),(elbow,Y)] if elbow is not None else [])+[(X,Y)]
        e=self.path(pts,c,width,arrow=True,dash=dash,roughness=min(1,self.rough))
        for end,node,u,v in [('start',a,int(right),y),('end',b,int(not right),Y)]:
            t=(v-node['y'])/node['height']
            e[end+'Binding']=dict(elementId=node['id'],fixedPoint=[u,t],mode='orbit',gap=gap,
                                  focus=(2*t-1)*(1 if u else -1))
            node['boundElements'].append(dict(type='arrow',id=e['id']))
        return e

    def label(self,e,s,size):
        x,y=e['points'][-1]
        l=self.txt(e['x']+x/2,e['y']+y/2-size*.65,s,size,e['strokeColor'],containerId=e['id'],verticalAlign='middle')
        e['boundElements'].append(dict(type='text',id=l['id']))

def sprite(s,rows,x,y,px,palette):
    # One editable rectangle per horizontal run, with a tiny bleed to avoid seams.
    for j,row in enumerate(rows):
        k=0
        while k<len(row):
            z=k+1
            while z<len(row) and row[z]==row[k]:z+=1
            if row[k]!='.':s.box(x+k*px,y+j*px,(z-k)*px+.24,px+.24,palette[row[k]])
            k=z

def pixel(s):
    ink='#252248'
    p=dict(K=ink,S='#6f62bd',M='#b3abff',W=W,A='#4fceef',B='#1685cd',P='#fc6178',Y='#ffb64b',G='#56d8a0')
    s.txt(76,60,'游戏存档，换台设备接着玩',54,ink,'left')
    s.txt(80,147,'CLOUD SAVE',27,'#635aa3','left',3)
    heart=['.KK.KK.','KPPKPPK','KWPPPPK','KPPPPPK','.KPPPK.','..KPK..','...K...']
    for i in range(3):
        s.group_as('heart'+str(i))
        sprite(s,heart,1130+i*81,80,9,p)
    console=[
      '..KKKKKKKKKKKKKKKK..','.KMMMMMMMMMMMMMMMMK.','KMWMMMMMMMMMMMMMMMSK','KMKKKKKKKKKKKKKKKMSK',
      'KMKAAAAAAWWAAAAAKMSK','KMKAAAWWWWWWAAAAKMSK','KMKAAAAAAAAAAAAAKMSK','KMKAAAAYYYAAAAAAKMSK',
      'KMKAAAYYYYYAAPAAKMSK','KMKAAYYYYYYYPPP AKMSK'.replace(' ',''),'KMKGGGGGGGGGGGGGKMSK','KMKKKKKKKKKKKKKKKMSK',
      'KMMMMMMMMMMMMMMMMMSK','KMMMKMMMMMMMMMMKKMSK','KMMKKKMMMMMMKKMPPMSK','KMMMKMMMMMMMPPMMMMSK',
      'KMMMMMMMMMMMMMMMMMSK','KSSSSSSSSSSSSSSSSSSK','.KKKKKKKKKKKKKKKKKK.']
    cloud=['........KKKKKK........','......KKWWWWWWKK......','.....KWWWWWWWWWWK.....','....KWWWWWWWWWWWWK....',
      '..KKWWWWWWWWWWWWWWKK..','.KWWWWWWWKKKKWWWWWWWK.','KWWWWWWWWKGGKWWWWWWWAK','KWWWWWWKKKGGKKKWWWWWAK',
      'KWWWWWWKGGGGGGKWWWWWAK','KWWWWWWKKGGGGKKWWWWWAK','KWWWWWWWKKGGKKWWWWWWAK','.KAAWWWWWKKKKWWWWWAAK.',
      '..KKAAAAAAAAAAAAAAKK..','....KKKKKKKKKKKKKK....']
    phone=['.KKKKKKKKKKKK.','KBBBBBBBBBBBBK','KAKKKKKKKKKKAK','KAKWWWWWWWWKAK','KAKWWWWWWWWKAK',
      'KAKWWWWWWWWKAK','KAKWWWWWWGGKAK','KAKWWWWWGGWKAK','KAKGGWWGGWWKAK','KAKWGGGGWWWKAK',
      'KAKWWGGWWWWKAK','KAKWWWWWWWWKAK','KAKWWWWWWWWKAK','KAKWWWWWWWWKAK','KAKKKKKKKKKKAK',
      'KAAAAAKKAAAAAK','KBBBBBBBBBBBBK','.KKKKKKKKKKKK.']
    nodes=[]
    for i,(cx,grid,name,sub) in enumerate([(222,console,'掌机存档','保存游戏进度'),(720,cloud,'云端备份','保留最新版本'),(1218,phone,'手机继续','读取同一份存档')]):
        s.group_as('icon'+str(i),'node'+str(i))
        w=max(map(len,grid))*13;h=len(grid)*13
        sprite(s,grid,cx-w/2,402-h/2,13,p)
        nodes.append(s.anchor(cx-w/2,402-h/2,w,h))
        s.group_as('node'+str(i))
        s.txt(cx,592,name,37,ink)
        s.txt(cx,657,sub,25,'#605979')
    s.group_as()
    for i,t in enumerate(['上传','下载']):
        e=s.link(nodes[i],nodes[i+1],ink,width=4,gap=22)
        e['endArrowhead']='triangle'
        s.label(e,t,25)
    for x,y in [(392,284),(1005,492),(881,225),(118,224)]:
        s.group_as('spark'+str(x))
        sprite(s,['..K..','..K..','KKYKK','..K..','..K..'],x,y,7,p)

def apple(s):
    s.txt(720,71,'语音转写',27,'#c8bef8')
    s.txt(720,126,'说完，就有了初稿。',70,W)
    s.group_as('voice')
    def shade(i):
        stops=[(106,166,255),(127,105,255),(211,142,255),(255,191,221),(215,169,255),(127,131,255)]
        u=i/92*(len(stops)-1);k=min(int(u),len(stops)-2)
        return '#'+''.join('%02x'%round(a+(b-a)*(u-k)) for a,b in zip(stops[k],stops[k+1]))
    for i in range(93):
        h=sum(a*math.exp(-((i-m)/w)**2) for m,a,w in [(14,56,5),(25,104,5),(39,164,7),(51,110,4),(62,77,6),(79,38,4)])
        h=5+h*(.56+.44*abs(math.sin(i*.76)))
        s.box(720+(i-46)*11-3.5,433-h,7,h*2,shade(i),4)
    s.group_as()
    s.txt(720,661,'录下语音，自动转成可以编辑的文字。',31,'#c9c9d5')

def outline(s):
    blue,green,red,violet='#0961dc','#00805d','#ed5030','#8933cb'
    s.txt(73,54,'缓存命中，省去哪一步？',55,s.ink,'left')
    s.line([(74,144),(235,139),(305,142)],blue,5)
    nodes=[]
    for i,(x,c,title) in enumerate([(206,blue,'应用服务'),(710,violet,'缓存'),(1222,green,'数据库')]):
        s.group_as('role'+str(i))
        a=s.box(x-139,327,278,164,C,24,c,4,roughness=2)
        nodes.append(a)
        s.txt(x,383,title,40,c)
        # Open marks at two corners keep the double pass visible at thumbnail size.
        s.line([(x-134,464),(x-134,357),(x-127,334),(x-25,332)],c,2.3,roughness=2,roundness={'type':2})
        s.line([(x+133,346),(x+133,461),(x+124,484),(x+6,485)],c,2.3,roughness=2,roundness={'type':2})
    s.group_as()
    s.label(s.link(nodes[0],nodes[1],blue,-43,width=3),'查 key',26)
    s.label(s.link(nodes[1],nodes[0],violet,43,dash=True,width=3),'返回值',26)
    s.txt(710,222,'命中！',40,violet)
    for n in [-1,0,1]:
        s.line([(710+28*n,307-9*(n==0)),(710+42*n,289-14*(n==0))],violet,3)
    s.group_as('skipped')
    s.line([(893,409),(945,409)],'#8591a3',2,dash=True)
    s.line([(991,409),(1043,409)],'#8591a3',2,dash=True)
    s.line([(944,380),(992,437)],red,5);s.line([(993,382),(944,436)],red,5)
    s.txt(968,316,'跳过查询',25,red)
    s.group_as()
    s.txt(720,625,'缓存里已有需要的值，这次就不用再查数据库。',34)
    s.line([(837,682),(1109,678)],red,3)

def dark(s):
    cyan,purple,mint='#58e5ff','#c796ff','#54e9bb'
    s.txt(78,53,'一条订单事件，三个订阅方',50,W,'left')
    s.txt(80,137,'订单服务只发布一次，各个订阅方独立处理。',25,'#adbed5','left')
    def rack(x,y,color,label,id):
        s.group_as(id)
        a=s.box(x,y,278,106,'#10243d',16,color,2.5)
        for dy in (0,24):
            s.box(x+26,y+31+dy,43,18,C,4,color,2)
            s.circ(x+35,y+40+dy,3,color)
        s.txt(x+92,y+34,label,29,W,'left')
        return a
    publisher=rack(76,414,cyan,'订单服务','publisher')
    s.group_as('topic')
    topic=s.circ(652,467,113,'#10274a',cyan,3)
    s.circ(652,467,99,C,'#275983',1.8)
    for x,y in [(625,430),(678,419),(678,448)]:s.circ(x,y,6,cyan)
    s.line([(678,419),(625,430),(678,448)],cyan)
    s.txt(652,482,'订单主题',32,W)
    targets=[rack(1086,y,c,t,'subscriber'+str(y)) for y,c,t in [(218,purple,'库存服务'),(414,cyan,'积分服务'),(610,mint,'通知服务')]]
    s.group_as()
    s.label(s.link(publisher,topic,cyan,width=3),'发布',24)
    for i,(target,color) in enumerate(zip(targets,[purple,cyan,mint])):
        edge=s.link(topic,target,color,width=3,elbow=912 if i!=1 else None,gap=12)
        if i!=1:
            sign=i-1
            edge['y']+=sign*54
            edge['x']-=14
            for point in edge['points'][1:]:point[0]+=14
            for point in edge['points'][2:]:point[1]-=sign*54
            edge['startBinding'].update(fixedPoint=[.938,.5+sign*54/226],focus=sign*.48)
            edge['height']-=54
        edge['endArrowhead']='triangle'
    s.txt(652,625,'订单已支付',25,cyan)
    s.txt(652,669,'order.paid',21,'#a3b9d4',font=3)

def pastel(s):
    ink='#473b61'
    s.txt(720,66,'一条反馈的旅程',57,ink)
    s.txt(720,159,'从用户留言到收到回复',28,'#71657f')
    rose,purple,teal='#a83964','#6441a9','#16725f'
    nodes=[]
    for i,(x,c,name,sub) in enumerate([(241,rose,'收到留言','用户描述遇到的问题'),(720,purple,'分配工单','按问题类型交给负责团队'),(1199,teal,'回复用户','告知处理结果')]):
        s.group_as('object'+str(i),'role'+str(i))
        if i==0:
            s.box(x-153,283,271,175,'#ffe5d5',68)
            s.box(x-113,321,266,186,'#ffcfe1',72)
            s.line([(x-55,490),(x-65,537),(x-5,490),(x-55,490)],'#ffcfe1',1,backgroundColor='#ffcfe1')
            for dx in [-47,12,71]:s.circ(x+dx,414,12,rose)
        if i==1:
            s.box(x-126,286,190,100,'#c2b3f6',35)
            s.box(x-126,319,262,177,'#c2b3f6',36)
            s.box(x-96,342,198,113,'#fffaff',21)
            for v in [369,392]:s.box(x-66,v,126,8,'#c4afeb',4)
            s.box(x-143,409,286,104,'#e1d7ff',35)
            s.box(x-27,435,54,12,purple,6)
        if i==2:
            s.circ(x-17,391,115,'#d9f6ef')
            s.circ(x+9,418,116,'#b1ebda')
            s.line([(x-44,416),(x-4,452),(x+65,377)],teal,15)
            for dx,dy in [(120,-82),(-133,72),(100,-113)]:
                s.circ(x+dx,406+dy,8 if dx==120 else 5,'#68ceb2')
        nodes.append(s.anchor(x-155,282,310,250))
        s.group_as('role'+str(i))
        s.txt(x,582,name,38,c)
        s.txt(x,656,sub,25,ink)
    s.group_as()
    for i in range(2):s.link(nodes[i],nodes[i+1],'#9384ab',width=3,gap=26)

def doodle(s):
    ink,red,blue,green='#322d43','#da4572','#1869ab','#138068'
    gold='#ffe37e'
    for y in range(80,810,58):s.box(0,y,1440,1,'#f0eadd',roughness=0,locked=True)
    s.line([(82,0),(82,810)],'#f5cebf',2,roughness=0)
    for y in range(88,810,126):s.circ(37,y,11,'#eeeae0','#dbd8cf',1)
    def star(x,y,r,c):
        pts=[(x+math.sin(n*math.pi/5)*r*(.48 if n%2 else 1),y-math.cos(n*math.pi/5)*r*(.48 if n%2 else 1)) for n in range(11)]
        s.line(pts,c,3,backgroundColor='#fff3b3')
    def note(x,y,t,c):
        s.line([(x-115,y+45),(x+103,y+41)],c,18,opacity=69)
        s.txt(x,y,t,37,ink)
    s.group_as('heading')
    s.box(107,35,138,36,'#ffd477',angle=-.09)
    s.line([(140,151),(602,142)],gold,25)
    s.txt(138,81,'错题，怎么复习？',57,ink,'left')
    star(668,121,31,'#f3a52b')
    s.txt(1160,95,'Study notes',39,blue,angle=.05)
    s.line([(1037,152),(1290,164)],blue,2)
    s.group_as('book')
    s.line([(341,302),(275,266),(195,257),(193,401),(266,409),(341,444),(419,410),(485,404),(481,254),(403,266),(341,302)],ink,4,backgroundColor='#fffaf1')
    s.line([(341,301),(341,444)],ink,4)
    for y in [296,327,358]:
        s.line([(219,y),(277,y+9),(310,y+25)],blue,3)
    s.line([(380,310),(442,373)],red,6)
    s.line([(438,293),(385,384)],red,6)
    s.circ(412,337,63,C,red,2)
    note(338,503,'01  找错因','#ffbcd1')
    s.txt(338,579,'写下卡住的那一步',27,ink)
    s.group_as('paper')
    s.box(673,248,200,196,'#fffdf5',8,ink,3,angle=.065)
    s.box(718,230,114,36,'#ffd487',angle=-.08)
    for y in (292,326,360,394):s.line([(709,y),(824,y+6)],blue,2)
    s.line([(765,395),(777,356),(890,249),(922,282),(804,388),(765,395)],ink,3,backgroundColor=gold)
    s.line([(765,395),(777,356),(804,388),(765,395)],ink,2,backgroundColor='#ffefe0')
    s.line([(870,269),(901,300)],ink,3)
    note(781,503,'02  重做一遍','#ffdf65')
    s.txt(781,579,'合上答案，独立解题',27,ink)
    s.group_as('clock')
    s.circ(1192,344,98,'#eaffef',green,4)
    s.circ(1192,344,81,C,green,2)
    s.line([(1192,281),(1192,345),(1239,363)],ink,5)
    s.circ(1192,345,6,ink)
    for a in (-1,1):
        s.line([(1192+a*53,429),(1192+a*69,455)],green,5)
        s.line([(1192+a*72,245),(1192+a*92,215)],red,4)
        s.line([(1192+a*94,260),(1192+a*127,242)],red,4)
    note(1190,503,'03  隔天再试','#90ecc6')
    s.txt(1190,579,'换道同类题验证',27,ink)
    s.group_as('margin')
    star(265,707,24,'#f0a223')
    s.txt(732,678,'小提醒    能讲清为什么错，才算弄懂了。',35,red,angle=-.022)
    s.line([(926,739),(1082,732)],red,3)
    s.line([(940,748),(1105,740)],red,2)
    for x in [564,999]:
        s.group_as('spots'+str(x))
        for i in range(4):s.circ(x+(i-1.5)*22,347-11*math.sin(i*1.04),4,blue)

def sticky(s):
    ink='#323240'
    s.txt(78,52,'本周迭代看板',55,ink,'left')
    s.txt(1247,80,'Sprint  08',32,'#74716b')
    s.line([(76,160),(1364,160)],'#d4d0c4',2,roughness=0)
    for x in (501,939):s.line([(x,196),(x,665)],'#cccabe',2,dash=True)
    for i,(x,label,title,body,footer,color,pin,tilt) in enumerate([
        (280,'待处理','补齐空状态','搜索无结果时','提供重试入口','#ffeb8f','#bd483c',-.068),
        (720,'进行中','压缩封面图','减少图片体积','缩短首页加载时间','#b7deff','#2359a3',.052),
        (1160,'已完成','修复重复提交','保存期间禁用按钮','避免重复写入','#bef0c3','#19805b',-.057)]):
        s.txt(x,204,label,32,ink)
        s.group_as('paper'+str(i))
        for dx,dy,fill,angle in [(11,14,'#e3dfcf',tilt),(2,6,'#d6d1be',tilt),(0,0,color,tilt)]:
            s.box(x-164+dx,317+dy,328,309,fill,roughness=0,angle=angle)
        s.circ(x+5,344,13,'#69563b',opacity=32)
        s.circ(x,338,13,pin)
        s.circ(x-4,333,3,'#fff4ee')
        s.txt(x+3,390,title,38,ink,angle=tilt)
        s.txt(x,474,body,27,ink,angle=tilt)
        s.txt(x,523,footer,27,ink,angle=tilt)
        if i==2:
            s.line([(x+84,576),(x+104,596),(x+143,544)],pin,6,roughness=1)
    s.txt(720,701,'每张便签代表一个任务，状态变化时把它移到下一列。',26,'#5b5c60')

def blueprint(s):
    ink,thin,dim,tip='#c5f7ff','#78daee','#346293','#ffda80'
    s.box(32,32,1376,746,C,c=dim,lw=2,locked=True)
    for i in range(1,43):
        x=32+i*32
        for y,v in [(32,1),(778,-1)]:
            s.line([(x,y),(x,y+v*(16 if i%4==0 else 7))],thin,1,opacity=55,locked=True)
    for x in [64,1376]:
        for y in [65,745]:
            s.line([(x-11,y),(x+11,y)],thin,2,locked=True)
            s.line([(x,y-11),(x,y+11)],thin,2,locked=True)
    s.txt(94,85,'M.2 固态硬盘结构',48,W,'left')
    s.txt(1343,102,'顶视图    /    示意，非等比',24,thin,'right')
    s.line([(96,175),(1344,175)],dim,2)
    s.group_as('board')
    s.box(207,293,1060,286,'#113f6f',9,ink,3)
    s.line([(1148,436),(1216,436)],dim,1.5,dash=True)
    for x in [207,1267]:
        for y in [293,579]:
            s.line([(x-26,y),(x+26,y)],thin,1)
            s.line([(x,y-26),(x,y+26)],thin,1)
    s.circ(1267,436,47,s.bg,ink,3)
    s.box(1269,382,60,107,s.bg)
    s.circ(1267,436,32,s.bg,thin,2)
    s.box(1269,398,52,80,s.bg)
    for j in range(20):
        if j in [14,15]:continue
        y=320+12*j
        s.box(152,y,55,6,tip)
        s.line([(209,y+3),(267,y+3),(296,y+3+(10-j)*5),(342,y+3+(10-j)*5)],thin,1.4)
    for j in range(8):
        y=385+j*14
        s.line([(533,y),(590,y),(636,y-32),(682,y-32)],thin,2)
        s.line([(850,y-32),(894,y-32),(932,y),(976,y)],thin,2)
    for x in [592,891,1175]:
        for y in [327,514]:
            for j in range(3):
                s.box(x-15,y+j*13,30,7,C,c=thin,lw=1)
    for x,label in [(437,'CTRL'),(754,'NAND'),(1050,'NAND')]:
        s.group_as('chip'+str(x),'board')
        s.box(x-96,341,192,190,'#103969',6,ink,3)
        s.box(x-83,354,166,164,C,c=dim,lw=2)
        s.circ(x-65,372,5,tip)
        s.txt(x,417,label,31,ink,font=3)
    for i,(pts,x,y,text) in enumerate([
        ([(181,337),(124,280),(124,254),(267,254)],195,206,'金手指'),
        ([(438,501),(438,597),(385,650),(229,650)],307,603,'主控芯片'),
        ([(1050,359),(1050,287),(1084,253),(1273,253)],1177,206,'闪存芯片'),
        ([(1230,458),(1196,492),(1196,600),(1146,650),(948,650)],1048,603,'固定缺口')]):
        s.group_as('callout'+str(i),'board')
        s.line(pts,tip,2)
        s.circ(*pts[0],6,tip)
        s.txt(x,y,text,30,tip)
    s.group_as()
    s.txt(720,709,'主控芯片管理读写，闪存芯片保存数据。',27,W)

SCENES={s.__name__:s for s in (pixel,apple,outline,dark,pastel,doodle,sticky,blueprint)}

def build(target,key):
    scene=Art(key)
    SCENES[key](scene)
    source=target/(key+'.excalidraw')
    scene.save(source)
    db('render',source,'--out',target/(key+'.png'),'--padding','0','--scale','1.5')

if __name__=='__main__':
    target=Path(sys.argv[1]).resolve()
    target.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda key:build(target,key),sys.argv[2:] or SCENES))
