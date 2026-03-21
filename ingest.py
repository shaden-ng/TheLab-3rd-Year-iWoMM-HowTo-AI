from vector_db import collection, embed
from youtube_utils import get_transcript


def ingest_video(url, title, description):

    try:
        transcript, video_id = get_transcript(url)

        # delete old embeddings if reindexing
        collection.delete(where={"video_id": video_id})

        documents = []
        embeddings = []
        metadatas = []
        ids = []

        window_size = 5
        step_size = 2

        for i in range(0, len(transcript), step_size):

            chunk_lines = transcript[i:i + window_size]

            chunk_text = " ".join(
                [l.text for l in chunk_lines if l.text and not l.text.startswith("[")]
            ).strip()

            text = f"""
                    Title: {title}
                    Description: {description}
                    Transcript: {chunk_text}
                    """.strip()

            if not text:
                continue

            timestamp = transcript[i].start

            vector = embed(text)

            documents.append(text)
            embeddings.append(vector)

            metadatas.append({
                "video_id": video_id,
                "timestamp": timestamp,
                "url": f"https://youtube.com/watch?v={video_id}&t={int(timestamp)}",
                "title": title,
                "description": description
            })

            ids.append(f"{video_id}_{i}")

        if documents:
            collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )

        return {"status": "indexed", "video": video_id}

    except Exception as e:
        print("INDEX ERROR:", e)
        return {
            "status": "failed",
            "url": url,
            "error": str(e)
        }