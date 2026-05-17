import uvicorn
import requests
import json
import logging
from fastapi import FastAPI
from pydantic import BaseModel
from youtube_tools import YouTubeReader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="OpenClaw YouTube Summarizer Skill")
youtube_reader = YouTubeReader()

class YouTubeRequest(BaseModel):
    url: str

@app.on_event("startup")
def register_with_openclaw():
    """
    Register the YouTube Summarizer endpoint with the OpenClaw AI Gateway.
    """
    gateway_url = "http://127.0.0.1:18789/api/tools/register"
    base_skill_url = "http://127.0.0.1:5004"
    
    tool = {
        "name": "read_youtube_transcript",
        "description": "Extracts the transcript/subtitles from a YouTube video URL. Use this tool whenever the user provides a YouTube link and asks for a summary, key points, or specific information from the video. You only need to provide the full URL as the argument.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "The exact full URL of the YouTube video."}
            },
            "required": ["url"]
        },
        "webhook_url": f"{base_skill_url}/api/read_youtube"
    }
    
    try:
        response = requests.post(gateway_url, json=tool, timeout=5)
        response.raise_for_status()
        logger.info(f"Successfully registered tool: {tool['name']}")
    except Exception as e:
        logger.error(f"Failed to register tool {tool['name']}: {e}")

@app.post("/api/read_youtube")
def api_read_youtube(req: YouTubeRequest):
    text = youtube_reader.get_clean_transcript(req.url)
    return {"transcript": text}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5004)
