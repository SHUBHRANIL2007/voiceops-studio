import re
import json
import pandas as pd
from pypdf import PdfReader
from sarvam_client import ask_llm


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extracts text from a PDF file"""
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"
    return text


def _extract_json_array(raw_json: str) -> list:
    """Finds and decodes the first valid JSON array of objects from LLM output"""
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\[\s*\{", raw_json):
        try:
            parsed, _ = decoder.raw_decode(raw_json[match.start():])
            if isinstance(parsed, list) and len(parsed) > 0:
                return parsed
        except json.JSONDecodeError:
            continue
    return []


def parse_and_categorize_statement(file_path: str) -> pd.DataFrame:
    """Parses PDF/CSV bank statements using overlapping chunks so no line is cut"""
    if file_path.lower().endswith(".csv"):
        raw_text = pd.read_csv(file_path).to_csv(index=False)
    else:
        raw_text = extract_text_from_pdf(file_path)

    if not raw_text or not raw_text.strip():
        raise ValueError("No readable text found in the PDF. It may be password-protected or scanned.")

    system_prompt = """Extract bank transactions as a JSON array ONLY.
Each object must have: "date", "description", "category" (Food/Travel/Shopping/Bills/Transfer/UPI/Other), "type" ("debit" or "credit"), "amount" (number).
Do NOT explain or repeat the input text. Output ONLY the JSON array starting with '[' and ending with ']'."""

    # 2500 chars chunk with 300 chars overlap so no transaction line gets split
    chunk_size = 2500
    overlap = 300
    step = chunk_size - overlap
    chunks = [raw_text[i:i + chunk_size] for i in range(0, len(raw_text), step)]

    all_transactions = []
    for chunk in chunks:
        if not chunk.strip():
            continue
        try:
            raw_json = ask_llm(system_prompt, f"Parse this bank statement part:\n\n{chunk}")
            parsed = _extract_json_array(raw_json)
            if parsed:
                all_transactions.extend(parsed)
        except Exception as e:
            print(f"Chunk warning: {e}")
            continue

    if not all_transactions:
        raise ValueError("Could not extract any transactions from the statement.")

    df = pd.DataFrame(all_transactions)

    subset_cols = [c for c in ["date", "description", "amount"] if c in df.columns]
    if subset_cols:
        df = df.drop_duplicates(subset=subset_cols).reset_index(drop=True)

    if "amount" in df.columns:
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)

    return df