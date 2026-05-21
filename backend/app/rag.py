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
- Do not label ordinary receipts, statements, shipping confirmations, login alerts, newsletters, or no-action-needed notifications as scams unless they contain strong scam indicators.
- Treat requests for passwords, one-time codes, gift cards, cryptocurrency, remote access, or urgent link-based account recovery as much stronger evidence than generic account or notification language.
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
    actions: list[str]

    risk_indicators = [
        (4, ["password", "pin", "ssn", "social security"], "Asks for highly sensitive information, which legitimate messages should not request."),
        (4, ["gift card", "crypto", "bitcoin", "wire transfer"], "Requests unusual payment methods that are strongly associated with scams."),
        (4, ["remote access", "anydesk", "teamviewer"], "Mentions remote access software, a common tech-support scam tactic."),
        (3, ["one-time code", "verification code", "mfa code", "2fa code"], "Mentions a one-time code; those should never be shared."),
        (3, ["locked", "suspended", "restricted", "frozen"], "Uses account-lock or restriction language that can create urgency."),
        (3, ["click", "tap", "link", "verify your account", "restore access"], "Pushes action through a link or verification flow."),
        (2, ["urgent", "immediately", "within 24 hours", "final warning"], "Uses urgent language to pressure quick action."),
        (2, ["refund", "prize", "won", "claim"], "Mentions money, prizes, or claims that can be used as scam lures."),
        (1, ["account", "bank", "delivery", "package"], "Mentions a common scam topic, but this alone is not enough to call it a scam."),
    ]
    legitimate_indicators = [
        (3, ["no action is required", "no action needed", "for your records"], "Says no action is required, which lowers phishing risk."),
        (3, ["receipt", "invoice", "statement", "confirmation", "order number"], "Looks like a routine transactional email."),
        (2, ["you recently", "sign-in alert", "login alert", "security alert"], "Looks like a notification rather than a request for secrets."),
        (2, ["do not reply", "this mailbox is not monitored"], "Uses standard notification wording."),
        (2, ["unsubscribe", "preferences"], "Contains newsletter or account-preference language."),
    ]

    risk_score = 0
    legit_score = 0

    for weight, keywords, reason in risk_indicators:
        if any(keyword in text for keyword in keywords):
            risk_score += weight
            reasons.append(reason)

    legitimacy_reasons: list[str] = []
    for weight, keywords, reason in legitimate_indicators:
        if any(keyword in text for keyword in keywords):
            legit_score += weight
            legitimacy_reasons.append(reason)

    if not reasons:
        reasons.append("There is not enough detail to classify it confidently, but unexpected financial or account messages deserve caution.")

    adjusted_score = risk_score - legit_score

    if adjusted_score >= 6:
        verdict = "Likely scam"
        confidence = "high"
        answer = "This has multiple strong scam indicators. Treat it as unsafe unless you verify it through an official channel."
        actions = [
            "Do not click links or call phone numbers from the suspicious message.",
            "Verify through the official app, a manually typed official website, or the number on the back of your card.",
        ]
    elif adjusted_score >= 3:
        verdict = "Suspicious"
        confidence = "medium"
        answer = "This has some warning signs, but there is not enough evidence to call it definitely fraudulent."
        actions = [
            "Avoid using links or phone numbers from the message.",
            "Check the request through the official app or website if money, credentials, or account access are involved.",
        ]
    elif legit_score >= 3 and risk_score <= 3:
        verdict = "Probably legitimate"
        confidence = "medium"
        answer = "This looks more like a routine notification or transactional email than a phishing attempt."
        reasons = legitimacy_reasons[:3] or ["The message does not contain strong requests for secrets, payments, or urgent account recovery."]
        actions = [
            "You can keep it for your records.",
            "If it contains links, use the official app or manually typed website when you need to manage the account.",
        ]
    else:
        verdict = "Not enough information"
        confidence = "low"
        answer = "There is not enough evidence to make a strong call from this text alone."
        actions = [
            "Look for the sender address, full link domain, and whether it asks for money, passwords, or one-time codes.",
            "When unsure, verify through an official channel instead of replying or clicking.",
        ]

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
