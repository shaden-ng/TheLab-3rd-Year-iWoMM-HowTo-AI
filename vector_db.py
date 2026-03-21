import chromadb
from sentence_transformers import SentenceTransformer

# local embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# persistent chroma DB
client = chromadb.Client(
    chromadb.config.Settings(
        persist_directory="./chroma_db"
    )
)

collection = client.get_or_create_collection(
    name="yt_video_transcriptions"
)

def embed(text):
    return model.encode(text).tolist()