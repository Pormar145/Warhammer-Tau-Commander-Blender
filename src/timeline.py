"""Master edit at 24 fps. Blender and editorial frame numbers both start at 1."""
from pathlib import Path
from collections import Counter
import os,csv,json
P=Path(__file__).resolve().parents[1]
R=Path(os.environ.get("FF2_OUT",P/"FORMATION_II" if (P/"FORMATION_II").is_dir() else P))
W=Path(os.environ.get("FF2_HOME",P))/"work"
models={"F":"XV85_Formation.blend","ST":"XV85_Articulations.blend","E":"XV85_Vector.blend"}
pieces=[
 ('F',1,432,'First light','初亮与环绕'),
 ('ST',1,173,'Actuation','关节、手掌与悬浮'),
 ('F',433,144,'Enforcer','执行者拆解'),
 ('E',1,115,'Coldstar','冷星拆解'),
 ('F',577,192,'Core','核心与装配'),
 ('E',116,432,'Surfacing','五阶段环绕'),
 ('F',769,96,'Formation','编队'),
 ('E',548,336,'Launch','并肩出击')]
shots={'F':[(1,'First light','初亮'),(87,'Orbit','冷星'),(165,'Orbit','执行者'),(241,'Visor','目镜'),(315,'Drone','护盾无人机'),(359,'Signal','响应'),
       (433,'Separation','执行者拆解'),(577,'Heart','胸腔转子'),(649,'Return','重新装配'),(769,'Formation','双机编队')],
       'ST':[(1,'Contact','足部联动'),(59,'Palm','手部联动'),(116,'Float','无人机悬浮')],
       'E':[(1,'Second airframe','冷星拆解'),(116,'Surfacing','五阶段环绕'),(548,'Footfalls','错步就位'),(594,'Pulse','执行者'),
            (643,'Spin','冷星右臂特写'),(667,'Echo','冷星'),(687,'On the line','并肩开火与侧跃'),(776,'Lift','错时起飞'),(816,'Break','双机掠过')]}
look=[(116,'Wireframe','模型网格'),(194,'Clay','白模'),(274,'Base colour','原色贴图'),(359,'Weathering','旧化与阴影'),(452,'Final light','最终渲染')]
frames=[(k,i) for k,a,n,_,_ in pieces for i in range(a,a+n)]
assert len(set(frames))==len(frames)==1920
assert Counter(k for k,_ in frames)=={'F':864,'ST':173,'E':883}
assert all(i>=1 and i<=dict(F=864,ST=173,E=883)[k] for k,i in frames)
cuts=[i for i,(k,n) in enumerate(frames,1) if n in {p[0] for p in shots[k]}]
cue=sorted(cuts+[frames.index(('E',f))+1 for f,_,_ in look[1:]])
def label(f,stages=False):
    k,n=frames[f-1]
    arr=look if stages and k=='E' and 116<=n<=547 else shots[k]
    return next((en,cn) for j,en,cn in reversed(arr) if n>=j)
def at(f,folder='frames'):
    assert 1<=f<=1920
    k,n=frames[f-1]
    return W/folder/f'{k}_{n:04d}.png'
def tc(f):
    a,x=divmod(f-1,24);m,s=divmod(a,60)
    return '%02d:%02d:%02d'%(m,s,x)

def export():
    doc=R/'docs/Timeline80.csv'
    doc.parent.mkdir(parents=True,exist_ok=True)
    with doc.open('w',encoding='utf-8-sig',newline='') as o:
        writer=csv.writer(o)
        writer.writerow(['总帧','MM:SS:FF','镜头','内容','源工程','工程帧','渲染文件','首个音频采样点（从0开始）'])
        for id,(k,n) in enumerate(frames,1):
            writer.writerow([id,tc(id),label(id)[0],label(id,True)[1],models[k],n,at(id).name,2000*(id-1)])
    index={'pieces':pieces,'models':models,'cuts':cuts,'chapters':[[f,*label(f,True)] for f in cue]}
    (R/'docs/Timeline.json').write_text(json.dumps(index,indent=2,ensure_ascii=False),encoding='utf8')
    print(len(cuts),len(cue),len(frames),str(doc))
    print([(k,tc(k),label(k,True)[1]) for k in cue])
def title(i,k):
    en,cn=label(k,True)
    inform={87:'冷星翼组',165:'执行者装甲',359:'冷星响应',1631:'执行者脉冲',1704:'冷星连发',1813:'错时起飞'}
    return f'{i:02d}    {inform.get(k,cn)}    /    {en}'
def intervals(start,end):
    boundaries=[start]+[k for k in cue if start<k<=end]+[end+1]
    for i,(k,n) in enumerate(zip(boundaries[:-1],boundaries[1:]),1):
        yield ((k-start)*1000//24,(n-start)*1000//24,title(i,k))
def tagfile(start=1,end=1920):
    target=W/'temp'/f'Chapters_{start}_{end}.ffmeta'
    target.parent.mkdir(parents=True,exist_ok=True)
    a=[';FFMETADATA1']
    for u,v,t in intervals(start,end):
        a+=['[CHAPTER]','TIMEBASE=1/1000',f'START={u}',f'END={v}',f'title={t}']
    data=('\n'.join(a)+'\n').encode('utf8')
    target.write_bytes(data)
    assert target.read_bytes()==data
    return target

if __name__=='__main__':export()

