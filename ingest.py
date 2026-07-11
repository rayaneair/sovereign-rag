from pathlib import Path
from fastembed import TextEmbedding
import re
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

EMBED_MODEL = "intfloat/multilingual-e5-large"
DATA_DIR = Path(__file__).parent / "data_md"
DATABASE_URL = os.getenv("DATABASE_URL")


def load_documents():
    documents = []
    for path in sorted(DATA_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        documents.append({"source": path.name, "text": text})
        print(f"Lu : {path.name} ({len(text)} caractères)")
    return documents



def split_into_chunks(documents):
    chunks = []
    for doc in documents:
        parts = re.split(r"\n(?=## )", doc["text"])
        for part in parts:
            part = part.strip()
            if not part:
                continue
            first_line = part.splitlines()[0]
            title = first_line.lstrip("#").strip()
            chunks.append({
                "source": doc["source"],
                "section": title,
                "text": part,
            })
    return chunks



def embed_chunks(chunks):
    model = TextEmbedding(model_name=EMBED_MODEL)
    texts = [c["text"] for c in chunks]
    vectors = list(model.embed(texts))
    for chunk, vector in zip(chunks, vectors):
        chunk["vector"] = vector
    return chunks



def store_chunks(chunks):
    dim = len(chunks[0]["vector"])
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            cur.execute("DROP TABLE IF EXISTS documents;")
            cur.execute(f"""
                CREATE TABLE documents (
                    id SERIAL PRIMARY KEY,
                    source TEXT,
                    section TEXT,
                    content TEXT,
                    embedding VECTOR({dim})
                );
            """)
            for c in chunks:
                vec = list(map(float, c["vector"]))
                cur.execute(
                    "INSERT INTO documents (source, section, content, embedding) VALUES (%s, %s, %s, %s);",
                    (c["source"], c["section"], c["text"], vec),
                )
        conn.commit()
    print(f"{len(chunks)} chunks stockés dans la base.")



if __name__ == "__main__":
    docs = load_documents()
    chunks = split_into_chunks(docs)
    chunks = embed_chunks(chunks)
    store_chunks(chunks)