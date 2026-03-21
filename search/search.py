from collections import defaultdict

import numpy as np

from vector_db import collection, embed
from translate import translate_to_english
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

def search_query(query):

    query_clean = query.lower().strip()
    vector = embed(query_clean)

    # search vector database
    results = collection.query(
        query_embeddings=[vector],
        n_results=40
    )

    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]

    print("QUERY:", query)
    print("TRANSLATED:", query_clean)
    print("DOCS LENGTH:", len(docs))

    #keep best chunck per video
    best_per_video = {}

    for doc, meta, distance in zip(docs, metas, distances):
        video_id = meta["video_id"]

        if video_id not in best_per_video or distance < best_per_video[video_id]["distance"]:
            best_per_video[video_id] = {
                "doc": doc,
                "meta": meta,
                "distance": distance
            }
    if not best_per_video:
        return []

    #rereank
    pairs = [(query_clean, v["doc"]) for v in best_per_video.values()]

    scores = reranker.predict(pairs)
    scores = list(np.array(scores))

    reranked = sorted(
        zip(best_per_video.values(), scores),
        key=lambda x: x[1],
        reverse=True
    )


    for i, (item, score) in enumerate(reranked):
            meta = item["meta"]

            title = meta.get("title", "").lower()
            desc = meta.get("description", "").lower()
            query_l = query.lower()

            if query_l in title:
                score += 3.0
            elif query_l in desc:
                score += 1.5

            reranked[i] = (item, score)

    #take top videos
    top = reranked[:5]

    #format results
    cleaned_results = []

    for item, score in top:
        meta = item["meta"]

        cleaned_results.append({
            "text": item["doc"],
            "timestamp": meta["timestamp"],
            "video": f"https://youtube.com/watch?v={meta['video_id']}&t={int(meta['timestamp'])}",
            "score": float(score)
        })

    return cleaned_results