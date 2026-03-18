from youtube_transcript_api import YouTubeTranscriptApi
import re

def  extract_video_id(url):
    return re.search(r"v=([^&]+)", url).group(1)

def get_transcript(url):
    video_id = extract_video_id(url)
    api = YouTubeTranscriptApi()
    transcript = api.fetch(video_id, languages=["nl", "en"])
    return transcript, video_id
