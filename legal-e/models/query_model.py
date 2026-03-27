import os
import re
from collections import Counter
from typing import List, Tuple

from models.vector_store import VectorStore
from utils.extract_text import extract_text_from_file


STOPWORDS = {
    "the", "a", "an", "and", "or", "to", "of", "in", "on", "at", "for", "with", "by", "from",
    "is", "are", "was", "were", "be", "been", "being", "this", "that", "these", "those", "it",
    "as", "if", "then", "than", "about", "into", "over", "under", "between", "during", "after",
    "before", "what", "which", "who", "whom", "whose", "when", "where", "why", "how", "can", "could",
    "would", "should", "do", "does", "did", "have", "has", "had", "will", "shall", "may", "might",
    "please", "tell", "explain", "me"
}


def _normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _clean_sentence(text: str) -> str:
    text = _normalize_space(text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"\b([a-z])([A-Z]{2,})\b", lambda m: m.group(1).upper() + m.group(2).lower(), text)
    text = re.sub(r"^[^A-Za-z]+", "", text)
    text = re.sub(r"\bagr$", "agree", text, flags=re.IGNORECASE)
    text = re.sub(r"\bconfidentia\b", "confidential", text, flags=re.IGNORECASE)
    if text.isupper():
        text = text.capitalize()
    elif len(text) > 2 and text[:2].isalpha() and text[1:].isupper():
        text = text.capitalize()
    return text


def _split_sentences(text: str) -> List[str]:
    candidates = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [_clean_sentence(s) for s in candidates if len(_clean_sentence(s)) >= 15]


def _tokenize(text: str) -> List[str]:
    return [
        t for t in re.findall(r"\w+", (text or "").lower())
        if len(t) > 2 and t not in STOPWORDS
    ]


def _score_sentence(sentence: str, question: str) -> float:
    q_tokens = _tokenize(question)
    if not q_tokens:
        return 0.0

    sent_tokens = _tokenize(sentence)
    if not sent_tokens:
        return 0.0

    q_counter = Counter(q_tokens)
    s_counter = Counter(sent_tokens)

    overlap = 0.0
    for tok, q_count in q_counter.items():
        overlap += min(q_count, s_counter.get(tok, 0))

    q_unique = max(1, len(set(q_tokens)))
    coverage = overlap / q_unique
    density = overlap / max(1, len(sent_tokens))
    dense_bonus = min(len(sentence) / 300.0, 1.0) * 0.05
    return (0.75 * coverage) + (0.25 * density) + dense_bonus


def _rerank_contexts(question: str, contexts: List[str]) -> List[Tuple[str, float]]:
    scored = []
    for ctx in contexts:
        sentences = _split_sentences(ctx)
        if not sentences:
            continue
        best = max(_score_sentence(s, question) for s in sentences)
        scored.append((ctx, best))

    scored.sort(key=lambda x: x[1], reverse=True)
    if not scored:
        return []

    top_score = scored[0][1]
    min_score = max(0.08, top_score * 0.45)
    return [(ctx, score) for ctx, score in scored if score >= min_score]


def _extractive_sentences(question: str, contexts: List[str]) -> List[str]:
    sentence_pool = []
    for chunk in contexts:
        sentence_pool.extend(_split_sentences(chunk))

    if not sentence_pool:
        return []

    ranked = sorted(
        ((s, _score_sentence(s, question)) for s in sentence_pool),
        key=lambda x: x[1],
        reverse=True,
    )

    if not ranked or ranked[0][1] < 0.08:
        return []

    selected = []
    min_sentence_score = max(0.05, ranked[0][1] * 0.45)
    for sentence, score in ranked:
        if score < min_sentence_score:
            break
        if sentence not in selected:
            selected.append(sentence)
        if len(selected) == 5:
            break
    return selected


def _is_party_question(question: str) -> bool:
    lowered = question.lower()
    compact = re.sub(r"[^a-z]", "", lowered)
    question_tokens = set(re.findall(r"[a-z]+", lowered))

    phrase_match = any(phrase in lowered for phrase in [
        "party involved", "parties involved", "who are the parties", "which parties",
        "who is involved", "who are involved", "name the parties", "identify the parties"
    ])
    token_match = "parties" in question_tokens or "party" in question_tokens
    involved_match = "involved" in question_tokens or "partiesinvolved" in compact
    role_match = "between" in question_tokens and token_match

    return phrase_match or (token_match and (involved_match or role_match or "who" in question_tokens))


def _is_date_question(question: str) -> bool:
    lowered = question.lower()
    question_tokens = set(re.findall(r"[a-z]+", lowered))

    date_keywords = {
        "date", "dates", "dated", "deadline", "deadlines", "effective",
        "expiry", "expiration", "commencement", "due", "calendar"
    }

    phrase_match = any(phrase in lowered for phrase in [
        "what are the dates", "dates present", "what dates", "find the dates",
        "identify the dates", "list the dates", "show me the dates",
        "effective date", "start date", "end date", "termination date", "expiry date", "due date"
    ])

    # Avoid routing generic "when" questions to the date extractor unless they ask explicitly for a date.
    token_match = bool(question_tokens & date_keywords)

    return phrase_match or token_match


def _extractive_short_answer(question: str, contexts: List[str]) -> str:
    selected = _extractive_sentences(question, contexts)
    if not selected:
        return ""

    q_tokens = set(_tokenize(question))
    candidates = []
    for sentence in selected:
        sent = _clean_sentence(sentence)
        if not sent:
            continue
        # Skip clause headings like "Confidentiality" that are not actual answers.
        if len(sent.split()) <= 3 and not re.search(r"[.!?]$", sent):
            continue
        if _looks_like_fragment(sent):
            continue

        s_tokens = set(_tokenize(sent))
        overlap = len(q_tokens & s_tokens) / max(1, len(q_tokens))
        quality = 0.0
        quality += overlap
        quality += min(len(sent.split()) / 20.0, 0.4)
        if re.search(r"\b(terminate|termination|confidential|liability|indemnity|payment|obligation)\b", sent, flags=re.IGNORECASE):
            quality += 0.15
        if re.match(r"^(for|with|by|unless|and)\b", sent, flags=re.IGNORECASE):
            quality -= 0.25
        if overlap >= 0.15 or len(sent.split()) >= 8:
            candidates.append((quality, sent))

    if candidates:
        candidates.sort(reverse=True, key=lambda x: x[0])
        finalized = _finalize_answer(candidates[0][1])
        if finalized:
            return finalized

    # Last-resort fallback: return the first non-empty cleaned sentence.
    for sentence in selected:
        finalized = _finalize_answer(sentence)
        if finalized and not (len(finalized.split()) <= 3 and not re.search(r"[.!?]$", finalized)):
            return finalized

    return ""


def _retrieve_semantic_contexts(question: str, raw_text: str, top_k: int = 6) -> List[str]:
    """Retrieve semantically relevant chunks and rerank by question-token coverage."""
    try:
        vs = VectorStore()
        vs.build_index_from_text(raw_text)
        scored = vs.hybrid_search_with_scores(question, top_k=max(8, top_k + 3))
    except Exception as e:
        print(f"[DEBUG] Semantic retrieval failed: {e}")
        return [raw_text]

    if not scored:
        return [raw_text]

    q_tokens = set(_tokenize(question))
    rescored = []
    for base_score, chunk in scored:
        c_tokens = set(_tokenize(chunk))
        coverage = len(q_tokens & c_tokens) / max(1, len(q_tokens))
        final_score = (0.7 * float(base_score)) + (0.3 * coverage)
        rescored.append((final_score, chunk, coverage))

    rescored.sort(reverse=True, key=lambda x: x[0])

    selected = []
    seen = set()
    for score, chunk, coverage in rescored:
        norm = _normalize_space(chunk)
        if not norm or norm in seen:
            continue
        # Keep high-confidence chunks, and allow a couple medium-confidence chunks.
        if coverage < 0.08 and len(selected) >= 3:
            continue
        selected.append(chunk)
        seen.add(norm)
        if len(selected) >= top_k:
            break

    if not selected:
        selected = [rescored[0][1]]

    return selected


def _is_answer_relevant(question: str, answer: str) -> bool:
    if not answer:
        return False
    if answer.lower() == "the information is not available in the document.":
        return True

    q_tokens = set(_tokenize(question))
    a_tokens = set(_tokenize(answer))
    if not q_tokens or not a_tokens:
        return False

    overlap = len(q_tokens & a_tokens) / max(1, len(q_tokens))
    # Relax threshold for very short factual answers.
    if len(answer.split()) <= 6:
        return overlap >= 0.12
    return overlap >= 0.18


def _is_address_question(question: str) -> bool:
    lowered = (question or "").lower()
    keywords = [
        "address",
        "registered office",
        "registered office address",
        "office address",
        "location",
        "where is",
        "where located",
    ]
    return any(k in lowered for k in keywords)


def _is_payment_question(question: str) -> bool:
    lowered = (question or "").lower()
    payment_keywords = [
        "payment",
        "total payment",
        "amount",
        "consideration",
        "price",
        "fee",
        "payment schedule",
        "schedule for payment",
        "installment",
        "milestone",
    ]
    return any(k in lowered for k in payment_keywords)


def _is_governing_law_question(question: str) -> bool:
    lowered = (question or "").lower()
    keys = [
        "governing law",
        "which law governs",
        "law governs",
        "governed by",
        "applicable law",
        "jurisdiction law",
    ]
    return any(k in lowered for k in keys)


def _is_start_duration_question(question: str) -> bool:
    lowered = (question or "").lower()
    has_start = any(k in lowered for k in ["when does", "start", "effective date", "commence", "begin"])
    has_duration = any(k in lowered for k in ["duration", "term", "period", "how long", "end date", "until"])
    return has_start and has_duration


def _is_termination_question(question: str) -> bool:
    lowered = (question or "").lower()
    keys = [
        "terminate",
        "termination",
        "cancel agreement",
        "end agreement",
        "exit agreement",
        "notice period",
    ]
    return any(k in lowered for k in keys)


def _sanitize_field_value(value: str) -> str:
    value = _normalize_space(value).strip(" ,;:-")

    # Remove trailing fragments like '- Ravi Kumar ("Client")'
    value = re.sub(
        r"\s*[-,]\s*[A-Za-z][A-Za-z .&]{1,80}\s*\(\s*[\"'\u201c\u201d]?(client|service provider|disclosing party|receiving party|first party|second party|seller|buyer|landlord|tenant|employer|employee)[\"'\u201c\u201d]?\s*\).*$",
        "",
        value,
        flags=re.IGNORECASE,
    )

    # Remove trailing role labels and numbering artifacts
    value = re.sub(
        r"\s*[\"'\u201c\u201d]?\(?(client|service provider|disclosing party|receiving party|first party|second party|seller|buyer|landlord|tenant|employer|employee)\)?[\"'\u201c\u201d]?\s*\d*\s*$",
        "",
        value,
        flags=re.IGNORECASE,
    )
    return value.strip(" ,;:-")


def _extract_governing_law(raw_text: str) -> str:
    text = _normalize_space(raw_text)
    patterns = [
        r"governed\s+by\s+the\s+laws\s+of\s+([^.;\n]+)",
        r"governing\s+law\s*(?:is|:)?\s*([^.;\n]+)",
        r"applicable\s+law\s*(?:is|:)?\s*([^.;\n]+)",
        r"jurisdiction\s*(?:is|:)?\s*([^.;\n]+)",
    ]
    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            value = _sanitize_field_value(m.group(1))
            value = re.split(r"\s+(?:and\s+subject\s+to|subject\s+to|courts?\s+at)\b", value, maxsplit=1, flags=re.IGNORECASE)[0].strip(" ,;:-")
            if value:
                # Prefer natural legal phrasing.
                if not value.lower().startswith("laws of") and "law" not in value.lower():
                    return f"Laws of {value}"
                return value
    return ""


def _extract_start_date(raw_text: str) -> str:
    text = _normalize_space(raw_text)
    patterns = [
        r"(?:effective\s+date|commencement\s+date|start\s+date)\s*(?:is|:)?\s*([^.;\n]+)",
        r"(?:this\s+agreement\s+)?(?:shall\s+)?(?:commence|start(?:s)?)\s+(?:on\s+)?([^.;\n]+)",
    ]
    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            value = _normalize_space(m.group(1)).strip(" ,;:-")
            value = re.split(r"\s+(?:and\s+shall\s+remain|for\s+a\s+period|unless\s+terminated)", value, maxsplit=1, flags=re.IGNORECASE)[0]
            if value:
                return value

    # Fallback: earliest detected date.
    dates = _extract_dates(raw_text)
    return dates[0] if dates else ""


def _extract_duration(raw_text: str) -> str:
    text = _normalize_space(raw_text)
    patterns = [
        r"(?:for\s+a\s+period\s+of|term\s+of|duration\s+of)\s+([^.;\n]+)",
        r"(?:shall\s+continue\s+until|valid\s+until|expires\s+on|end\s+date\s*(?:is|:)?|termination\s+date\s*(?:is|:)?)\s*([^.;\n]+)",
        r"from\s+([^.;\n]+?)\s+to\s+([^.;\n]+)",
    ]

    for i, pat in enumerate(patterns):
        m = re.search(pat, text, flags=re.IGNORECASE)
        if not m:
            continue
        if i == 2 and m.lastindex and m.lastindex >= 2:
            return f"from {m.group(1).strip()} to {m.group(2).strip()}"
        value = _normalize_space(m.group(1)).strip(" ,;:-")
        value = re.sub(r"^(?:this\s+agreement\s+shall\s+be\s+|this\s+agreement\s+is\s+)", "", value, flags=re.IGNORECASE)
        value = re.split(r"\s+(?:unless\s+terminated|subject\s+to)\b", value, maxsplit=1, flags=re.IGNORECASE)[0]
        if value:
            return value

    return ""


def _extract_start_duration_answer(raw_text: str) -> str:
    start_date = _extract_start_date(raw_text)
    duration = _extract_duration(raw_text)

    if start_date and duration:
        return f"Start date: {start_date}; Duration: {duration}."
    if start_date:
        return f"Start date: {start_date}."
    if duration:
        return f"Duration: {duration}."
    return ""


def _extract_termination_answer(raw_text: str) -> str:
    text = _normalize_space(raw_text)
    patterns = [
        r"either\s+party\s+may\s+terminate[^.;\n]*?(?:with|upon)\s+([^.;\n]+?)\s+notice",
        r"terminated\s+earlier\s+by\s+either\s+party\s+with\s+([^.;\n]+?)\s+notice",
        r"termination\s*(?:clause|terms)?\s*(?:is|:)?\s*([^.;\n]+)",
    ]
    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if not m:
            continue
        value = _sanitize_field_value(m.group(1))
        if value:
            if "notice" not in value.lower() and re.search(r"\b(day|days|month|months|week|weeks)\b", value, flags=re.IGNORECASE):
                value = f"{value} notice"
            return f"Either party may terminate the agreement with {value}."

    # Fallback phrase extraction
    m = re.search(r"(either\s+party\s+[^.;\n]{0,140}terminate[^.;\n]*)", text, flags=re.IGNORECASE)
    if m:
        return _clean_sentence(m.group(1)).strip(" ,;:-")

    return ""


def _extract_registered_address(raw_text: str, question: str) -> str:
    text = _normalize_space(raw_text)
    q = (question or "").lower()

    role = None
    role_map = {
        "service provider": "service provider",
        "client": "client",
        "disclosing party": "disclosing party",
        "receiving party": "receiving party",
        "first party": "first party",
        "second party": "second party",
        "employer": "employer",
        "employee": "employee",
        "seller": "seller",
        "buyer": "buyer",
        "landlord": "landlord",
        "tenant": "tenant",
    }
    for k, v in role_map.items():
        if k in q:
            role = v
            break

    cut_after = r"(?=\.|\n|,\s*(?:hereinafter|and\s+collectively|which\s+expression|for\s+the\s+purpose|whereas|liability|indemnity|governing\s+law))"

    patterns = []
    if role:
        patterns.extend([
            rf"{re.escape(role)}[^.\n]{{0,120}}?registered\s+office(?:\s+address)?\s*(?:at|is|:)?\s*(.+?){cut_after}",
            rf"\(\s*\"?{re.escape(role)}\"?\s*\)[^.\n]{{0,120}}?registered\s+office(?:\s+address)?\s*(?:at|is|:)?\s*(.+?){cut_after}",
        ])

    patterns.extend([
        rf"registered\s+office\s+address\s*(?:of\s+the\s+{re.escape(role)}\s*)?(?:at|is|:)?\s*(.+?){cut_after}" if role else rf"registered\s+office\s+address\s*(?:at|is|:)?\s*(.+?){cut_after}",
        rf"registered\s+office\s*(?:at|is|:)?\s*(.+?){cut_after}",
    ])

    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if not m:
            continue
        address = _clean_sentence(m.group(1))
        address = re.sub(r"\s*(?:the\s+service\s+provider|the\s+client|liability|indemnity).*$", "", address, flags=re.IGNORECASE)
        address = _sanitize_field_value(address)
        if len(address) >= 6:
            return address

    # Fallback: line-based scan for OCR text where line breaks are noisy
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    for i, ln in enumerate(lines):
        lnl = ln.lower()
        if "registered office" not in lnl:
            continue
        if role and role not in lnl:
            window = " ".join(lines[max(0, i - 1): min(len(lines), i + 3)]).lower()
            if role not in window:
                continue

        merged = " ".join(lines[i:min(len(lines), i + 3)])
        merged = _normalize_space(merged)
        m = re.search(r"registered\s+office(?:\s+address)?\s*(?:at|is|:)?\s*(.+)", merged, flags=re.IGNORECASE)
        if m:
            address = _clean_sentence(m.group(1))
            address = re.split(r"\.|,\s*(?:hereinafter|and\s+collectively|which\s+expression|whereas|liability)", address, maxsplit=1, flags=re.IGNORECASE)[0]
            address = _sanitize_field_value(address)
            if len(address) >= 6:
                return address

    return ""


def _extract_payment_amount(raw_text: str) -> str:
    text = _normalize_space(raw_text)

    labelled_patterns = [
        r"(?:total\s+payment|contract\s+value|total\s+consideration|purchase\s+price|payment\s+amount)\s*(?:is|:|=)?\s*(?:INR|Rs\.?|₹|USD|\$)?\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)",
        r"(?:INR|Rs\.?|₹|USD|\$)\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)",
    ]
    for pat in labelled_patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            val = m.group(1).strip()
            prefix_match = re.search(r"(INR|Rs\.?|₹|USD|\$)", m.group(0), flags=re.IGNORECASE)
            prefix = prefix_match.group(1) if prefix_match else ""
            return _sanitize_field_value(f"{prefix} {val}".strip())

    return ""


def _extract_payment_schedule(raw_text: str) -> str:
    lines = [_normalize_space(ln) for ln in raw_text.splitlines() if _normalize_space(ln)]
    combined = "\n".join(lines)

    # Prefer explicit schedule labels first.
    explicit_patterns = [
        r"(?:payment\s+schedule|schedule\s+for\s+payment|mode\s+of\s+payment|payment\s+terms)\s*(?:is|:)?\s*(.+)",
    ]
    for pat in explicit_patterns:
        for ln in lines:
            m = re.search(pat, ln, flags=re.IGNORECASE)
            if m:
                schedule = m.group(1)
                schedule = re.split(r"\.|;", schedule, maxsplit=1)[0]
                schedule = _sanitize_field_value(schedule)
                if len(schedule) >= 4:
                    return schedule

    # Fallback schedule phrases from full text.
    phrase_patterns = [
        r"\b(?:monthly|quarterly|annually|weekly|bi-weekly|in\s+installments)\b",
        r"\bwithin\s+\d+\s+(?:day|days|week|weeks|month|months)\b",
        r"\b(?:on|by)\s+or\s+before\s+the\s+\d{1,2}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?each\s+month\b",
        r"\b(?:advance|arrears)\b",
        r"\b(?:milestone[-\s]?based|upon\s+delivery|upon\s+completion)\b",
    ]
    found = []
    for pat in phrase_patterns:
        hits = re.findall(pat, combined, flags=re.IGNORECASE)
        for h in hits:
            v = _sanitize_field_value(h)
            if v and v.lower() not in [x.lower() for x in found]:
                found.append(v)
    if found:
        return ", ".join(found[:2])

    return ""


def _extract_payment_answer(raw_text: str, question: str) -> str:
    q = (question or "").lower()
    ask_total = any(k in q for k in ["total payment", "how much", "amount", "price", "consideration", "fee"])
    ask_schedule = any(k in q for k in ["schedule", "installment", "when", "payment terms", "payment schedule"])

    total = _extract_payment_amount(raw_text)
    schedule = _extract_payment_schedule(raw_text)

    if ask_total and ask_schedule:
        if total and schedule:
            return f"Total payment: {total}; Payment schedule: {schedule}."
        if total:
            return f"Total payment: {total}."
        if schedule:
            return f"Payment schedule: {schedule}."
        return ""

    if ask_total:
        return total
    if ask_schedule:
        return schedule

    # Generic payment question fallback.
    if total and schedule:
        return f"Total payment: {total}; Payment schedule: {schedule}."
    return total or schedule


def _extract_dates(raw_text: str) -> List[str]:
    patterns = [
        r"\b(?:0?[1-9]|[12][0-9]|3[01])[/-](?:0?[1-9]|1[0-2])[/-](?:\d{2}|\d{4})\b",
        r"\b(?:0?[1-9]|1[0-2])[/-](?:0?[1-9]|[12][0-9]|3[01])[/-](?:\d{2}|\d{4})\b",
        r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b",
        r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
        r"\b(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2},\s+\d{4}\b",
        r"\b(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{4}\b",
        r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
    ]

    matches = []
    for pattern in patterns:
        for match in re.findall(pattern, raw_text, flags=re.IGNORECASE):
            cleaned = _clean_sentence(match)
            if cleaned and cleaned not in matches:
                matches.append(cleaned)
    return matches[:5]


def _extract_date_answer(raw_text: str) -> str:
    dates = _extract_dates(raw_text)
    if not dates:
        return "The information is not available in the document."

    if len(dates) == 1:
        return dates[0]

    return ", ".join(dates[:3])


def _extract_party_answer(raw_text: str, sentences: List[str]) -> str:
    bullet_role_pattern = re.compile(
    r"^\s*[-*\u2022]\s*([^\(\n]+?)\s*\(\s*[\"'\u201c\u201d]?"
        r"(service provider|client|disclosing party|receiving party|first party|second party|employer|employee)"
        r"[\"'\u201c\u201d]?\s*\)",
        re.IGNORECASE,
    )

    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    between_idx = next((i for i, ln in enumerate(lines) if "between" in ln.lower()), -1)

    if between_idx != -1:
        party_names = []
        for ln in lines[between_idx + 1:between_idx + 8]:
            m = bullet_role_pattern.match(ln)
            if not m:
                continue

            party_name = _clean_sentence(m.group(1).strip(" ,.-"))
            party_name = re.sub(
                r"\s+(having|with\s+registered\s+office|registered\s+office|residing|located|addressed)\b.*$",
                "",
                party_name,
                flags=re.IGNORECASE,
            ).strip(" ,.-")

            if party_name and party_name not in party_names:
                party_names.append(party_name)

            if len(party_names) >= 2:
                break

        if len(party_names) >= 2:
            return f"{party_names[0]} and {party_names[1]}"

    role_hits = []
    for role in ["Disclosing Party", "Receiving Party", "First Party", "Second Party", "Employer", "Employee"]:
        if role.lower() in raw_text.lower() and role not in role_hits:
            role_hits.append(role)

    between_match = re.search(
        r"between\s+(.{2,120}?)\s+and\s+(.{2,120}?)(?:[,.\n]|\s+dated\s+|\s+effective)",
        raw_text,
        re.IGNORECASE,
    )
    if between_match:
        first_party = _clean_sentence(between_match.group(1).strip(" ,.-"))
        second_party = _clean_sentence(between_match.group(2).strip(" ,.-"))
        return f"{first_party} and {second_party}"

    if len(role_hits) >= 2:
        return f"{role_hits[0]} and {role_hits[1]}"
    if len(role_hits) == 1:
        return role_hits[0]
    if sentences:
        return _clean_sentence(sentences[0])
    return ""


def _looks_like_fragment(text: str) -> bool:
    lowered = text.lower()
    if len(text) < 35:
        return True
    if text.endswith((":", ",")):
        return True
    bad_markers = ["now, therefore", "whereas", "disclosure to third parties", "use of confidential information"]
    return any(marker in lowered for marker in bad_markers) and not text.endswith(".")


def _sentence_to_answer(sentence: str) -> str:
    sentence = _clean_sentence(sentence)
    if not sentence:
        return ""

    lowered = sentence.lower()
    if lowered.startswith("the receiving party agrees to"):
        return f"The document states that {sentence[4:].lower()}"
    if lowered.startswith("the disclosing party"):
        return sentence
    if lowered.startswith("whereas"):
        return sentence
    return sentence


def _compose_answer(question: str, raw_text: str, sentences: List[str]) -> str:
    if not sentences and not _is_party_question(question):
        if _is_date_question(question):
            return _extract_date_answer(raw_text)
        return ""

    if _is_party_question(question):
        return _extract_party_answer(raw_text, sentences)

    if _is_date_question(question):
        return _extract_date_answer(raw_text)

    if not sentences:
        return ""

    cleaned_sentences = [s for s in (_sentence_to_answer(s) for s in sentences) if s]

    if not cleaned_sentences:
        cleaned_sentences = [_sentence_to_answer(sentences[0])]

    if not cleaned_sentences:
        return ""

    lead = cleaned_sentences[0]
    return f"{lead}"


def _extractive_answer(question: str, contexts: List[str]) -> str:
    selected = _extractive_sentences(question, contexts)
    if not selected:
        return ""
    return "\n".join(f"- {s}" for s in selected)


def _llm_answer(question: str, contexts: List[str]) -> str:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return ""

    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        joined_context = "\n\n".join(contexts[:6])
        prompt = f"""You are a legal document Q&A assistant. Answer ONLY based on the provided document excerpts.

RULES:
1. Extract the exact answer from the document text provided below
2. Quote or paraphrase directly from the document - do not infer or assume
3. If the exact answer is not found, respond only with: "The information is not available in the document."
4. Keep your answer concise, clear, and factual
5. Do not add explanations, context, or related information unless asked
6. Provide complete answers - if the document mentions multiple related items, include all of them
7. Answer the FULL question - if it asks for multiple things (e.g., "what and when"), provide all parts

Question: {question}

Document Text:
{joined_context}

Answer (return only the final answer text):""".strip()

        resp = model.generate_content(prompt)
        text = _normalize_space(getattr(resp, "text", ""))
        return text
    except Exception as e:
        print(f"[DEBUG] LLM error: {e}")
        return ""


def _finalize_answer(text: str) -> str:
    if not text:
        return ""

    text = re.split(r"\bEvidence\s*:", text, maxsplit=1, flags=re.IGNORECASE)[0]
    text = text.replace("\n", " ")
    text = re.sub(r"\s*[-*]\s+", " ", text)
    text = _clean_sentence(text)

    if text.lower() == "the information is not available in the document.":
        return text

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    cleaned = []
    for sentence in sentences:
        sentence = _clean_sentence(sentence)
        if sentence and sentence not in cleaned:
            cleaned.append(sentence)
        if len(cleaned) == 1:
            break

    if not cleaned:
        cleaned = [_clean_sentence(text)]

    result = " ".join(cleaned[:1]).strip()
    result = _sanitize_field_value(result)
    return result if result else ""


def _ensure_period(text: str) -> str:
    text = _normalize_space(text)
    if not text:
        return ""
    if text.endswith((".", "!", "?")):
        return text
    return f"{text}."


def _is_list_style_question(question: str) -> bool:
    lowered = (question or "").lower()
    list_phrases = [
        "who are", "what are", "which are", "list", "include", "included",
        "mentioned", "present", "all", "show"
    ]
    return any(p in lowered for p in list_phrases)


def _format_answer_for_question(question: str, answer: str) -> str:
    answer = _normalize_space(answer)
    if not answer:
        return ""

    if answer.lower() == "the information is not available in the document.":
        return answer

    if _is_party_question(question):
        if answer.lower().startswith("the parties"):
            return _ensure_period(answer)
        return f"The parties included in this contract are {answer}."

    if _is_date_question(question):
        q = (question or "").lower()
        if "effective" in q:
            return f"The effective date in this contract is {answer}."
        if "start" in q or "commence" in q:
            return f"The start date in this contract is {answer}."
        if "end" in q or "expiry" in q or "expiration" in q:
            return f"The end date in this contract is {answer}."
        return f"The dates mentioned in this contract are {answer}."

    if _is_payment_question(question):
        return f"The payment terms in this contract are { _ensure_period(answer).rstrip('.') }."

    if _is_governing_law_question(question):
        return f"The governing law mentioned in this contract is {answer}."

    if _is_start_duration_question(question):
        return f"The contract start and duration details are: { _ensure_period(answer).rstrip('.') }."

    if _is_termination_question(question):
        return f"The termination terms in this contract are: { _ensure_period(answer).rstrip('.') }."

    if _is_address_question(question):
        return f"The registered address mentioned in this contract is {answer}."

    if _is_list_style_question(question):
        return f"According to this contract, { _ensure_period(answer).rstrip('.') }."

    if answer.lower().startswith("according to"):
        return _ensure_period(answer)
    return f"According to this contract, { _ensure_period(answer).rstrip('.') }."


def answer_query(question: str, file_path: str) -> str:
    """Return a document-grounded answer for a user question."""
    try:
        question = _normalize_space(question)
        if not question:
            return "Please provide a question."

        raw_text, error = extract_text_from_file(file_path)
        if error:
            return error

        if not raw_text or len(raw_text.strip()) < 20:
            return "The uploaded document appears empty or unreadable."

        print(f"[DEBUG] Processing question: {question}")
        print(f"[DEBUG] Document length: {len(raw_text)} chars")

        # Route specialized question types through their custom extractors
        if _is_address_question(question):
            print("[DEBUG] Detected as address question")
            extracted_address = _extract_registered_address(raw_text, question)
            if extracted_address:
                return _format_answer_for_question(question, extracted_address)
            return "The information is not available in the document."

        if _is_payment_question(question):
            print("[DEBUG] Detected as payment question")
            payment_answer = _extract_payment_answer(raw_text, question)
            if payment_answer:
                finalized = _finalize_answer(payment_answer)
                return _format_answer_for_question(question, finalized) if finalized else "The information is not available in the document."

        if _is_governing_law_question(question):
            print("[DEBUG] Detected as governing-law question")
            law_answer = _extract_governing_law(raw_text)
            if law_answer:
                return _format_answer_for_question(question, law_answer)
            return "The information is not available in the document."

        if _is_start_duration_question(question):
            print("[DEBUG] Detected as start-duration question")
            sd_answer = _extract_start_duration_answer(raw_text)
            if sd_answer:
                return _format_answer_for_question(question, sd_answer)
            return "The information is not available in the document."

        if _is_termination_question(question):
            print("[DEBUG] Detected as termination question")
            term_answer = _extract_termination_answer(raw_text)
            if term_answer:
                return _format_answer_for_question(question, term_answer)
            return "The information is not available in the document."

        if _is_date_question(question):
            print("[DEBUG] Detected as date question")
            answer = _extract_date_answer(raw_text)
            finalized = _finalize_answer(answer)
            return _format_answer_for_question(question, finalized) if finalized else "The information is not available in the document."

        if _is_party_question(question):
            print("[DEBUG] Detected as party question")
            sentences = _split_sentences(raw_text)
            answer = _extract_party_answer(raw_text, sentences)
            if answer:
                finalized = _finalize_answer(answer)
                return _format_answer_for_question(question, finalized) if finalized else "The information is not available in the document."
            return "The information is not available in the document."

        # For all other questions: robust semantic retrieval + grounded LLM.
        print("[DEBUG] Question does not match specialized patterns - using semantic retrieval + LLM")
        top_chunks = _retrieve_semantic_contexts(question, raw_text, top_k=6)
        print(f"[DEBUG] Retrieved {len(top_chunks)} reranked semantic chunks")

        # First attempt: short extractive answer from retrieved chunks (fast and precise).
        extractive = _extractive_short_answer(question, top_chunks)
        if extractive and _is_answer_relevant(question, extractive):
            print(f"[DEBUG] Using extractive answer: {extractive[:100]}")
            return _format_answer_for_question(question, extractive)

        # Second attempt: strict grounded LLM using retrieved contexts.
        llm_text = _llm_answer(question, top_chunks)
        llm_final = _finalize_answer(llm_text)
        print(f"[DEBUG] LLM answer: {llm_final[:100] if llm_final else 'empty'}")
        if llm_final and _is_answer_relevant(question, llm_final):
            return _format_answer_for_question(question, llm_final)

        # Third attempt: expand context window if the first LLM pass was low confidence.
        wider_chunks = _retrieve_semantic_contexts(f"{question} clause obligations terms", raw_text, top_k=8)
        llm_retry = _finalize_answer(_llm_answer(question, wider_chunks))
        print(f"[DEBUG] LLM retry answer: {llm_retry[:100] if llm_retry else 'empty'}")
        if llm_retry and _is_answer_relevant(question, llm_retry):
            return _format_answer_for_question(question, llm_retry)

        print("[DEBUG] LLM returned no answer, using fallback")
        return "The information is not available in the document."

    except Exception as e:
        print(f"[ERROR] Exception in answer_query: {str(e)}")
        import traceback
        traceback.print_exc()
        return f"⚠️ Error: {str(e)}"
