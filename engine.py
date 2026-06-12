import pdfplumber
import io
import os
import base64
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 1. UNIVERSAL CONFIGURATION
DOMAINS = {
    "Medical": {
        "ghosts": ["acute", "chronic", "malignant", "benign", "metastasis", "prognosis", "diagnosis", "lesion", "infection", "abnormal", "severe", "count", "blood", "patient", "results", "level"],
        "prompt": "Analyze this Medical document. Identify clinical risks, abnormal lab values, and simplify jargon."
    },
    "Legal": {
        "ghosts": ["termination", "liability", "arbitration", "waive", "indemnity", "breach", "clause", "jurisdiction", "notary"],
        "prompt": "Analyze this Legal contract. Identify hidden liabilities, binding clauses, and legal traps."
    },
    "Technical": {
        "ghosts": ["latency", "deprecated", "bottleneck", "vulnerability", "leak", "overflow", "patch", "firewall"],
        "prompt": "Analyze this Technical doc. Identify security vulnerabilities, system bottlenecks, and technical debt."
    },
    "Finance": {
        "ghosts": ["apr", "escrow", "default", "collateral", "penalty", "liability", "interest", "amortization", "dividend"],
        "prompt": "Analyze this Finance document. Check for hidden fees, interest risks, and repayment liabilities."
    },
    "General": {
        "ghosts": ["warning", "confidential", "urgent", "risk", "critical", "important", "notice"],
        # "prompt": "Analyze this document. Summarize key risks, essential warnings, and main action items."
        "prompt": "Analyze this document. 1. Identify key risks. 2. Create a 'Jargon Buster' section where you explain every complex term in simple words. Use **Bold Headers**."
    }
}

def process_document(file_bytes, domain_name, filename):
    config = DOMAINS.get(domain_name, DOMAINS["General"])
    text = ""
    fn_lower = filename.lower()

    try:
        # --- STEP 1: UNIVERSAL EXTRACTION (PDF or IMAGE) ---
        if fn_lower.endswith('.pdf'):
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                pages = [p.extract_text() for p in pdf.pages if p.extract_text()]
                text = " ".join(pages) if pages else ""
        else:
            # IMAGE OCR - Using the updated stable vision model
            base64_image = base64.b64encode(file_bytes).decode('utf-8')
            res = client.chat.completions.create(
                messages=[{"role": "user", "content": [
                    {"type": "text", "text": "Extract all text from this document accurately."},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                ]}],
                model="llama-3.2-11b-vision-instant"
            )
            text = res.choices[0].message.content

        if not text or len(text.strip()) < 5:
            return 0, [], "Error: No readable text found.", "Invalid", "Please upload a clearer file."

        # --- STEP 2: UNIVERSAL GHOST WORD SEARCH ---
        clean_text = re.sub(r'\s+', ' ', text).lower()
        found_ghosts = [word.capitalize() for word in config["ghosts"] if re.search(rf"\b{word.lower()}\b", clean_text)]

        # --- STEP 3: UNIVERSAL RISK SCORING ---
        risk_score = 0
        if found_ghosts:
            raw_score = (len(found_ghosts) / len(config["ghosts"])) * 100
            risk_score = min(max(int(raw_score), 20), 100)

        # --- STEP 4: UNIVERSAL STATUS LOGIC ---
        risk_status = "Safe"
        suggestion = "No immediate red flags found."
        if 1 <= risk_score <= 30:
            risk_status = "Low Risk"; suggestion = "Review highlighted terms carefully."
        elif 31 <= risk_score <= 60:
            risk_status = "Caution"; suggestion = "Moderate risks detected. Review advised."
        elif risk_score > 60:
            risk_status = "Extreme Risk"; suggestion = "CRITICAL: High-risk parameters detected."

        # --- STEP 5: UNIVERSAL AI SUMMARY (With Error Handling) ---
        clean_input = text[:7000].encode('utf-8', 'ignore').decode('utf-8')
        try:
            summary_res = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": f"You are a {domain_name} expert. Use **Bold Headers**."},
                    {"role": "user", "content": f"{config['prompt']} \n\n CONTENT: {clean_input}"}
                ],
                model="llama-3.3-70b-versatile" 
            )
            final_summary = summary_res.choices[0].message.content
        except Exception:
            # Fallback if the big model is busy or fails
            final_summary = "AI Summary temporarily unavailable, but Risk Index and Ghost Words are processed above."

        return risk_score, found_ghosts, final_summary, risk_status, suggestion

    except Exception as e:
        print(f"Universal Engine Error: {e}")
        return 0, [], f"Error: {str(e)}", "Error", "Check backend logs."