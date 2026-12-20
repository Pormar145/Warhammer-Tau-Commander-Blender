"""FORMATION II  •  Re-render a shot, a cut or the final 14 s maquette on one NVIDIA GPU.
Windows PowerShell examples in the included project guide. Output goes under FF2_HOME/work.
Existing images are validated and skipped. Retained .blend sources are never saved by this worker.
"""
import argparse,datetime,os,re,shutil,subprocess,sys
from pathlib import Path
from timeline import W,R,models
src=Path(__file__).resolve().parent
names={'F':864,'ST':173,'E':883}
def jobs(items,mode):
    if not items:
        items=['E=548:883'] if mode=='clay' else ['F','ST','E']
    for request in items:
        name,sep,part=request.partition('=')
        name=name.upper()
        if name not in names or mode=='clay' and name!='E':
            raise ValueError('Unknown scene for '+mode+' : '+name)
        span=part if sep else (f'1:{names[name]}' if mode!='clay' else '548:883')
        chosen=set()
        for r in span.split(','):
            if not re.fullmatch('[0-9]{1,4}(:[0-9]{1,4})?',r):raise ValueError('Use F=12:24,47 or ST=96.')
            rng=[int(x) for x in r.split(':')]
            if not (548 if mode=='clay' else 1)<=rng[0]<=rng[-1]<=names[name]:raise ValueError(request)
            a=set(range(rng[0],rng[-1]+1))
            if a&chosen:raise ValueError('Duplicate frame '+request)
            chosen.update(a)
        yield name,span,len(chosen)
def environment():
    env=os.environ.copy()
    env.pop('PYTHONPATH',None)
    env.update(FF2_HOME=str(W.parent),FF2_OUT=str(R),PYTHONDONTWRITEBYTECODE='1')
    for k,v in [('TEMP','temp'),('TMP','temp'),('TMPDIR','temp'),('CUDA_CACHE_PATH','cuda'),('OPTIX_CACHE_PATH','optix'),('LOCALAPPDATA','local'),('APPDATA','roaming'),('BLENDER_USER_RESOURCES','blender'),('BLENDER_USER_SCRIPTS','blender/scripts'),('BLENDER_USER_DATAFILES','blender/datafiles'),('BLENDER_USER_EXTENSIONS','blender/extensions'),('BLENDER_USER_CONFIG','blender/config')]:
        d=W/v
        d.mkdir(exist_ok=True,parents=True)
        env[k]=str(d)
    (W/'logs').mkdir(exist_ok=True,parents=True)
    return env
def build(mode,items,dry):
    nameset=list(jobs(items,mode))
    folder,size,samples,threshold,minimum={'film':('frames',2560,144,.018,12),'clay':('clay',1280,14,.05,6),'draft':('draft',1024,16,.045,6)}[mode]
    blender=os.environ.get('FF2_BLENDER') or shutil.which('blender')
    if not dry and not blender:raise SystemExit('Select Blender 5.3 with FF2_BLENDER or add it to PATH.')
    if not dry:env=environment()
    for name,span,count in nameset:
        file=R/'models'/models[name]
        if not file.is_file():raise FileNotFoundError(file)
        cmd=[str(blender or 'blender'),'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','6',str(file),'--python-exit-code','7','-P',str(src/'render.py'),'--',folder,name+'_',str(size),str(samples),span,'freeze','adaptive',str(threshold),'min',str(minimum)]
        if mode=='clay':cmd.append('clay')
        print(name,span,count,'frames ->',W/folder,flush=True)
        if dry:continue
        if (W/'PAUSE').exists():raise SystemExit('Checkpoint requested. See work/PAUSE.')
        log=W/'logs'/(mode+'-'+name+'-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.txt')
        print('LOG',log,flush=True)
        with log.open('xb') as stream:
            p=subprocess.run(cmd,cwd=W.parent,env=env,stdout=stream,stderr=subprocess.STDOUT)
        report=log.read_text(encoding='utf8',errors='replace')
        if p.returncode!=0 or 'COMMITTED' not in report:
            print(report[-1800:],flush=True);raise SystemExit('Render stopped. See '+str(log))
        print(next(v for v in report.splitlines() if v.startswith('COMMITTED')),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('mode',choices=['film','clay','draft'])
    a.add_argument('jobs',nargs='*',help='F (1–864), ST (1–173), E (1–883). E.g. E=548:883')
    a.add_argument('--list',action='store_true',help='Check the inputs without rendering')
    cfg=a.parse_args()
    build(cfg.mode,cfg.jobs,cfg.list)
