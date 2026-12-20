# Sequence renderer for Blender 5.3+ with OptiX. Fresh worker only. Stage files are committed after a complete write.
import bpy, time, sys, json, os, re, datetime
from pathlib import Path
root=(Path(os.environ.get('FF2_HOME',Path(__file__).resolve().parent.parent))/'work').resolve()
for folder in ('cache/temp','cache/render'):(root/folder).mkdir(exist_ok=True,parents=True)
import shutil
def spacecheck():
    if os.name=='nt' and root.drive.upper()!='C:' and shutil.disk_usage('C:/').free < 512*1024**2:
        raise RuntimeError("Windows volume low. Finished frames remain safe.")
    if shutil.disk_usage(root).free < 9*1024**3:raise RuntimeError("Project volume low. Finished frames remain safe.")
    if (root/'PAUSE').exists():raise RuntimeError("Stopped at requested checkpoint.")
spacecheck()
args=sys.argv[sys.argv.index('--')+1:]
directory,stem,width,samples,frames=args[:5]
assert (root/directory).resolve().is_relative_to(root) and re.fullmatch(r'[A-Za-z_0-9-]+',stem)
output=root/directory
output.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
print("START",s.name,bpy.data.filepath,len(s.objects),bpy.app.tempdir,flush=True)
assert 'XV85' in s.name
s.render.use_sequencer=False
prefs=bpy.context.preferences
prefs.filepaths.temporary_directory=str(root/'cache/temp')
prefs.filepaths.render_cache_directory=str(root/'cache/render')
prefs.filepaths.texture_cache_directory=str(root/'cache/render')
prefs.filepaths.use_auto_save_temporary_files=False
cpu='cpu' in args
if cpu:
    import ctypes
    if os.name=='nt':
        x=ctypes.WinDLL('kernel32',use_last_error=True)
        x.GetCurrentProcess.restype=ctypes.c_void_p
        x.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint32)
        assert x.SetPriorityClass(x.GetCurrentProcess(),0x40)
    s.render.engine='CYCLES';s.cycles.device='CPU'
    s.render.threads_mode='FIXED';s.render.threads=int(args[args.index('cpu')+1]);s.render.compositor_device='CPU'
    print('Offline CPU',s.render.threads,flush=True)
else:
    pref=prefs.addons['cycles'].preferences
    targets=[d[0] for d in pref.get_device_types(bpy.context)]
    pref.compute_device_type=next(k for k in ['OPTIX','CUDA'] if k in targets)
    pref.refresh_devices()
    for dev in pref.devices:
        dev.use=dev.type==pref.compute_device_type
    assert any(d.use for d in pref.devices)
    print('GPU',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
    s.render.engine='CYCLES'; s.cycles.device='GPU'
s.render.resolution_percentage=100
s.render.resolution_x=int(width);s.render.resolution_y=int(width)*9//16 if 'vertical' not in args else int(width)*5//4
s.cycles.samples=int(samples)
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=int(samples)>=12
s.cycles.adaptive_min_samples=min(12,max(2,int(samples)//5))
s.cycles.adaptive_threshold=.011 if int(samples)>=240 else .018 if int(samples)>=96 else (.027 if int(samples)>=40 else .05)
if int(samples)<10:
    s.cycles.max_bounces=2; s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
s.cycles.denoising_use_gpu=not cpu
if cpu:
    s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_prefilter='FAST'
    s.cycles.max_bounces=2;s.cycles.glossy_bounces=1;s.cycles.diffuse_bounces=1
elif int(samples)<=10:
    s.cycles.denoiser='OPTIX'
else:
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_prefilter='ACCURATE'
s.render.use_motion_blur=True
s.render.use_persistent_data=True;s.render.use_overwrite=False;s.render.use_file_extension=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
# This worker changes lossless PNG storage only. Pixel format, framing and sampling stay fixed.
s.render.image_settings.compression=35
if 'pass2' in args:s.cycles.adaptive_threshold=.012
if 'noblur' in args:s.render.use_motion_blur=False
if 'clay' in args:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import maquette
    maquette.sculpt(s,int(samples))
if 'freeze' in args:
    # Every mesh is rigid. Capture fixed local milling and bevels only on this temporary render worker.
    original=s
    for current in ([v for v in bpy.data.scenes if v!=s] or [s]):
        bpy.context.window.scene=current
        current.frame_set(765 if current.frame_end==864 else (241 if current.frame_end==883 else 120))
        graph=bpy.context.evaluated_depsgraph_get()
        bake={}
        for o in sorted(current.objects,key=lambda a:a.name):
            if o.type!='MESH' or not o.modifiers or o.hide_render or o.is_evaluated:continue
            if all(m.type in {'BOOLEAN','WEIGHTED_NORMAL','BEVEL'} for m in o.modifiers):
                bake[o]=bpy.data.meshes.new_from_object(o.evaluated_get(graph),depsgraph=graph)
        for obj,me in bake.items():
            obj.modifiers.clear()
            obj.data=me
        bpy.context.view_layer.update()
        print('RIGID WORKER CACHE',current.name,len(bake),'mesh parts. Source blend left intact',flush=True)
    bpy.context.window.scene=original
    s.frame_set(1)
    bpy.context.view_layer.update()
    assert bpy.context.scene==s

import struct, zlib
s.render.use_sequencer=False;s.render.use_compositing=True
if 'offline' in args:s.render.use_compositing=False
if 'adaptive' in args:
    s.cycles.adaptive_threshold=float(args[args.index('adaptive')+1])
    s.cycles.adaptive_min_samples=int(args[args.index('min')+1]) if 'min' in args else min(12,int(samples))
if 'quiet' in args:
    o=next(o for o in s.objects if 'Guides' in o.keys() and 'Sequence' in o.keys());o['Guides']=0.;o.update_tag()
if 'engineSample' in args:s.cycles.seed=9817
assert s.render.fps==24 and s.frame_end in (883,864,173)
length24=s.frame_end
s.render.fps=24;s.render.fps_base=1;s.frame_step=1
s.render.use_placeholder=False
s.render.resolution_percentage=100
s.render.filepath=str(root/'cache'/'render'/(stem+str(os.getpid())+'_'))
print('WORKER',s.render.filepath,s.render.resolution_x,s.render.resolution_y,s.cycles.samples,'MB',s.render.use_motion_blur,'adaptive',s.cycles.adaptive_threshold,flush=True)
def final(f):return output/f'{stem}{f:04d}.png'
def complete(path):
    if not path.is_file() or path.stat().st_size<1024:return False
    with path.open('rb') as f:
        if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
        f.seek(16)
        wh=struct.unpack('>II',f.read(8))
        if wh!=(s.render.resolution_x,s.render.resolution_y):return False
        f.seek(-12,os.SEEK_END)
        return f.read(12)==b'\x00\x00\x00\x00IEND\xaeB\x60\x82'
cuts=sorted((m.frame,m.camera.name) for m in s.timeline_markers if m.camera)
assert len(cuts) in range(2,25)
def shot(fr):return max(x for x in cuts if x[0]<=fr)[1]
ranges=[];pending=[]
for piece in frames.split(','):
    ft=piece.split(':')
    a,b=int(ft[0]),int(ft[-1])
    assert 1<=a<=b<=length24
    for fr in range(a,b+1):
        dst=final(fr)
        if dst.exists():
            if not complete(dst):raise RuntimeError('Incomplete existing frame. Preserve, inspect, then use fresh output path. '+str(dst))
            continue
        if pending and pending[-1]+1==fr and fr-ranges[-1][0]<12:ranges[-1][1]=fr
        else:ranges.append([fr,fr])
        pending.append(fr)
assert len(pending)==len(set(pending))
good=[];issues=[]
lapse=time.time()
def commit(sc,*extra):
    global lapse
    fr=sc.frame_current
    origin=Path(sc.render.frame_path(frame=fr))
    dst=final(fr)
    if not complete(origin) or dst.exists() or sc.camera.name!=shot(fr):
        issues.append(fr)
        print('CHECK_FAIL',fr,'source',origin,'dest',dst,'camera',sc.camera.name,'required',shot(fr),flush=True)
        return
    origin.rename(dst)
    good.append(fr)
    now=time.time()
    print('OK',fr,sc.camera.name,dst.stat().st_size,round(now-lapse,3),datetime.datetime.now().isoformat(),flush=True)
    lapse=now
bpy.app.handlers.render_write.append(commit)
for a,b in ranges:
    spacecheck()
    s.frame_start=a;s.frame_end=b;s.frame_set(a)
    print('BATCH',a,b,len(pending),flush=True)
    bpy.ops.render.render(animation=True)
    assert not issues,issues[:15]
bpy.app.handlers.render_write.remove(commit)
assert not issues and sorted(good)==sorted(pending)
print('COMMITTED',len(good),min(good,default=0),max(good,default=0),str(output),flush=True)

