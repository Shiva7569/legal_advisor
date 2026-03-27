import os
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

# Optional heavy deps - provide graceful fallbacks
try:
    import fitz  # PyMuPDF
except Exception:
    fitz = None

def _clean_text(text: str) -> str:
    text = (text or "").replace("\r", "\n")
    text = re.sub(r"WHEREAS.*?\.", "", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"NOW,\s*THEREFORE.*?\.", "", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _dedupe(items: List[str]) -> List[str]:
    seen = set()
    out: List[str] = []
    for item in items:
        key = re.sub(r"\s+", " ", item.strip().lower())
        if key and key not in seen:
            seen.add(key)
            out.append(item.strip())
    return out


def _split_sentences(text: str) -> List[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", normalized) if s.strip()]


def _chunk_text(text: str, chunk_chars: int = 3500, overlap: int = 350) -> List[str]:
    if not text:
        return []
    if len(text) <= chunk_chars:
        return [text]

    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_chars, len(text))
        chunk = text[start:end]
        if end < len(text):
            pivot = max(chunk.rfind("."), chunk.rfind(";"), chunk.rfind("\n"))
            if pivot > int(chunk_chars * 0.65):
                end = start + pivot + 1
                chunk = text[start:end]
        chunks.append(chunk.strip())
        if end >= len(text):
            break
        start = max(0, end - overlap)
    return [c for c in chunks if c]


def _extract_pdf_text(pdf_path: str) -> Tuple[str, Optional[str]]:
    if fitz is None:
        return "", "PyMuPDF (fitz) is not available."
    if not os.path.exists(pdf_path):
        return "", "PDF file not found."
    try:
        parts: List[str] = []
        doc = fitz.open(pdf_path)
        for page in doc:
            parts.append(page.get_text() or "")
        doc.close()
        text = "\n".join(parts).strip()
        if not text:
            return "", "No text found in uploaded document."
        return text, None
    except Exception as exc:
        return "", f"Error reading PDF: {str(exc)}"


def _extract_agreement_type(text: str) -> str:
    low = text.lower()
    head = low[:1800]

    scores = {
        "Employment Agreement": 0,
        "Non-Disclosure Agreement (NDA)": 0,
        "Service Agreement": 0,
        "Lease Agreement": 0,
        "Partnership Agreement": 0,
        "Purchase Agreement": 0,
    }

    # Strong title signals
    if "employment agreement" in head:
        scores["Employment Agreement"] += 8
    if "non-disclosure agreement" in head or re.search(r"\bnda\b", head):
        scores["Non-Disclosure Agreement (NDA)"] += 8
    if "service agreement" in head:
        scores["Service Agreement"] += 8
    if "lease agreement" in head:
        scores["Lease Agreement"] += 8
    if "partnership agreement" in head:
        scores["Partnership Agreement"] += 8
    if "purchase agreement" in head or "sale agreement" in head:
        scores["Purchase Agreement"] += 8

    # Contextual signals with boundaries
    if re.search(r"\bemployee\b", low):
        scores["Employment Agreement"] += 3
    if re.search(r"\bemployer\b", low):
        scores["Employment Agreement"] += 3
    if re.search(r"\bsalary\b|\bpayroll\b|\bjob title\b", low):
        scores["Employment Agreement"] += 3

    if re.search(r"\bdisclosing party\b|\breceiving party\b", low):
        scores["Non-Disclosure Agreement (NDA)"] += 3
    if re.search(r"\bconfidential information\b|\bnon-disclosure\b", low):
        scores["Non-Disclosure Agreement (NDA)"] += 3

    if re.search(r"\bservices\b|\bservice provider\b|\bstatement of work\b", low):
        scores["Service Agreement"] += 3
    if re.search(r"\btenant\b|\blandlord\b|\brent\b", low):
        scores["Lease Agreement"] += 3
    if re.search(r"\bpartners\b|\bprofit sharing\b|\bcapital contribution\b", low):
        scores["Partnership Agreement"] += 3
    if re.search(r"\bbuyer\b|\bseller\b|\bpurchase price\b", low):
        scores["Purchase Agreement"] += 3

    best_type = max(scores, key=scores.get)
    return best_type if scores[best_type] > 0 else "Contract Agreement"


def _extract_purpose(text: str, agreement_type: str) -> str:
    low = text.lower()

    if agreement_type == "Employment Agreement":
        return "The contract defines employment terms, role expectations, compensation, and legal obligations between employer and employee."
    if agreement_type == "Non-Disclosure Agreement (NDA)":
        return "The contract governs sharing and protection of confidential information between the parties."
    if agreement_type == "Service Agreement":
        return "The contract sets the scope of services, payment model, and delivery/termination conditions."
    if agreement_type == "Lease Agreement":
        return "The contract defines rental terms, occupancy obligations, payments, and legal protections for landlord and tenant."
    if agreement_type == "Partnership Agreement":
        return "The contract outlines business collaboration terms, profit-sharing, responsibilities, and governance between partners."
    if agreement_type == "Purchase Agreement":
        return "The contract records sale/purchase terms including consideration, delivery/transfer, and liability conditions."

    if "purpose" in low or "scope" in low:
        return "The contract describes the intended purpose and obligations for the participating parties."
    return "Purpose is not clearly specified."


def _extract_parties(text: str) -> List[str]:
    parties: List[str] = []

    disclosing = re.search(r"Disclosing Party\s*[:\-–]\s*(.+?)(?:,|\n|$)", text, re.IGNORECASE)
    receiving = re.search(r"Receiving Party\s*[:\-–]\s*(.+?)(?:,|\n|$)", text, re.IGNORECASE)
    if disclosing:
        parties.append(f"Disclosing Party: {disclosing.group(1).strip()}")
    if receiving:
        parties.append(f"Receiving Party: {receiving.group(1).strip()}")

    between = re.search(
        r"between\s+(.+?)\s+and\s+(.+?)(?:,|\.|\n|\s+on\s+[A-Za-z]+\s+\d{1,2},?\s+\d{4}|\s+witnesseth|\s+dated)",
        text,
        re.IGNORECASE,
    )
    if between:
        p1 = between.group(1).strip()
        p2 = between.group(2).strip()
        generic = f"Party A: {p1}; Party B: {p2}"
        if not any(p1 in p or p2 in p for p in parties):
            parties.append(generic)

    if not parties:
        parties.append("Parties are not clearly specified.")
    return _dedupe(parties)


def _parse_date_token(token: str) -> Optional[datetime]:
    token = token.strip().replace(",", "")
    fmts = [
        "%B %d %Y",
        "%b %d %Y",
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%m/%d/%Y",
    ]
    for fmt in fmts:
        try:
            return datetime.strptime(token, fmt)
        except Exception:
            continue
    return None


def _extract_dates(text: str) -> Dict[str, str]:
    date_patterns = [
        r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b",
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b",
    ]

    found_raw: List[str] = []
    for pat in date_patterns:
        found_raw.extend(re.findall(pat, text, flags=re.IGNORECASE))

    parsed: List[datetime] = []
    for raw in found_raw:
        dt = _parse_date_token(raw)
        if dt:
            parsed.append(dt)

    start: Optional[datetime] = None
    end: Optional[datetime] = None

    start_match = re.search(
        r"(effective date|agreement date|start date|commencement date)\s*[:\-]?\s*([^\n.;]+)",
        text,
        re.IGNORECASE,
    )
    end_match = re.search(
        r"(end date|expiry date|expiration date|termination date)\s*[:\-]?\s*([^\n.;]+)",
        text,
        re.IGNORECASE,
    )

    if start_match:
        start = _parse_date_token(start_match.group(2))
    if end_match:
        end = _parse_date_token(end_match.group(2))

    if not start and parsed:
        start = min(parsed)
    if not end and len(parsed) >= 2:
        end = max(parsed)

    if start and not end:
        dur = re.search(r"(\d+)\s*(year|years|month|months|day|days)", text, re.IGNORECASE)
        if dur:
            count = int(dur.group(1))
            unit = dur.group(2).lower()
            if "year" in unit:
                end = start + timedelta(days=365 * count)
            elif "month" in unit:
                end = start + timedelta(days=30 * count)
            else:
                end = start + timedelta(days=count)

    return {
        "start_date": start.strftime("%B %d, %Y") if start else "Not clearly specified",
        "end_date": end.strftime("%B %d, %Y") if end else "Not clearly specified",
    }


def _extract_financial_terms(text: str) -> str:
    sents = _split_sentences(text)
    money_pat = re.compile(r"(?:INR|USD|EUR|Rs\.?|\$)\s?\d[\d,]*(?:\.\d{1,2})?", re.IGNORECASE)
    picked: List[str] = []
    for sent in sents:
        low = sent.lower()
        if any(k in low for k in ["salary", "payment", "fee", "consideration", "invoice", "compensation", "rent", "price"]):
            short = re.sub(r"\s+", " ", sent).strip()
            if len(short) > 220:
                short = short[:220].rsplit(" ", 1)[0] + "..."
            picked.append(short)
        elif money_pat.search(sent):
            picked.append(re.sub(r"\s+", " ", sent).strip())
        if len(picked) >= 3:
            break

    picked = _dedupe(picked)
    if not picked:
        return "Financial/payment terms are not clearly specified in the contract text."

    return " ".join(picked)


def _extract_roles_and_obligations(text: str) -> List[str]:
    sents = _split_sentences(text)
    picked: List[str] = []
    for s in sents:
        l = s.lower()
        if any(k in l for k in [" shall ", " must ", "agrees to", "responsible", "obligation", "will "]):
            if len(s) <= 220:
                picked.append(s)
        if len(picked) >= 8:
            break
    picked = _dedupe(picked)
    if not picked:
        return ["Roles and responsibilities are not clearly specified."]
    return picked


def _summarize_roles_paragraph(obligations: List[str]) -> str:
    if not obligations or obligations == ["Roles and responsibilities are not clearly specified."]:
        return "Roles and responsibilities are not clearly specified."

    categories: List[str] = []
    full = " ".join(obligations).lower()
    if any(k in full for k in ["service", "deliver", "perform"]):
        categories.append("service delivery/performance")
    if any(k in full for k in ["payment", "salary", "fee", "invoice"]):
        categories.append("timely payment obligations")
    if any(k in full for k in ["confidential", "non-disclosure"]):
        categories.append("confidentiality protection")
    if any(k in full for k in ["notice", "notify"]):
        categories.append("notice/communication duties")
    if any(k in full for k in ["comply", "law", "policy"]):
        categories.append("compliance responsibilities")

    categories = _dedupe(categories)
    if categories:
        return "The agreement assigns clear responsibilities to the parties, including " + ", ".join(categories) + "."
    return "The agreement sets out operational and legal duties for each party, but detailed obligations should be reviewed clause-by-clause."


def _extract_key_clauses(text: str) -> Tuple[List[str], Dict[str, str]]:
    low = text.lower()
    clause_catalog = [
        ("Confidentiality Clause", [r"\bconfidential\b", r"\bnon-disclosure\b", r"\bnda\b"], "Confidential information handling obligations are included."),
        ("Payment/Consideration Clause", [r"\bpayment\b", r"\bfee\b", r"\bconsideration\b", r"\binvoice\b", r"\bsalary\b", r"\bcompensation\b"], "Commercial consideration/payment terms are specified."),
        ("Term & Duration Clause", [r"\bterm\b", r"\bduration\b", r"\beffective date\b", r"\bstart date\b", r"\bend date\b", r"\bcommencement date\b", r"\bexpiry\b", r"\bexpiration\b"], "Agreement timeline and validity period are defined."),
        ("Termination Clause", [r"\bterminate\b", r"\btermination\b", r"\bwithdraw\b", r"\bexit\b", r"\bdissolution\b"], "Exit/termination conditions are mentioned."),
        ("Dispute Resolution Clause", [r"\bdispute\b", r"\barbitration\b", r"\bmediation\b", r"\btribunal\b", r"\bcourt\b"], "Dispute handling mechanism is included."),
        ("Governing Law Clause", [r"\bgoverning law\b", r"\bjurisdiction\b", r"\blaws of\b", r"\bvenue\b"], "Applicable legal jurisdiction is specified."),
        ("Liability/Indemnity Clause", [r"\bliability\b", r"\bindemnity\b", r"\bindemnification\b", r"\blimitation of liability\b"], "Liability allocation/indemnity terms are present."),
        ("Notice Clause", [r"\bnotice\b", r"\bwritten notice\b", r"\bnotify\b"], "Notice procedure is defined."),
        ("Force Majeure Clause", [r"\bforce majeure\b", r"\bact of god\b"], "Force majeure protection is present."),
    ]

    present_labels: List[str] = []
    clause_explanations: Dict[str, str] = {}
    for label, patterns, explanation in clause_catalog:
        if any(re.search(pat, low) for pat in patterns):
            present_labels.append(label)
            clause_explanations[label] = explanation

    return present_labels, clause_explanations


def _identify_risks(text: str, present_clauses: List[str]) -> List[str]:
    low = text.lower()
    risks: List[str] = []

    def has_clause(name: str) -> bool:
        return any(name in c for c in present_clauses)

    if not has_clause("Term & Duration"):
        risks.append("Contract start/end duration is not clearly defined.")
    if not has_clause("Termination"):
        risks.append("Termination conditions are missing or unclear.")
    if not has_clause("Dispute Resolution"):
        risks.append("Dispute resolution mechanism is not clearly specified.")
    if not has_clause("Governing Law"):
        risks.append("Governing law / jurisdiction is not clearly specified.")
    if not has_clause("Liability/Indemnity"):
        risks.append("Liability or indemnity protections are unclear.")
    if not has_clause("Payment/Consideration"):
        risks.append("Payment/compensation terms are missing or unclear.")
    if not has_clause("Notice Clause"):
        risks.append("Notice procedure is not clearly specified.")
    if "breach" in low and not any(k in low for k in ["damages", "remedy", "relief"]):
        risks.append("Breach is mentioned but remedies are not clearly defined.")
    if "reasonably" in low:
        risks.append("Ambiguous wording detected (e.g., 'reasonable/reasonably').")

    if not risks:
        risks.append("No critical structural risks detected from current analysis.")
    return risks


def _calculate_compliance_score(present_clauses: List[str], risks: List[str]) -> int:
    essential_total = 8
    essential_present = 0
    for key in [
        "Confidentiality Clause",
        "Payment/Consideration Clause",
        "Term & Duration Clause",
        "Termination Clause",
        "Dispute Resolution Clause",
        "Governing Law Clause",
        "Liability/Indemnity Clause",
        "Notice Clause",
    ]:
        if key in present_clauses:
            essential_present += 1

    coverage_score = int((essential_present / essential_total) * 85)
    risk_penalty = min(25, max(0, (len([r for r in risks if "No critical" not in r]) * 5)))
    return max(40, min(99, coverage_score + 15 - risk_penalty))


def _extractive_summary(text: str) -> str:
    sents = _split_sentences(text)
    if not sents:
        return "Summary could not be generated from the uploaded contract."

    words = len(text.split())
    target = 4
    if words > 1500:
        target = 10
    elif words > 900:
        target = 8
    elif words > 450:
        target = 6

    keywords = [
        "agreement", "purpose", "scope", "party", "payment", "fee", "term", "termination",
        "dispute", "law", "obligation", "liability", "confidential",
    ]

    scored: List[Tuple[int, str]] = []
    for idx, sent in enumerate(sents):
        ls = sent.lower()
        score = sum(2 for k in keywords if k in ls)
        if idx < 5:
            score += 1
        if len(sent) < 35:
            score -= 1
        scored.append((score, sent))

    top = sorted(scored, key=lambda x: x[0], reverse=True)[:target]
    ordered = [s for _, s in sorted(top, key=lambda x: sents.index(x[1]))]
    return " ".join(ordered).strip()


def _extract_section_sentence(text: str, keywords: List[str], default_msg: str) -> str:
    for sent in _split_sentences(text):
        low = sent.lower()
        if any(k in low for k in keywords):
            compact = re.sub(r"\s+", " ", sent).strip()
            if len(compact) > 220:
                compact = compact[:220].rsplit(" ", 1)[0] + "..."
            return compact
    return default_msg


def _build_executive_summary(
    agreement_type: str,
    purpose: str,
    parties: List[str],
    dates: Dict[str, str],
    financial_terms: str,
    roles_summary: str,
) -> str:
    party_line = parties[0] if parties else "Parties are not clearly specified"
    concise_financial = financial_terms if len(financial_terms) <= 180 else financial_terms[:180].rsplit(" ", 1)[0] + "..."
    return (
        f"This document is identified as an {agreement_type}. "
        f"It primarily covers: {purpose} "
        f"Key parties: {party_line}. "
        f"Contract timeline appears as Start Date: {dates['start_date']} and End Date: {dates['end_date']}. "
        f"Financial terms indicate: {concise_financial}. "
        f"Overall responsibilities are summarized as: {roles_summary}"
    )


def summarize_contract(input_data) -> Dict[str, object]:
    raw_text = ""

    if isinstance(input_data, dict):
        if input_data.get("pdf_path"):
            raw_text, err = _extract_pdf_text(str(input_data.get("pdf_path")))
            if err:
                return {"error": err}
        else:
            raw_text = str(input_data.get("text", ""))
    elif isinstance(input_data, str):
        candidate = input_data.strip()
        if candidate.lower().endswith(".pdf") and os.path.exists(candidate):
            raw_text, err = _extract_pdf_text(candidate)
            if err:
                return {"error": err}
        else:
            raw_text = candidate
    else:
        return {"error": "Unsupported input type."}

    cleaned = _clean_text(raw_text)
    if not cleaned:
        return {"error": "Empty or unreadable input."}

    agreement_type = _extract_agreement_type(cleaned)
    purpose = _extract_purpose(cleaned, agreement_type)
    parties = _extract_parties(cleaned)
    dates = _extract_dates(cleaned)
    obligations = _extract_roles_and_obligations(cleaned)
    roles_summary = _summarize_roles_paragraph(obligations)
    financial_terms = _extract_financial_terms(cleaned)
    present_clauses, clause_explanations = _extract_key_clauses(cleaned)
    risks = _identify_risks(cleaned, present_clauses)
    compliance_score = _calculate_compliance_score(present_clauses, risks)
    termination_text = _extract_section_sentence(
        cleaned,
        ["terminate", "termination", "withdraw", "exit", "dissolution"],
        "Termination conditions are not clearly specified.",
    )
    dispute_text = _extract_section_sentence(
        cleaned,
        ["dispute", "arbitration", "mediation", "court", "tribunal"],
        "Dispute resolution process is not clearly specified.",
    )
    law_text = _extract_section_sentence(
        cleaned,
        ["governing law", "jurisdiction", "laws of", "venue"],
        "Governing law/jurisdiction is not clearly specified.",
    )
    executive_summary = _build_executive_summary(
        agreement_type,
        purpose,
        parties,
        dates,
        financial_terms,
        roles_summary,
    )

    parties_html = "<br>".join(parties)
    dates_html = (
        f"Agreement Start Date: {dates['start_date']}<br>"
        f"Agreement End Date: {dates['end_date']}"
    )

    key_clause_lines: List[str] = []
    if present_clauses:
        for lbl in present_clauses:
            key_clause_lines.append(f"- {lbl}: {clause_explanations.get(lbl, 'Clause present.')}" )
    else:
        key_clause_lines.append("- No major clauses were confidently identified.")

    concise_obligations = _dedupe(obligations)[:4]
    concise_risks = _dedupe(risks)[:6]

    full_summary = (
        f"Agreement Type: {agreement_type}\n"
        f"Purpose: {purpose}\n\n"
        f"Executive Summary:\n{executive_summary}\n\n"
        f"Parties:\n- " + "\n- ".join(_dedupe(parties)) + "\n\n"
        f"Important Dates:\n- Start Date: {dates['start_date']}\n- End Date: {dates['end_date']}\n\n"
        f"Financial Terms:\n{financial_terms}\n\n"
        f"Roles and Responsibilities:\n{roles_summary}\n"
        f"Key Responsibility Indicators:\n- " + "\n- ".join(concise_obligations) + "\n\n"
        f"Termination:\n{termination_text}\n\n"
        f"Dispute Resolution:\n{dispute_text}\n\n"
        f"Governing Law:\n{law_text}\n\n"
        f"Key Clauses Present:\n" + "\n".join(key_clause_lines) + "\n\n"
        f"Risks:\n- " + "\n- ".join(concise_risks) + "\n\n"
        f"Compliance Score: {compliance_score}/100"
    )

    return {
        "document_type": agreement_type,
        "description": purpose,
        "executive_summary": executive_summary,
        "parties": parties_html,
        "dates": dates_html,
        "financial_terms": financial_terms,
        "roles_summary": roles_summary,
        "termination": termination_text,
        "dispute_resolution": dispute_text,
        "governing_law": law_text,
        "key_clauses": key_clause_lines,
        "key_obligations": concise_obligations,
        "critical_risks": concise_risks,
        "compliance_score": compliance_score,
        "full_summary": full_summary,
        "summary": full_summary,
    }


def summarize_text_payload(text: str) -> Dict[str, object]:
    return summarize_contract({"text": text})


def summarize_pdf_payload(pdf_path: str) -> Dict[str, object]:
    return summarize_contract({"pdf_path": pdf_path})


def summarize_text(text: str) -> str:
    result = summarize_text_payload(text)
    return result.get("summary", result.get("error", "Summary could not be generated."))


def summarize_pdf(pdf_path: str) -> str:
    result = summarize_pdf_payload(pdf_path)
    return result.get("summary", result.get("error", "Summary could not be generated."))
