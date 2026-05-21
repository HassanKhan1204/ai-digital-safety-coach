from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(BACKEND_DIR))

from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone, ServerlessSpec

from app.config import get_settings


def index_name(index) -> str:
    if hasattr(index, "name"):
        return index.name
    return index["name"]


def load_documents() -> list[Document]:
    kb_dir = BACKEND_DIR / "app" / "knowledge_base"
    docs: list[Document] = []
    for path in kb_dir.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        docs.append(Document(page_content=text, metadata={"title": path.stem.replace("_", " ").title()}))
    return docs


def ensure_index(settings) -> None:
    pc = Pinecone(api_key=settings.pinecone_api_key)
    existing = [index_name(index) for index in pc.list_indexes()]
    if settings.pinecone_index_name not in existing:
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=1536,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )


def main() -> None:
    load_dotenv(BACKEND_DIR.parent / ".env")
    settings = get_settings()
    ensure_index(settings)

    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=120)
    chunks = splitter.split_documents(load_documents())

    embeddings = OpenAIEmbeddings(api_key=settings.openai_api_key)

    PineconeVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        index_name=settings.pinecone_index_name,
    )
    print(f"Ingested {len(chunks)} knowledge base chunks into {settings.pinecone_index_name}.")


if __name__ == "__main__":
    main()
