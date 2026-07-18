import os

# Ensure ffmpeg is discoverable regardless of system PATH state.
FFMPEG_BIN = r"C:\Users\Jyoti\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.2-full_build\bin"
if FFMPEG_BIN not in os.environ.get("PATH", ""):
    os.environ["PATH"] += os.pathsep + FFMPEG_BIN

import tempfile
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import (
    extract_action_items,
    extract_key_decisions,
    extract_questions,
)
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()

# ----------------------------------------------------------------------------
# Page Configuration & Highly Animated Theme Layer
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Meeting Intelligence Studio",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    /* Global Overrides */
    #MainMenu, footer, header {visibility: hidden;}
    
    .stApp {
        background-color: #030712;
        background-image: 
            radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.12) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(168, 85, 247, 0.1) 0px, transparent 50%),
            radial-gradient(at 50% 100%, rgba(236, 72, 153, 0.05) 0px, transparent 50%);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Keyframes for High-Fidelity Animations */
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(16px); filter: blur(4px); }
        to { opacity: 1; transform: translateY(0); filter: blur(0); }
    }

    @keyframes glowPulse {
        0% { box-shadow: 0 0 12px rgba(99, 102, 241, 0.15); }
        50% { box-shadow: 0 0 24px rgba(168, 85, 247, 0.3); }
        100% { box-shadow: 0 0 12px rgba(99, 102, 241, 0.15); }
    }

    /* Animated Glass Hero Section */
    .animated-hero {
        padding: 2.8rem;
        border-radius: 24px;
        background: linear-gradient(-45deg, rgba(15, 23, 42, 0.5), rgba(88, 28, 135, 0.15), rgba(30, 27, 75, 0.4), rgba(15, 23, 42, 0.5));
        background-size: 400% 400%;
        animation: gradientShift 12s ease infinite, fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.07);
        margin-bottom: 2rem;
        position: relative;
    }
    
    .animated-hero::after {
        content: '';
        position: absolute;
        inset: 0;
        border-radius: 24px;
        padding: 1px;
        background: linear-gradient(90deg, rgba(99,102,241,0.3), rgba(168,85,247,0.3), rgba(236,72,153,0.3));
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }

    .hero-title-text {
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
        background: linear-gradient(90deg, #ffffff, #c084fc, #e879f9, #ffffff);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradientShift 6s linear infinite;
        font-weight: 800;
        letter-spacing: -0.03em;
    }
    
    .hero-subtitle-text {
        color: #94a3b8;
        font-size: 1.1rem;
        font-weight: 400;
    }

    /* Interactive Inputs & Cards */
    div[data-testid="stForm"] {
        background: rgba(15, 23, 42, 0.35) !important;
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 24px !important;
        padding: 2rem !important;
        animation: fadeInUp 0.9s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }

    /* Stunning Metric Cards Grid */
    .metric-flex-container {
        display: flex;
        gap: 1.5rem;
        margin: 1.5rem 0;
        animation: fadeInUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) both;
    }
    
    .animated-metric-card {
        flex: 1;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 20px;
        padding: 1.5rem;
        text-align: center;
        position: relative;
        transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
        animation: glowPulse 6s ease infinite;
    }
    
    .animated-metric-card:hover {
        transform: translateY(-5px);
        border-color: rgba(168, 85, 247, 0.5);
        background: rgba(255, 255, 255, 0.04);
        box-shadow: 0 12px 30px rgba(168, 85, 247, 0.15) !important;
    }

    .animated-metric-card .num-text {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #ffffff 40%, #a5b4fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }

    .animated-metric-card .lbl-text {
        font-size: 0.78rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 700;
    }

    /* Premium Dynamic Content Tab Panes */
    .animated-pane {
        background: rgba(15, 23, 42, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 20px;
        padding: 2rem;
        color: #cbd5e1;
        font-size: 1.02rem;
        line-height: 1.7;
        animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1);
    }

    /* Supercharged Smooth Interactive Action Buttons */
    .stButton>button, .stFormSubmitButton>button {
        background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 50%, #c084fc 100%) !important;
        background-size: 200% auto !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        font-weight: 600 !important;
        padding: 0.7rem 1.8rem !important;
        letter-spacing: -0.01em !important;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3) !important;
        transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1) !important;
        animation: gradientShift 8s linear infinite;
    }
    
    .stButton>button:hover, .stFormSubmitButton>button:hover {
        background-position: right center !important;
        transform: translateY(-2px) scale(1.01) !important;
        box-shadow: 0 8px 25px rgba(168, 85, 247, 0.5) !important;
    }

    /* Sidebar Interface Polish */
    section[data-testid="stSidebar"] {
        background-color: #0b0f19 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.04) !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Session State Initialization
# ----------------------------------------------------------------------------
if "result" not in st.session_state:
    st.session_state.result = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "history" not in st.session_state:
    st.session_state.history = []

# ----------------------------------------------------------------------------
# Sidebar Control Hub
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("<h2 style='font-size:1.4rem; font-weight:700; color:#fff; margin-top:1rem;'>⚡ Control Center</h2>", unsafe_allow_html=True)
    st.caption("System Orchestration Track")
    
    st.markdown(
        """
        <div style='background: rgba(255,255,255,0.02); padding: 1.1rem; border-radius: 16px; border: 1px solid rgba(255,255,255,0.05); font-size: 0.88rem; color:#94a3b8; line-height:1.6;'>
        • <span style="color:#fff;">Audio Processing Stack</span><br>
        • <span style="color:#fff;">Local Whisper Deep Inference</span><br>
        • <span style="color:#fff;">Mistral LLM Insight Engine</span><br>
        • <span style="color:#fff;">Vectorized Context RAG</span>
        </div>
        """, 
        unsafe_allow_html=True
    )
    
    st.markdown("<br><h3 style='font-size:1.1rem; font-weight:600; color:#fff;'>🕒 Workspace History</h3>", unsafe_allow_html=True)
    if not st.session_state.history:
        st.caption("No processed historical frames found.")
    else:
        for i, item in enumerate(reversed(st.session_state.history)):
            with st.expander(f"📁 {item['title'][:28]}...", expanded=False):
                st.write(f"**Stamped:** {item['time']}")
                if st.button("Reload Frame", key=f"reload_{i}", use_container_width=True):
                    st.session_state.result = item["result"]
                    st.session_state.chat_history = []
                    st.rerun()

# ----------------------------------------------------------------------------
# Hero Segment
# ----------------------------------------------------------------------------
st.markdown("""
<div class="animated-hero">
    <div class="hero-title-text">AI Meeting Intelligence Studio</div>
    <div class="hero-subtitle-text">Deconstruct conversations instantly. Generate deep summaries, isolate action paths, and chat with contextual media data models seamlessly.</div>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Configured Input Form Pipeline
# ----------------------------------------------------------------------------
with st.form("input_form"):
    input_mode = st.radio("Choose Input Matrix", ["YouTube URL", "Local Document Upload"], horizontal=True, label_visibility="collapsed")
    
    youtube_url = ""
    uploaded_file = None

    if input_mode == "YouTube URL":
        youtube_url = st.text_input("Source URL Link", placeholder="Paste incoming media link endpoint (e.g., https://youtube.com/...)")
    else:
        uploaded_file = st.file_uploader("Drop Media Payload Bundle", type=["mp3", "wav", "m4a", "mp4", "webm"], label_visibility="collapsed")

    col1, col2 = st.columns([2, 1])
    with col1:
        language = st.selectbox("LLM Processing Language Architecture", ["english", "hinglish"], index=0)
    with col2:
        st.markdown("<div style='padding-top: 28px;'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("🚀 Execute Ingestion Pipeline", use_container_width=True)

# ----------------------------------------------------------------------------
# Pipeline Status Engine
# ----------------------------------------------------------------------------
def run_pipeline_with_progress(source: str, language: str) -> dict:
    status = st.status("Assembling core ingestion arrays...", expanded=True)

    with status:
        st.write("📥 Extraction pass running on targeted stream...")
        chunks = process_input(source)

        st.write("🗣️ Local Whisper compute node computing transcription track...")
        transcript = transcribe_all(chunks, language=language)

        st.write("🏷️ Tokenizing transcription summaries to extract primary title...")
        title = generate_title(transcript)

        st.write("📝 Distilling meeting data down into operational summaries...")
        summary = summarize(transcript)

        st.write("✅ Isolating item deliverables and assigning operational dependencies...")
        action_items = extract_action_items(transcript)

        st.write("📌 Tracking strategic commitments and logging executive locks...")
        key_decisions = extract_key_decisions(transcript)

        st.write("❓ Parsing open unknowns and sorting conversational gaps...")
        open_questions = extract_questions(transcript)

        st.write("🔗 Mapping chunk vectors down into an active context RAG chain layout...")
        rag_chain = build_rag_chain(transcript)

    status.update(label="✨ Processing Sequence Successfully Completed!", state="complete", expanded=False)

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": key_decisions,
        "open_questions": open_questions,
        "rag_chain": rag_chain,
    }

if submitted:
    if input_mode == "YouTube URL" and not youtube_url.strip():
        st.warning("Please hand standard web link coordinates over to the input stream parser.")
    elif input_mode == "Local Document Upload" and uploaded_file is None:
        st.warning("Please feed an audio or video data package directly down the pipeline input node.")
    else:
        if input_mode == "YouTube URL":
            source = youtube_url.strip()
        else:
            suffix = os.path.splitext(uploaded_file.name)[1]
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.write(uploaded_file.read())
            tmp.close()
            source = tmp.name

        try:
            result = run_pipeline_with_progress(source, language)
            st.session_state.result = result
            st.session_state.chat_history = []
            st.session_state.history.append({
                "title": result["title"],
                "time": datetime.now().strftime("%b %d, %H:%M"),
                "result": result,
            })
            st.toast("Intelligence Studio Matrix Active!", icon="✨")
        except Exception as e:
            st.error(f"Pipeline Process Exception Block Intercepted: {e}")

result = st.session_state.result

# ----------------------------------------------------------------------------
# Interactive Results Dashboard Presentation Space
# ----------------------------------------------------------------------------
if result:
    st.markdown(f"<h2 style='font-size:1.6rem; margin-top:2rem; font-weight:700;'>📊 Context Frame: {result['title'] or 'Untitled Session'}</h2>", unsafe_allow_html=True)
    
    # Custom HTML Flex Insertion for Animated Grid Cards
    n_actions = result["action_items"].count("\n") + 1 if result["action_items"] else 0
    n_decisions = result["key_decisions"].count("\n") + 1 if result["key_decisions"] else 0
    word_count = len(result["transcript"].split())
    
    st.markdown(f"""
    <div class="metric-flex-container">
        <div class="animated-metric-card">
            <div class="num-text">{word_count:,}</div>
            <div class="lbl-text">Transcribed Words</div>
        </div>
        <div class="animated-metric-card">
            <div class="num-text">{n_actions}</div>
            <div class="lbl-text">Action Steps Listed</div>
        </div>
        <div class="animated-metric-card">
            <div class="num-text">{n_decisions}</div>
            <div class="lbl-text">Core Decisions Logged</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Core Content Tab Separation Matrix Layout
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Summarized Core", "✅ Targeted Actions", "📌 Critical Roadmap Decisions", "❓ Unresolved Open Points", "📄 Raw Transcribed Logs"
    ])

    with tab1:
        st.markdown(f'<div class="animated-pane">{result["summary"]}</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown(f'<div class="animated-pane">{result["action_items"]}</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown(f'<div class="animated-pane">{result["key_decisions"]}</div>', unsafe_allow_html=True)

    with tab4:
        st.markdown(f'<div class="animated-pane">{result["open_questions"]}</div>', unsafe_allow_html=True)

    with tab5:
        st.text_area("Transcript Raw Log Terminal Output", result["transcript"], height=380, label_visibility="collapsed")

    # ------------------------------------------------------------------
    # Packaging Export Configuration Nodes
    # ------------------------------------------------------------------
    st.markdown("<br><h4 style='font-weight:600; font-size:1.2rem;'>📤 Document Compilation Matrix</h4>", unsafe_allow_html=True)
    
    export_text = (
        f"Title: {result['title']}\n\n"
        f"SUMMARY\n{'-'*40}\n{result['summary']}\n\n"
        f"ACTION ITEMS\n{'-'*40}\n{result['action_items']}\n\n"
        f"KEY DECISIONS\n{'-'*40}\n{result['key_decisions']}\n\n"
        f"OPEN QUESTIONS\n{'-'*40}\n{result['open_questions']}\n\n"
        f"FULL TRANSCRIPT\n{'-'*40}\n{result['transcript']}\n"
    )

    ec1, ec2 = st.columns(2)
    with ec1:
        st.download_button(
            "💾 Download Comprehensive Text Manifest",
            data=export_text,
            file_name=f"intel_manifest_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with ec2:
        def build_pdf(text: str) -> bytes:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import cm
            from reportlab.pdfgen import canvas
            import io

            buf = io.BytesIO()
            c = canvas.Canvas(buf, pagesize=A4)
            width, height = A4
            margin = 2 * cm
            y = height - margin
            c.setFont("Helvetica", 10)
            for line in text.split("\n"):
                while len(line) > 100:
                    c.drawString(margin, y, line[:100])
                    line = line[100:]
                    y -= 14
                    if y < margin:
                        c.showPage()
                        c.setFont("Helvetica", 10)
                        y = height - margin
                c.drawString(margin, y, line)
                y -= 14
                if y < margin:
                    c.showPage()
                    c.setFont("Helvetica", 10)
                    y = height - margin
            c.save()
            buf.seek(0)
            return buf.read()

        try:
            pdf_bytes = build_pdf(export_text)
            st.download_button(
                "🎯 Export Premium PDF Briefcase File",
                data=pdf_bytes,
                file_name=f"intel_portfolio_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except ImportError:
            st.info("💡 Notice: Running `pip install reportlab` enables localized direct printing engines.")

    # ------------------------------------------------------------------
    # Conversational Knowledge Base RAG Core Terminal
    # ------------------------------------------------------------------
    st.markdown("<br><h4 style='font-weight:600; font-size:1.2rem;'>💬 Interrogate Context Layer</h4>", unsafe_allow_html=True)
    st.caption("Probe vector nodes directly via active conversational loops.")

    # Dynamic Native Chat Block Rendering Layout Pipeline
    for q, a in st.session_state.chat_history:
        with st.chat_message("user"):
            st.markdown(q)
        with st.chat_message("assistant"):
            st.markdown(a)

    # Contextual Real-Time Conversation Stream Box Target
    question = st.chat_input("Ask about any milestone inside this conversation data model...")
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Decoding vector records..."):
                answer = ask_question(result["rag_chain"], question)
            st.markdown(answer)
        st.session_state.chat_history.append((question, answer))

else:
    st.markdown(
        """
        <div style="text-align: center; padding: 5rem 2rem; border-radius:24px; background: rgba(255,255,255,0.01); border: 1px dashed rgba(255,255,255,0.05); margin-top:2rem;">
            <div style="font-size: 3.5rem; filter: drop-shadow(0 0 12px rgba(99,102,241,0.4)); margin-bottom: 1rem;">📡</div>
            <h3 style="font-weight: 600; color: #f8fafc; margin-top: 0;">System Status: Standby</h3>
            <p style="font-size: 0.95rem; max-width: 480px; margin: 0.5rem auto 0 auto; color: #64748b; line-height: 1.6;"> Provide a YouTube URL target space or feed a local workspace sound layout cluster bundle into the drop zone window above to compute live datasets.</p>
        </div>
        """, 
        unsafe_allow_html=True
    )