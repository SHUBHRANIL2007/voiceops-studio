import os
import tempfile
import streamlit as st
import pandas as pd
from bank_parser import parse_and_categorize_statement
from executor import run_self_healing_code
from sarvam_client import speech_to_text, text_to_speech

# Page Config
st.set_page_config(
    page_title="VoiceOps Studio",
    page_icon="🎙️",
    layout="wide",
)

# Custom CSS (Clean White & Colorful Modern Theme)
st.markdown(
    """
    <style>
    /* Clean Soft Light Background */
    .stApp {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        color: #0f172a;
    }
    /* Transparent Top Header */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    /* Soft Colorful Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #eef2ff 0%, #f5f3ff 50%, #fdf2f8 100%);
        border-right: 1px solid #e2e8f0;
    }
    /* Gradient Main Title */
    h1 {
        background: linear-gradient(90deg, #4f46e5, #9333ea, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
    }
    /* Crisp Dark Subheadings */
    h2, h3 {
        color: #1e293b !important;
        font-weight: 700 !important;
    }
    /* Colorful File Uploader Box */
    [data-testid="stFileUploaderDropzone"] {
        background-color: #f8faff !important;
        border: 2px dashed #6366f1 !important;
        border-radius: 14px !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background: linear-gradient(90deg, #4f46e5, #7c3aed) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    /* Vibrant Metric Cards */
    .metric-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 20px;
        border: 1px solid #e2e8f0;
        border-top: 5px solid #6366f1;
        text-align: center;
        box-shadow: 0 6px 18px rgba(99, 102, 241, 0.08);
    }
    .metric-title {
        font-size: 14px;
        color: #64748b !important;
        margin-bottom: 6px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 28px;
        font-weight: 800;
        background: linear-gradient(90deg, #4f46e5, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    /* Primary Gradient Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #4f46e5, #9333ea, #ec4899);
        color: #ffffff !important;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
        box-shadow: 0 4px 12px rgba(147, 51, 234, 0.25);
        transition: 0.25s ease;
    }
    .stButton > button[kind="primary"]:hover {
        opacity: 0.92;
        transform: translateY(-1px);
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# Language Mapping
LANG_MAP = {
    "English": "en-IN",
    "Bengali": "bn-IN",
    "Hindi": "hi-IN",
}

# Initialize Session State
if "df" not in st.session_state:
    st.session_state.df = None

# Sidebar
with st.sidebar:
    st.title("🎙️ VoiceOps Studio")
    st.caption("Voice-driven bank statement analytics in Bengali, Hindi, and English.")
    st.divider()

    lang_choice = st.selectbox(
        "Select Voice Language",
        options=list(LANG_MAP.keys()),
        index=0,
    )
    selected_lang_code = LANG_MAP[lang_choice]
    st.info(f"Active Voice Language: **{lang_choice}** (`{selected_lang_code}`)")

    st.divider()
    st.markdown(
        """
        **Powered by Sarvam AI**
        - STT: `saaras:v3`
        - LLM: `sarvam-105b-conversations`
        - TTS: `bulbul:v3`
        """
    )

# Main Header
st.title("VoiceOps Studio")
st.write(
    "Upload your bank statement (PDF/CSV) and ask questions using voice or text in "
    "**Bengali, Hindi, or English**."
)

# Section 1: File Upload & Parsing
st.subheader("1. Upload & Parse Bank Statement")
uploaded_file = st.file_uploader(
    "Upload Bank Statement (PDF or CSV)",
    type=["pdf", "csv"],
)

if uploaded_file is not None:
    if st.button("Parse & Categorize Statement", type="primary"):
        with st.spinner("Parsing and categorizing transactions..."):
            suffix = os.path.splitext(uploaded_file.name)[1]
            tmp_path = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(uploaded_file.getvalue())
                    tmp_path = tmp.name

                parsed_df = parse_and_categorize_statement(tmp_path)
                st.session_state.df = parsed_df
                st.success(f"Successfully parsed {len(parsed_df)} transactions!")
            except Exception as e:
                st.error(f"Error parsing statement: {e}")
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    os.remove(tmp_path)

# Display Metrics & Table
if st.session_state.df is not None and not st.session_state.df.empty:
    df = st.session_state.df

    total_credit = (
        df[df["type"].str.lower() == "credit"]["amount"].sum()
        if "type" in df.columns
        else 0.0
    )
    total_debit = (
        df[df["type"].str.lower() == "debit"]["amount"].sum()
        if "type" in df.columns
        else 0.0
    )
    net_cashflow = total_credit - total_debit

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-title">Total Credit</div>'
            f'<div class="metric-value">₹{total_credit:,.2f}</div></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-title">Total Debit</div>'
            f'<div class="metric-value">₹{total_debit:,.2f}</div></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-title">Net Cashflow</div>'
            f'<div class="metric-value">₹{net_cashflow:,.2f}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown("**Structured Transaction Table**")
    edited_df = st.data_editor(
        df,
        num_rows="fixed",
        width="stretch",
    )
    st.session_state.df = edited_df

st.divider()

# Section 2: Voice / Text Command
st.subheader("2. Ask in Voice or Text")
col_audio, col_text = st.columns(2)

with col_audio:
    audio_file = st.audio_input(
        f"Speak in {lang_choice} (e.g., 'Show a bar chart of expenses by category')"
    )

with col_text:
    text_command = st.text_input("Or type your command here")

if st.button("✨ Generate Code & Run (Self-Healing)", type="primary"):
    if st.session_state.df is None or st.session_state.df.empty:
        st.warning("Please upload and parse a bank statement first.")
    else:
        command = text_command.strip()

        # Safe audio handling to avoid first-click empty buffer errors
        if not command and audio_file is not None:
            audio_bytes = audio_file.getvalue()
            if len(audio_bytes) < 1500:
                st.warning(
                    "Audio recording was too short or empty. Please wait 1 second after clicking mic and speak clearly."
                )
                st.stop()

            tmp_audio_path = None
            with st.spinner(f"Transcribing audio in {lang_choice}..."):
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_audio:
                        tmp_audio.write(audio_bytes)
                        tmp_audio_path = tmp_audio.name

                    command = speech_to_text(
                        tmp_audio_path,
                        language_code=selected_lang_code,
                    )
                    st.success(f"Heard ({lang_choice}): **{command}**")
                except Exception as e:
                    st.error(f"Transcription error: {e}")
                    st.stop()
                finally:
                    if tmp_audio_path and os.path.exists(tmp_audio_path):
                        os.remove(tmp_audio_path)

        if not command:
            st.warning("Please record a voice command or type a question.")
            st.stop()

        # Generate & Run Self-Healing Code
        with st.spinner("Generating and running self-healing Python & Plotly code..."):
            code_str, fig, summary_text, exec_logs = run_self_healing_code(
                df=st.session_state.df,
                user_command=command,
                language=lang_choice,
            )

        st.markdown("### Generated Python Code")
        st.code(code_str, language="python")

        if fig is not None:
            st.markdown("### Live Visualization")
            st.plotly_chart(fig, width="stretch")

        # Spoken Response (TTS) strictly in selected language
        if summary_text:
            st.markdown(f"### Spoken Response ({lang_choice})")
            st.write(summary_text)
            with st.spinner(f"Generating voice response in {lang_choice}..."):
                audio_path = text_to_speech(
                    text=summary_text,
                    language_code=selected_lang_code,
                )
                if audio_path and os.path.exists(audio_path):
                    st.audio(audio_path, format="audio/wav")

        with st.expander("Execution Logs"):
            st.text(exec_logs)
