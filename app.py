import os
import tempfile
import streamlit as st
import pandas as pd
from bank_parser import parse_and_categorize_statement
from executor import run_self_healing_code
from sarvam_client import speech_to_text, text_to_speech

st.set_page_config(page_title="VoiceOps Studio", page_icon="🎙️", layout="wide")

# Colorful modern CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #4F46E5 0%, #9333EA 50%, #EC4899 100%);
        padding: 1.5rem 2rem;
        border-radius: 14px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 6px 18px rgba(79, 70, 229, 0.25);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 800;
    }
    .main-header p {
        margin: 0.4rem 0 0 0;
        font-size: 1.05rem;
        opacity: 0.95;
    }
    .stButton>button {
        background: linear-gradient(90deg, #2563EB 0%, #7C3AED 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.55rem 1.4rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        opacity: 0.9;
        color: white;
        transform: translateY(-1px);
    }
    [data-testid="stMetric"] {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.9rem 1.2rem;
    }
    [data-testid="stMetricValue"] {
        color: #4F46E5;
        font-weight: 700;
    }
</style>
<div class="main-header">
    <h1>🎙️ VoiceOps Studio</h1>
    <p>Smart Bank Statement Analytics + Multilingual Voice AI Code Agent</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for Voice Language Selection
with st.sidebar:
    st.header("⚙️ Settings")
    lang_choice = st.selectbox(
        "Voice Language (STT & TTS)",
        options=["Bengali (বাংলা)", "Hindi (हिन्दी)", "English"],
        index=0
    )
    lang_map = {
        "Bengali (বাংলা)": "bn-IN",
        "Hindi (हिन्दी)": "hi-IN",
        "English": "en-IN",
    }
    selected_lang = lang_map[lang_choice]
    st.info("UI is in English. Voice input and spoken answers adapt to your selected language.")

# Initialize session state
if "df" not in st.session_state:
    st.session_state.df = None

# Section 1: Upload & Parse Statement
st.subheader("1. Upload Bank Statement (PDF or CSV)")
uploaded_file = st.file_uploader("Choose your bank statement file", type=["pdf", "csv"])

if uploaded_file is not None:
    if st.button("🚀 Parse & Categorize Statement"):
        suffix = os.path.splitext(uploaded_file.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name

        with st.spinner("Parsing transactions with Sarvam AI... This may take a moment for multi-page PDFs."):
            try:
                st.session_state.df = parse_and_categorize_statement(tmp_path)
                st.success(f"Success! Extracted {len(st.session_state.df)} transactions.")
            except Exception as e:
                st.error(f"Parsing failed: {e}")
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

# Show Metrics & Editable Table
if st.session_state.df is not None and not st.session_state.df.empty:
    df = st.session_state.df

    total_in = df[df["type"].str.lower() == "credit"]["amount"].sum() if "type" in df.columns else 0
    total_out = df[df["type"].str.lower() == "debit"]["amount"].sum() if "type" in df.columns else 0
    net_bal = total_in - total_out

    m1, m2, m3 = st.columns(3)
    m1.metric("💰 Total Credit (Income)", f"₹{total_in:,.2f}")
    m2.metric("💸 Total Debit (Expense)", f"₹{total_out:,.2f}")
    m3.metric("📊 Net Cashflow", f"₹{net_bal:,.2f}")

    st.caption("Tip: You can directly click any cell below (e.g., if an amount looks off) to edit it.")
    edited_df = st.data_editor(df, use_container_width=True, num_rows="fixed")
    st.session_state.df = edited_df

st.divider()

# Section 2: Voice / Text Command
st.subheader("2. Ask in Voice or Text")
col_audio, col_text = st.columns(2)

with col_audio:
    audio_file = st.audio_input(f"Speak in {lang_choice} (e.g., 'Show a bar chart of expenses by category')")

with col_text:
    text_command = st.text_input("Or type your command here")

if st.button("⚡ Generate Code & Run (Self-Healing)"):
    if st.session_state.df is None or st.session_state.df.empty:
        st.warning("Please upload and parse a bank statement first.")
    else:
        command = text_command.strip()

        # Safe audio handling to avoid first-click empty buffer errors
        if not command and audio_file is not None:
            audio_bytes = audio_file.getvalue()
            if len(audio_bytes) < 1500:
                st.warning("Audio recording was too short or empty. Please wait 1 second after clicking the mic and try again.")
                st.stop()

            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_audio:
                tmp_audio.write(audio_bytes)
                tmp_audio_path = tmp_audio.name

            try:
                with st.spinner("Transcribing your voice..."):
                    command = speech_to_text(tmp_audio_path, language_code=selected_lang)
            except Exception as e:
                st.error(f"Could not transcribe audio: {e}. Please try recording again.")
                st.stop()
            finally:
                if os.path.exists(tmp_audio_path):
                    os.remove(tmp_audio_path)

        if not command:
            st.warning("Please speak into the microphone or type a command.")
        else:
            st.info(f"**Understood Command:** {command}")

            with st.spinner("Generating self-healing Python code, running & creating chart..."):
                code, fig, summary_text, logs = run_self_healing_code(st.session_state.df, command)
                voice_out = text_to_speech(summary_text, language_code=selected_lang) if summary_text else None

            res_col1, res_col2 = st.columns(2)
            with res_col1:
                st.markdown("#### 🐍 Generated Python Code")
                st.code(code, language="python")
            with res_col2:
                st.markdown("#### 📈 Live Chart")
                if fig is not None:
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No chart was generated for this command.")

            if summary_text:
                st.success(f"**Summary:** {summary_text}")

            if voice_out and os.path.exists(voice_out):
                st.markdown(f"#### 🔊 Spoken Response ({lang_choice})")
                st.audio(voice_out, format="audio/wav")

            with st.expander("Self-Healing Execution Logs"):
                st.text(logs)