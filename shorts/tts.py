"""Voiceover generation with ElevenLabs.

In the Composio workbench this calls ELEVENLABS_TEXT_TO_SPEECH through run_composio_tool
(the 'run_composio_tool' helper exists only inside that sandbox). Outside it, replace
`_tts_call` with a direct ElevenLabs API request (POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}).

Cost used for the Durban 1939 Short: about $0.008 per line on the Composio instant account
(Multilingual v2, about $0.08 per 1,000 characters).
"""
import os,requests

VOICE_ID='pNInz6obpgDQGcFmaJgB'   # ElevenLabs voice used for the Durban Short
MODEL_ID='eleven_multilingual_v2'

def _tts_call(text,voice_id=VOICE_ID):
    # Runs inside the Composio workbench only.
    res,err=run_composio_tool(tool_slug='ELEVENLABS_TEXT_TO_SPEECH',arguments={
        'voice_id':voice_id,'text':text,'model_id':MODEL_ID,'output_format':'mp3_44100_128'})
    if err:raise RuntimeError(err)
    f=(((res or {}).get('data') or {}).get('file') or {})
    link=f.get('s3url') or f.get('url')
    if not link:raise RuntimeError('no download link in response')
    return requests.get(link,timeout=90).content

def synthesize(lines,outdir,voice_id=VOICE_ID):
    """Create vo0.mp3 ... voN.mp3, one per narration line. Existing files are reused."""
    os.makedirs(outdir,exist_ok=True)
    paths=[]
    for i,line in enumerate(lines):
        p=os.path.join(outdir,f'vo{i}.mp3')
        if not(os.path.exists(p) and os.path.getsize(p)>1000):
            with open(p,'wb') as f:f.write(_tts_call(line,voice_id))
        paths.append(p)
    return paths
