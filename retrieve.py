import os
import psycopg
from fastembed import TextEmbedding
from dotenv import load_dotenv

load_dotenv()
EMBED_MODEL = "intfloat/multilingual-e5-large"
DATABASE_URL = os.getenv("DATABASE_URL")

_model = TextEmbedding(model_name=EMBED_MODEL)

def search(question, top_k=3):
    query_vector = list(_model.embed([question]))[0]
    vec = list(map(float, query_vector))
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT source, section, content,
                       embedding <=> %s::vector AS distance
                FROM documents
                ORDER BY distance
                LIMIT %s;
                """,
                (vec, top_k),
            )
            rows = cur.fetchall()
    results = []
    for source, section, content, distance in rows:
        results.append({"source": source, "section": section, "content": content, "distance": distance})
    return results

if __name__ == "__main__":
    question = "Quel est le plafond pour un hôtel en Île-de-France ?"
    print(f"Question : {question}\n")
    for r in search(question):
        print(f"[{r['section']}] (distance {r['distance']:.4f})")
        print(f"  {r['content'][:80]}...\n")