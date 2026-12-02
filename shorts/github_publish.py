"""Create the per-channel GitHub repo and push the Short, README and code.

Repo name rule: yt-claude-{youtube channel name}-shorts
Example: yt-claude-smartyboom-shorts

GitHub's contents API rejects request bodies over about 4.7 MB (base64 included),
so the video is re-encoded to a smaller copy before it is pushed.
The YouTube version stays at full quality.
"""
import base64,subprocess,os
from . import render

GH_ACCOUNT='github_dimply-depot'   # Composio connection id for the GitHub account
OWNER='raviprakash0153'

def repo_name(channel):
    return f'yt-claude-{channel.lower().replace(" ","")}-shorts'

def small_copy(src,dst,crf='30'):
    subprocess.run([render.FF,'-y','-loglevel','error','-i',src,'-c:v','libx264','-preset','veryfast',
                    '-crf',crf,'-maxrate','1.5M','-bufsize','3M','-c:a','aac','-b:a','96k',
                    '-movflags','+faststart',dst],check=True)
    return dst

def create_repo(channel,description):
    name=repo_name(channel)
    res,err=run_composio_tool(tool_slug='GITHUB_CREATE_REPOSITORY',arguments={
        'name':name,'private':False,'auto_init':True,'description':description},account=GH_ACCOUNT)
    if err:raise RuntimeError(err)
    return name

def push_text(repo,path,content,message):
    _,err=run_composio_tool(tool_slug='GITHUB_CREATE_OR_UPDATE_FILE_CONTENTS',arguments={
        'owner':OWNER,'repo':repo,'path':path,'message':message,'content':content},account=GH_ACCOUNT)
    if err:raise RuntimeError(err)

def push_binary(repo,path,local_file,message):
    data=base64.b64encode(open(local_file,'rb').read()).decode()
    if len(data)>4_600_000:raise RuntimeError('file too large for the contents API; re-encode smaller')
    _,err=run_composio_tool(tool_slug='GITHUB_CREATE_OR_UPDATE_FILE_CONTENTS',arguments={
        'owner':OWNER,'repo':repo,'path':path,'message':message,'content':data},account=GH_ACCOUNT)
    if err:raise RuntimeError(err)
