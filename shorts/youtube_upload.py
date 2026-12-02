"""Upload a finished Short to YouTube through Composio (YOUTUBE_MULTIPART_UPLOAD_VIDEO).

The video must first be staged with upload_local_file() in the workbench; that returns an s3key.
Privacy defaults to 'unlisted'. Make it 'public' only when the owner asks.
Daily upload quota is limited by the YouTube Data API; a 'quotaExceeded' error means try the next day.
"""

def upload(s3key,title,description,tags,privacy='unlisted',category='17',filename='short.mp4'):
    res,err=run_composio_tool(tool_slug='YOUTUBE_MULTIPART_UPLOAD_VIDEO',arguments={
        'title':title,'description':description,'tags':tags,'categoryId':category,
        'privacyStatus':privacy,
        'videoFile':{'name':filename,'mimetype':'video/mp4','s3key':s3key}})
    if err:raise RuntimeError(err)
    video=(((res or {}).get('data') or {}).get('video') or {})
    return video.get('id')
