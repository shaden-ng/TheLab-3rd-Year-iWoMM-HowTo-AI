from fastapi import FastAPI
from ingest import ingest_video
from search import search_query
from pydantic import BaseModel

class VideoIndexRequest(BaseModel):
    url: str
    title: str
    description: str

app = FastAPI()

@app.post("/index-video")
def index_video(request: VideoIndexRequest):
    return ingest_video(
        request.url,
        request.title,
        request.description
    )

@app.get("/search")
def search(q: str):
    return search_query(q)