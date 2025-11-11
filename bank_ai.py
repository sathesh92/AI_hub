# --- imports (rules = pandas; AI = langchain_ollama + chroma) ----------------
from typing import Dict, Optional, List
import pandas as pd

# LLM + Embeddings via local Ollama (no API keys, runs offline)
from langchain_ollama import OllamaLLM, OllamaEmbeddings

# Simple local vector store for RAG (policy lookup / explanations)
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter


# --- model choices available in your lab (pick light + reliable) -------------
MODEL_REASON = "phi3:mini"   # for natural language reasoning/explanations
EMBED_MODEL  = "nomic-embed-text"     # for embeddings (RAG), tiny + fast


# --- 1) RULE ENGINE (not AI) -------------------------------------------------
def classify_by_rules(row: pd.Series, thresholds: Dict[str, int]) -> str:
    """
    Pure rule-based classification (automation, NOT AI).
    thresholds example:
      {"platinum_balance": 500000, "gold_balance": 100000, "txn_platinum": 40, "txn_gold": 15}
    """
    bal = row.get("Balance", 0)
    txn = row.get("Transactions", 0)

    # balance-first rule; you can combine with transactions if you want
    if bal >= thresholds["platinum_balance"] or txn >= thresholds.get("txn_platinum", 999999):
        return "Platinum"
    elif bal >= thresholds["gold_balance"] or txn >= thresholds.get("txn_gold", 999999):
        return "Gold"
    else:
        return "Silver"


# --- 2) AI EXPLANATION (LLM) -------------------------------------------------
def ai_explain_row(row: pd.Series, category: str, thresholds: Dict[str, int]) -> str:
    """
    This IS the AI: an LLM explains *why* this customer fits the category,
    using human words (explainability).
    """
    llm = OllamaLLM(model=MODEL_REASON)

    prompt = f"""
You are a banking analyst. Explain briefly and factually why this customer is categorized as {category}.
Use the data below and mention only the relevant factors.

DATA:
- Current balance: ₹{row.get('Balance', 0)}
- Transactions last 30 days: {row.get('Transactions', 0)}
- Relationship years: {row.get('YearsWithBank', 0)}
- Average balance (last 6 months): ₹{row.get('AvgBalance6M', row.get('Balance', 0))}
- Previous category (if any): {row.get('PrevCategory', 'NA')}

RULES (thresholds):
- Platinum if balance ≥ ₹{thresholds['platinum_balance']} or transactions ≥ {thresholds.get('txn_platinum','N/A')}
- Gold if balance ≥ ₹{thresholds['gold_balance']} or transactions ≥ {thresholds.get('txn_gold','N/A')}

Keep it to 2 sentences. Avoid marketing words; be precise.
"""
    return llm.invoke(prompt)


# --- 3) AI THRESHOLD SUGGESTION (LLM) ----------------------------------------
def ai_suggest_thresholds(df: pd.DataFrame) -> str:
    """
    This IS the AI: LLM looks at distribution & suggests better cut-offs.
    (You keep final control; this is decision support.)
    """
    llm = OllamaLLM(model=MODEL_REASON)

    # Summarize numeric distributions to avoid sending entire DF
    dist = {
        "balance_min": float(df["Balance"].min()),
        "balance_q1":  float(df["Balance"].quantile(0.25)),
        "balance_med": float(df["Balance"].median()),
        "balance_q3":  float(df["Balance"].quantile(0.75)),
        "balance_max": float(df["Balance"].max()),
        "txn_med":     float(df["Transactions"].median())
    }

    prompt = f"""
You are helping define tier thresholds for Platinum/Gold/Silver using these summary stats:
{dist}

Propose sensible thresholds for:
- platinum_balance, gold_balance
- txn_platinum, txn_gold

Explain rationale in 3 short bullets and then output a JSON line with keys:
platinum_balance, gold_balance, txn_platinum, txn_gold.
"""
    return llm.invoke(prompt)


# --- 4) RAG: policy-based justification (retrieval + generation) -------------
def build_policy_retriever(policy_texts: List[str], persist_dir: str = "chroma_bank_policy"):
    """
    This IS the AI (RAG part): we embed your policy text and store in Chroma,
    so we can retrieve the exact rule chunk when explaining decisions.
    """
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    docs = splitter.create_documents(policy_texts)

    embeddings = OllamaEmbeddings(model=EMBED_MODEL)  # uses local gte-large
    vectordb = Chroma.from_documents(docs, embedding=embeddings, persist_directory=persist_dir)
    return vectordb.as_retriever()


def rag_justify_category(row: pd.Series, category: str, retriever) -> str:
    """
    Retrieval step: pull the most relevant policy snippet and let the LLM cite it.
    """
    llm = OllamaLLM(model=MODEL_REASON)

    question = f"Which policy text justifies keeping a customer in {category} given this data: " \
               f"balance=₹{row.get('Balance',0)}, avg=₹{row.get('AvgBalance6M',row.get('Balance',0))}, " \
               f"years={row.get('YearsWithBank',0)}, prev={row.get('PrevCategory','NA')}?"

    # get top matching rule text
    context_docs = retriever.invoke(question)
    context = "\n\n".join(d.page_content for d in context_docs[:2]) if context_docs else "No policy found."

    prompt = f"""
Context (policy excerpts):
{context}

Task: Using the policy context above, justify in 2 sentences why the customer should be categorized as {category}.
Only use facts grounded in the context; do not invent policy.
"""
    return llm.invoke(prompt)


# --- 5) HYBRID "DON'T DOWNGRADE LOYALTY" DECISION (AI + rules) ---------------
def hybrid_final_category(row: pd.Series, thresholds: Dict[str, int], retriever=None) -> Dict[str, str]:
    """
    Combines:
      - rule result (base)
      - loyalty logic (avg balance & previous category)
      - LLM reasoning to confirm/override
      - optional RAG-backed justification

    Returns dict with: base_category, final_category, reason, (optional) policy_justification
    """
    # base classification (automation)
    base = classify_by_rules(row, thresholds)

    # loyalty consideration (simple heuristic before asking LLM)
    prev = row.get("PrevCategory")
    avg  = row.get("AvgBalance6M", row.get("Balance", 0))
    keep_loyal = False

    # if they were Platinum and avg balance still high, avoid instant downgrade
    if prev == "Platinum" and avg >= thresholds["platinum_balance"] * 0.9:
        keep_loyal = True

    # If our heuristic says keep, propose final = prev; else start from base
    proposed = prev if keep_loyal and prev else base

    # ask LLM to confirm/adjust (AI reasoning)
    llm = OllamaLLM(model=MODEL_REASON)
    prompt = f"""
You are a banking policy assistant.
Decide the most fair category for this customer. Prefer not to downgrade a loyal Platinum customer
if the 6-month average remains near the threshold.

DATA:
- Current balance: ₹{row.get('Balance', 0)}
- Avg balance 6M: ₹{avg}
- Transactions: {row.get('Transactions', 0)}
- Relationship years: {row.get('YearsWithBank', 0)}
- Previous category: {prev}
- Rule engine category: {base}

Rules:
- Platinum if balance ≥ ₹{thresholds['platinum_balance']} (or high transactions)
- Gold if balance ≥ ₹{thresholds['gold_balance']}
- Otherwise Silver

Return exactly 2 lines:
FINAL_CATEGORY: <Platinum/Gold/Silver>
REASON: <one short sentence>
"""
    llm_out = llm.invoke(prompt)

    # basic parse (robust enough for hackathon)
    final_cat = proposed
    reason = f"Proposed by heuristic: {proposed}"
    for line in llm_out.splitlines():
        if line.strip().upper().startswith("FINAL_CATEGORY"):
            final_cat = line.split(":", 1)[-1].strip()
        if line.strip().upper().startswith("REASON"):
            reason = line.split(":", 1)[-1].strip()

    result = {
        "base_category": base,
        "final_category": final_cat,
        "reason": reason
    }

    # optional: add grounded policy text via RAG
    if retriever:
        result["policy_justification"] = rag_justify_category(row, final_cat, retriever)

    return result


# --- 6) PUBLIC ENTRYPOINT FOR YOUR AI HUB ------------------------------------
def run_bank_ai(
    df: pd.DataFrame,
    thresholds: Dict[str, int],
    policy_texts: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Main function your main.py can call.
    - Applies rule engine
    - Calls AI to produce explanations
    - Uses hybrid decision for final category
    - Optionally uses RAG to cite policy for each row
    Returns a new DataFrame with extra columns.
    """
    retriever = build_policy_retriever(policy_texts) if policy_texts else None

    rows = []
    for _, row in df.iterrows():
        base = classify_by_rules(row, thresholds)                  # automation
        explain = ai_explain_row(row, base, thresholds)            # AI explanation
        hybrid = hybrid_final_category(row, thresholds, retriever) # AI decision + (optional) RAG

        rows.append({
            **row.to_dict(),
            "BaseCategory": base,
            "AI_Explanation": explain,
            "FinalCategory": hybrid["final_category"],
            "AI_Reason": hybrid["reason"],
            "Policy_Justification": hybrid.get("policy_justification", "")
        })

    return pd.DataFrame(rows)
