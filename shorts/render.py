"""Render scene frames with PIL and encode them with ffmpeg (bundled via imageio-ffmpeg)."""
import os,re,subprocess
import imageio_ffmpeg
from . import scenes

FF=imageio_ffmpeg.get_ffmpeg_exe()
FPS_IN=20    # frames drawn per second of scene time
FPS_OUT=30   # frame rate written to the MP4 (YouTube-friendly)

def probe_duration(path):
    """Read the length of an audio/video file in seconds using ffmpeg's own output."""
    s=subprocess.run([FF,'-i',path],capture_output=True,text=True).stderr
    m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',s)
    if not m:raise RuntimeError(f'could not read duration of {path}')
    h,mn,sec=m.groups()
    return round(int(h)*3600+int(mn)*60+float(sec),2)

def render_scene(i,audio,out,tail=0.3):
    """Draw scene i frame by frame, pipe raw RGB into ffmpeg, mux the voiceover clip."""
    T=scenes.D[i]+tail
    n=int(round(T*FPS_IN))
    cmd=[FF,'-y','-loglevel','error',
         '-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS_IN),'-i','-',
         '-i',audio,
         '-filter_complex','[1:a]apad[a]','-map','0:v','-map','[a]','-t',str(round(T,2)),
         '-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-r',str(FPS_OUT),
         '-c:a','aac','-b:a','128k','-ar','44100',out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(scenes.frame(i,k/FPS_IN).tobytes())
    p.stdin.close()
    if p.wait()!=0:raise RuntimeError(f'ffmpeg failed on scene {i}')
    return out

def concat(parts,final):
    """Join scene MP4s without re-encoding."""
    listfile=os.path.join(os.path.dirname(final) or '.','concat_list.txt')
    with open(listfile,'w') as f:
        for p in parts:f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run([FF,'-y','-loglevel','error','-f','concat','-safe','0','-i',listfile,
                    '-c','copy','-movflags','+faststart',final],check=True)
    return final
