"""Chunk pages, embed, and persist to Chroma."""
import json
import shutil

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import CHROMA_DIR, CHUNK_OVERLAP, CHUNK_SIZE, DATA_FILE, EMBED_MODEL


def get_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBED_MODEL)


def get_store() -> Chroma:
    return Chroma(persist_directory=CHROMA_DIR, embedding_function=get_embeddings(),
                  collection_metadata={"hnsw:space": "cosine"})


def build_index() -> int:
    with open(DATA_FILE, encoding="utf-8") as f:
        pages = json.load(f)
    docs = [Document(page_content=p["text"], metadata={"url": p["url"], "title": p["title"]})
            for p in pages]
    chunks = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP).split_documents(docs)

    shutil.rmtree(CHROMA_DIR, ignore_errors=True)
    Chroma.from_documents(chunks, get_embeddings(), persist_directory=CHROMA_DIR,
                          collection_metadata={"hnsw:space": "cosine"})
    return len(chunks)
