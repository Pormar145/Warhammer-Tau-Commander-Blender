"""Build a native 24p delivery directly from committed Blender frames.
python cut.py clay clay Review
python cut.py film frames New
python cut.py clean frames New
Use a new name after each approved revision, e.g. python cut.py clay clay revision2.
"""
from pathlib import Path
import os,sys,struct,subprocess,shutil,re,hashlib,json,ctypes
from timeline import R,W,frames,cuts,cue,intervals,tagfile,at,tc
if os.name=='nt':
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.GetCurrentProcess.restype=ctypes.c_void_p
    kernel.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint32)
    kernel.SetPriorityClass(kernel.GetCurrentProcess(),0x4000)
def encoder():
    exe=os.getenv('FFMPEG_EXE') or shutil.which('ffmpeg')
    if exe:return str(Path(exe).resolve())
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
ff=encoder()
base=[ff,'-nostdin','-hide_banner','-loglevel','error','-xerror','-threads','3','-filter_threads','2']
def check_chapters(p,start,end):
    raw=subprocess.check_output(base+['-i',str(p),'-map_chapters','0','-f','ffmetadata','-']).decode('utf8')
    blocks=raw.split('[CHAPTER]')[1:]
    wanted=list(intervals(start,end));assert len(blocks)==len(wanted),(len(blocks),len(wanted))
    for block,(i,j,title) in zip(blocks,wanted):
        m=dict(x.split('=',1) for x in block.splitlines() if '=' in x)
        a,b=map(int,m['TIMEBASE'].split('/'))
        got=[round(int(m[k])*a*1000/b,4) for k in ('START','END')]
        assert abs(got[0]-i)<.01 and abs(got[1]-j)<=1.1 and m['title']==title,(got,i,j,m)
    return wanted
def validate(p,start,end,dim):
    import numpy as np
    n=end-start+1
    chapters=check_chapters(p,start,end)
    cmd=base+['-i',str(p),'-map','0:v:0','-vf','scale=192:108:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','-fps_mode','passthrough','-']
    x=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(-1,108,192)
    assert len(x)==n,(len(x),n)
    changes=np.abs(np.diff(x.astype(np.int16),axis=0)).mean(axis=(1,2))
    dark=x.mean(axis=(1,2))
    assert all(i<=8 or i>=n-14 for i in np.argwhere(dark<2).reshape(-1)),np.argwhere(dark<2)
    pcm=subprocess.check_output(base+['-i',str(p),'-map','0:a:0','-f','f32le','-'])
    sound=np.frombuffer(pcm,'<f4').reshape(-1,2)
    sample_count=n*2000
    assert sample_count<=len(sound)<=sample_count+1024,len(sound)
    rms=lambda x:float(np.sqrt(np.mean(x**2)))
    ref=np.frombuffer(subprocess.check_output(base+['-ss','%.9f'%((start-1)/24),'-i',str(R/'audio/The_Same_Horizon.wav'),'-t','%.9f'%(n/24),'-f','f32le','-']),'<f4').reshape(-1,2)
    assert len(ref)==sample_count
    deviation=rms(sound[:sample_count]-ref)/rms(ref)
    assert deviation<.19,deviation
    assert np.isfinite(sound).all() and float(np.abs(sound).max())<1.001
    attrs=subprocess.run([ff,'-nostdin','-hide_banner','-i',str(p)],capture_output=True).stderr.decode('utf8','replace')
    v=next(line for line in attrs.splitlines() if 'Video: h264' in line)
    a=next(line for line in attrs.splitlines() if 'Audio: aac' in line)
    assert f'{dim[0]}x{dim[1]}' in v and '24 fps' in v and 'bt709' in v and 'yuv420p' in v,v
    assert '48000 Hz, stereo' in a,a
    with p.open('rb') as s:
        sha=hashlib.file_digest(s,'sha256').hexdigest()
    report={'frames':len(x),'samples':sample_count,'AAC_padding':len(sound)-sample_count,'rms':rms(sound),'mix_peak':float(np.abs(sound).max()),'mix_delta_ratio':deviation,'chapters':chapters,
            'lowest_motion':float(min(changes)),'possible_holds':[int(i)+start+1 for i in np.argwhere(changes<.01).reshape(-1)],'sha256':sha,'video':v.strip(),'audio':a.strip(),'size':p.stat().st_size}
    print('VERIFIED',n,'frames',len(chapters),'chapters. AAC pad',len(sound)-sample_count,'Peak %.4f'%report['mix_peak'],'error %.4f'%deviation,'static frames',report['possible_holds'][:24],flush=True)
    print(v.strip(),a.strip(),flush=True)
    return report
def encode(mode,folder,version='',span=None):
    if version:
        assert re.fullmatch('[a-zA-Z0-9_-]+',version)
        version='_'+version
    clay=mode=='clay'
    start,end=(1585,1920) if clay else (1,1920)
    if span is not None:start,end=span
    dim=(1280,720) if clay else (2560,1440)
    dest={'clay':'Action_Clay_24p','film':'Formation_II_80s','clean':'Formation_II_Clean'}[mode]+version
    wav=R/'audio/The_Same_Horizon.wav'
    target=(R/'film' if span is None else W/'proof')/(dest+'.mp4')
    target.parent.mkdir(exist_ok=True,parents=True)
    (W/'logs').mkdir(exist_ok=True,parents=True)
    temp=W/'temp'/(dest+'_'+str(os.getpid())+'.mp4')
    assert not temp.exists() and not target.exists(),target
    assert wav.exists()
    names=[at(f,folder) for f in range(start,end+1)]
    assert len(names)==len(set(names))
    for path in names:assert path.is_file() and path.stat().st_size>20000,path
    title='双机编队   /   XV85 + XV86'+('   ·   白模动作预演' if clay else ('   ·   无字版' if mode=='clean' else ''))
    keytimes=','.join('%.9f'%((i-start)/24) for i in cue if start<=i<=end) or '0'
    filters=[]
    if mode=='film':filters+=['ass=Formation80.ass','fade=in:s=0:n=8','fade=out:s=1906:n=13']
    filters+=['scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int','format=yuv420p','setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709']
    arg=base+['-n','-f','image2pipe','-c:v','png','-framerate','24','-i','pipe:0','-ss','%.9f'%((start-1)/24),'-i',str(wav),'-f','ffmetadata','-i',str(tagfile(start,end)),
        '-map','0:v:0','-map','1:a:0','-map_chapters','2','-vf',','.join(filters),'-c:v','libx264','-crf','14','-preset','medium' if clay else 'slow','-profile:v','high',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','5','-g','24' if clay else '48','-keyint_min','1','-bf','3',
        '-force_key_frames',keytimes,'-r','24','-fps_mode','cfr','-c:a','aac','-ar','48000','-b:a','384k','-aac_coder','fast','-t','%.9f'%(len(names)/24),
        '-movflags','+faststart','-metadata','title='+title,'-metadata:s:a:0','handler_name=The Same Horizon   /   Original stereo mix',
        '-metadata:s:v:0','handler_name=FORMATION II   /   24p','-metadata','comment=Blender Cycles | 24p | The Same Horizon',str(temp)]
    signature=struct.pack('>II',*dim)
    with subprocess.Popen(arg,cwd=Path(__file__).resolve().parent,stdin=subprocess.PIPE) as proc:
        for i,name in enumerate(names,1):
            buf=name.read_bytes()
            assert buf.startswith(b'\x89PNG\r\n\x1a\n') and buf[16:24]==signature and buf.endswith(b'IEND\xaeB\x60\x82'),name
            assert proc.stdin.write(buf)==len(buf)
            if i%96==0:print('EDIT',i,len(names),flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    report=validate(temp,start,end,dim)
    (W/'logs'/(dest+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    temp.rename(target)
    print('SAVED',target,target.stat().st_size,flush=True)
if __name__=='__main__':
    mode=sys.argv[1]
    folder=sys.argv[2] if len(sys.argv)>2 else ('clay' if mode=='clay' else 'frames')
    assert re.fullmatch('[A-Za-z0-9_-]+',folder)
    encode(mode,folder,sys.argv[3] if len(sys.argv)>3 else '')
