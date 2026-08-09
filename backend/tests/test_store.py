from app.store import VectorStore


def test_add_document_and_search_finds_relevant_chunk():
    store = VectorStore()
    store.add_document(
        "animals.txt",
        [
            "The cat sat on the mat and purred contentedly.",
            "Stock markets fluctuate based on investor sentiment.",
        ],
    )

    results = store.search("Tell me about cats", top_k=1)

    assert len(results) == 1
    chunk, score = results[0]
    assert "cat" in chunk.text.lower()


def test_search_on_empty_store_returns_nothing():
    store = VectorStore()
    assert store.search("anything") == []


def test_list_documents_groups_by_document():
    store = VectorStore()
    store.add_document("doc1.txt", ["chunk a", "chunk b"])
    store.add_document("doc2.txt", ["chunk c"])

    docs = store.list_documents()

    assert len(docs) == 2
    by_name = {d["name"]: d["chunks"] for d in docs}
    assert by_name["doc1.txt"] == 2
    assert by_name["doc2.txt"] == 1
