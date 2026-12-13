import json
import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
with open("chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)

client = chromadb.PersistentClient(path="vectordb")            # saved on disk
col = client.get_or_create_collection(
    name="treaties", metadata={"hnsw:space": "cosine"})        # HNSW index, cosine distance

texts = [c["text"] for c in chunks]
col.upsert(
    ids=[c["id"] for c in chunks],
    documents=texts,
    embeddings=model.encode(texts, normalize_embeddings=True).tolist(),
    metadatas=[{"treaty": c["treaty"], "countries": c["countries"],
                "article": c["article"], "title": c["title"], "page": c["page"]}
               for c in chunks],
)
print("stored:", col.count())

def search(question, countries=None, k=3):
    q = model.encode([question], normalize_embeddings=True).tolist()
    res = col.query(query_embeddings=q, n_results=k,
                    where={"countries": countries} if countries else None)
    for meta, dist in zip(res["metadatas"][0], res["distances"][0]):
        print(f"  {meta['treaty']} | Article {meta['article']} {meta['title']} "
              f"| page {meta['page']} | distance {dist:.2f}")

for q in ["How are royalties taxed?", "Who is a resident?", "Tax on dividends"]:
    print("\nQ:", q, "(India–UK)")
    search(q, countries="IN-GB")