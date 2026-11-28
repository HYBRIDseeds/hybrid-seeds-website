"""Re-encode work/audio/*.mp3 -> work/audio_phone/<hash>.ogg (opus 16 kHz, 12 kbps, voip). Resumable."""
import os,subprocess,uuid
from concurrent.futures import ProcessPoolExecutor,as_completed
SRC='/workspace/spanish/ultimate/work/audio'
DST='/workspace/spanish/ultimate/work/audio_phone'
os.makedirs(DST,exist_ok=True)
def one(fn):
    src=f'{SRC}/{fn}'; dst=f'{DST}/{fn[:-4]}.ogg'
    if os.path.exists(dst) and os.path.getsize(dst)>200: return fn,os.path.getsize(dst),0
    tmp=f'{dst}.{uuid.uuid4().hex}.part.ogg'
    r=subprocess.run(['ffmpeg','-y','-i',src,'-ac','1','-ar','16000','-c:a','libopus','-b:a','12k','-vbr','on','-compression_level','10','-application','voip','-frame_duration','60',tmp],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if r.returncode or not os.path.exists(tmp) or os.path.getsize(tmp)<200:
        if os.path.exists(tmp): os.remove(tmp); return fn,0,1
    os.replace(tmp,dst); return fn,os.path.getsize(dst),0
if __name__=='__main__':
    files=[f for f in os.listdir(SRC) if f.endswith('.mp3')]
    fail=tot=0
    with ProcessPoolExecutor(8) as ex:
        futs=[ex.submit(one,f) for f in files]
        for i,fu in enumerate(as_completed(futs),1):
            fn,sz,err=fu.result(); tot+=sz; fail+=err
            if i%500==0 or i==len(files): print(i,'/',len(files),'MB',round(tot/1e6,2),'fail',fail,flush=True)
    print('done fail',fail,'MB',round(tot/1e6,2),'files',len([f for f in os.listdir(DST) if f.endswith('.ogg')]))
