"""
Embedding test - Semantic similarity demo
"""

from sentence_transformers import SentenceTransformer


def show_embeddings():
    print("\n" + "=" * 60)
    print("🧪 EMBEDDING TEST - Semantic Similarity")
    print("=" * 60)

    # Model yükle (ilk seferde indirecek ~90MB)
    print("\n📥 Loading embedding model...")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    print("✅ Model loaded!")

    # Test sentences
    sentences = [
        "How do I manage state in React?",  # Soru
        "useState hook is used for state management",  # Cevap 1
        "Python list comprehensions are faster",  # İlgisiz
        "React hooks like useState and useEffect",  # Cevap 2
        "Git merge conflicts can be resolved",  # İlgisiz
    ]

    # Embed
    print("\n🔢 Creating embeddings...")
    embeddings = model.encode(sentences)
    print(f"✅ Created {len(embeddings)} embeddings")
    print(f"   Vector size: {len(embeddings[0])} dimensions")

    # Similarity hesapla (cosine similarity)
    from sklearn.metrics.pairwise import cosine_similarity

    query = embeddings[0].reshape(1, -1)  # İlk cümle (soru)
    similarities = cosine_similarity(query, embeddings)[0]

    # Sonuçları yazdır
    print("\n" + "=" * 60)
    print("🎯 SIMILARITY SCORES (Query: 'How do I manage state in React?')")
    print("=" * 60)

    for i, (sent, score) in enumerate(zip(sentences, similarities)):
        emoji = "🔥" if score > 0.5 else "❄️"
        print(f"\n{emoji} Score: {score:.3f}")
        print(f"   Text: {sent[:60]}...")

    # En alakalı 3 sonuç
    top_indices = similarities.argsort()[-4:-1][::-1]  # Kendisi hariç top 3

    print("\n" + "=" * 60)
    print("🏆 TOP 3 MOST RELEVANT:")
    print("=" * 60)
    for rank, idx in enumerate(top_indices, 1):
        print(f"\n{rank}. Score: {similarities[idx]:.3f}")
        print(f"   {sentences[idx]}")

    print("\n✅ Test complete!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    show_embeddings()
