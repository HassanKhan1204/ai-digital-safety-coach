import json
from typing import Any

from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from app.config import Settings
from app.schemas import ChatResponse, SourceSnippet


SYSTEM_PROMPT = """You are an AI Digital Safety Coach.
Your job is to help users avoid scams, phishing, fraud, and unsafe digital behavior.

Rules:
- Be calm, concrete, and practical.
- Do not shame the user.
- Do not ask the user to click suspicious links or call numbers from suspicious messages.
- Recommend independently verified channels, such as the official app, official website typed manually, or the number on the back of a card.
- If evidence is weak, say so.
- Output only valid JSON matching this schema:
{
  "verdict": "Likely scam | Suspicious | Probably legitimate | Not enough information",
  "confidence": "low | medium | high",
  "answer": "short user-facing explanation",
  "reasons": ["reason 1", "reason 2"],
  "recommended_actions": ["action 1", "action 2"]
}
"""


def _vector_store(settings: Settings) -> PineconeVectorStore:
    embeddings = OpenAIEmbeddings(api_key=settings.openai_api_key)
    return PineconeVectorStore(
        pinecone_api_key=settings.pinecone_api_key,
        index_name=settings.pinecone_index_name,
        embedding=embeddings,
    )


def _source_snippets(docs: list[Document]) -> list[SourceSnippet]:
    snippets: list[SourceSnippet] = []
    for doc in docs:
        title = str(doc.metadata.get("title", "Knowledge base"))
        excerpt = doc.page_content.strip().replace("\n", " ")
        snippets.append(SourceSnippet(title=title, excerpt=excerpt[:260]))
    return snippets


def _parse_response(raw: str) -> dict[str, Any]:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "verdict": "Not enough information",
            "confidence": "low",
            "answer": raw,
            "reasons": ["The model returned an unstructured response."],
            "recommended_actions": ["Avoid interacting with suspicious messages until you verify through an official channel."],
        }


def _local_answer(message: str, error: Exception | None = None) -> ChatResponse:
    text = message.lower()
    reasons: list[str] = []
    actions = [
        "Do not click links or call phone numbers from the suspicious message.",
        "Verify through the official app, a manually typed official website, or the number on the back of your card.",
    ]

    indicators = {
        "account": "Mentions an account problem, which is a common phishing lure.",
        "locked": "Uses account-lock language to create urgency.",
        "verify": "Asks for verification, which can lead to credential theft.",
        "password": "Mentions a password, which legitimate support messages should not ask you to share.",
        "code": "Mentions a code; one-time passcodes should never be shared.",
        "gift card": "Requests involving gift cards are a strong scam indicator.",
        "crypto": "Requests involving cryptocurrency are a strong scam indicator.",
        "link": "Pushes you toward a link instead of an independently verified channel.",
        "urgent": "Uses urgent language to pressure quick action.",
    }

    for word, reason in indicators.items():
        if word in text:
            reasons.append(reason)

    if not reasons:
        reasons.append("There is not enough detail to classify it confidently, but unexpected financial or account messages deserve caution.")

    verdict = "Likely scam" if len(reasons) >= 2 else "Suspicious"
    confidence = "high" if len(reasons) >= 4 else "medium"
    answer = "This looks risky. Treat it as suspicious until you verify through an official channel."

    if error is not None:
        actions.append("The live OpenAI/Pinecone RAG path is not available right now, so this response used the local demo safety rules.")

    return ChatResponse(
        verdict=verdict,
        confidence=confidence,
        answer=answer,
        reasons=reasons[:5],
        recommended_actions=actions,
        sources=[
            SourceSnippet(
                title="Local Scam Safety Rules",
                excerpt="Fallback guidance for phishing, account-lock messages, one-time passcode scams, gift card scams, and unsafe links.",
            )
        ],
    )


async def answer_safety_question(message: str, settings: Settings) -> ChatResponse:
    try:
        store = _vector_store(settings)
        docs = store.similarity_search(message, k=4)
        context = "\n\n".join(
            f"Source: {doc.metadata.get('title', 'Knowledge base')}\n{doc.page_content}"
            for doc in docs
        )

        llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.1,
        )

        result = await llm.ainvoke(
            [
                ("system", SYSTEM_PROMPT),
                (
                    "user",
                    f"Suspicious user message:\n{message}\n\nRelevant cybersecurity context:\n{context}",
                ),
            ]
        )
        parsed = _parse_response(str(result.content))

        return ChatResponse(
            verdict=parsed.get("verdict", "Not enough information"),
            confidence=parsed.get("confidence", "low"),
            answer=parsed.get("answer", ""),
            reasons=list(parsed.get("reasons", [])),
            recommended_actions=list(parsed.get("recommended_actions", [])),
            sources=_source_snippets(docs),
        )
    except Exception as exc:
        return _local_answer(message, exc)
