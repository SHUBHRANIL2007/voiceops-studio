# 🎙️ VoiceOps Studio

**VoiceOps Studio** is a multilingual voice-driven financial analytics and self-healing code execution agent built for the **Sarvam Year-End Hackathon**.

It parses multi-page PDF/CSV bank statements into editable tables, computes financial metrics, and lets users ask questions in **Bengali, Hindi, or English** via voice or text to generate live Plotly charts and spoken responses.

## 🚀 Features
- **Multi-page Bank Statement Parsing:** Uses overlapping text chunks and structured JSON extraction to parse large PDF/CSV bank statements accurately.
- **Interactive Financial Dashboard:** Displays Total Credit, Total Debit, Net Cashflow, and an editable transaction table (`st.data_editor`).
- **Multilingual Voice I/O:** Supports **Bengali (`bn-IN`)**, **Hindi (`hi-IN`)**, and **English (`en-IN`)** using Sarvam STT (`saaras:v3`) and TTS (`bulbul:v3`).
- **Self-Healing Code Agent:** Powered by `sarvam-105b-conversations` to generate, execute, and visualize Python/Plotly code automatically.

## 🛠️ Tech Stack
- **Frontend:** Streamlit, Custom CSS
- **AI & Voice:** Sarvam AI SDK (`sarvam-105b-conversations`, `saaras:v3`, `bulbul:v3`)
- **Data & Viz:** Pandas, Plotly, PyPDF

## ⚙️ Setup & Run
1. Clone the repo:
   ```bash
   git clone https://github.com/SHUBHRANIL2007/voiceops-studio.git
   cd voiceops-studio
   ```
   2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the root directory and add your key:
```env
SARVAM_API_KEY=your_api_key_here
```

4. Run the app:
```bash
streamlit run app.py
```
