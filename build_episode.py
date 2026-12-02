"""Build one Short from an episode folder.

Usage (inside a folder that has shorts/ and episodes/):
    python build_episode.py episodes/durban_1939/episode.json

Steps:
 1. Read the episode file (narration lines, title, description, sources).
 2. Make the voiceover clips with ElevenLabs (shorts/tts.py).
 3. Measure every clip and use those lengths for the scenes (scenes.D).
 4. Render each scene with its clip, then join them into one MP4.

Upload and GitHub publishing are separate steps (shorts/youtube_upload.py and shorts/github_publish.py),
because they need a manual check first.

Status: each step ran on its own during the Durban 1939 Short. This file combines them and has not
yet been run end-to-end as one script. Check the output carefully.
"""
import json,os,sys
from shorts import scenes,render,tts

def main(episode_path):
    ep=json.load(open(episode_path))
    base=os.path.dirname(os.path.abspath(episode_path))
    out=os.path.join(base,'out'); os.makedirs(out,exist_ok=True)
    scenes.LINES=ep['lines']
    vo=tts.synthesize(ep['lines'],os.path.join(out,'vo'),voice_id=ep.get('voice_id',tts.VOICE_ID))
    durs=[render.probe_duration(p) for p in vo]
    scenes.D=durs
    print('durations',durs,'total',round(sum(durs),2))
    parts=[render.render_scene(i,vo[i],os.path.join(out,f's{i}.mp4')) for i in range(len(vo))]
    final=render.concat(parts,os.path.join(out,ep['slug']+'.mp4'))
    print('final',final)
    return final

if __name__=='__main__':
    main(sys.argv[1])
