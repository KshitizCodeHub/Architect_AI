import streamlit as st
import time
import os
import re
import zipfile
import io

from agent.graph import agent
from agent.runner import generate_project

def create_project_zip(project_path):
    """Create a ZIP file containing all project files"""
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        # Walk through all files in the project directory
        for root, dirs, files in os.walk(project_path):
            for file in files:
                file_path = os.path.join(root, file)
                # Create archive name (relative path from project root)
                arcname = os.path.relpath(file_path, project_path)
                zip_file.write(file_path, arcname)
    
    zip_buffer.seek(0)
    return zip_buffer.getvalue()

# Page config
st.set_page_config(
    page_title="Architect AI - Autonomous Code Generator",
    page_icon="🛠️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark sleek theme - Enhanced version
st.markdown("""
<style>
    /* Only hide the menu and footer - leave header completely alone */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Make header transparent but keep minimal space */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 60px !important;
        min-height: 60px !important;
        padding: 0px !important;
    }
    
    /* Add top padding to main content so it's not cut off */
    .main .block-container {
        padding-top: 2rem !important;
        transition: all 0.3s ease !important;
    }
    
    /* Smooth page transitions */
    .stApp {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    /* Enhanced main content area */
    .main {
        transition: margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    /* Ensure main content takes full width when sidebar is collapsed */
    .stApp:not(:has([data-testid="stSidebar"][aria-expanded="true"])) .main {
        margin-left: 0px !important;
    }
    
    /* Smooth form animations */
    .stTextArea textarea {
        transition: all 0.2s ease !important;
    }
    
    .stTextArea textarea:focus {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 212, 255, 0.2) !important;
    }
    
    /* Clean sidebar styling */
    [data-testid="stSidebar"] {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        min-width: 280px !important;
        max-width: 320px !important;
    }
    
    [data-testid="stSidebar"] > div {
        padding: 1rem 1.5rem !important;
    }
    
    /* Hide the sidebar collapse area text */
    [data-testid="stSidebar"] .css-1d391kg, 
    [data-testid="stSidebar"] .css-17eq0hr {
        display: none !important;
    }
    
    /* Clean sidebar background */
    [data-testid="stSidebar"] .css-1lcbmhc {
        background: rgba(26, 26, 46, 0.95) !important;
        backdrop-filter: blur(20px) !important;
    }
    
    /* Hide sidebar vertical text when collapsed */
    [data-testid="stSidebar"][aria-expanded="false"] {
        width: 0px !important;
        min-width: 0px !important;
        padding: 0px !important;
        overflow: hidden !important;
    }
    
    [data-testid="stSidebar"][aria-expanded="false"] > div {
        display: none !important;
    }
    
    /* Hide any remaining sidebar artifacts */
    .css-1rs6os, .css-17eq0hr, .css-1d391kg {
        display: none !important;
    }
    
    /* Keep sidebar toggle visible and styled with smooth animations */
    button[data-testid="collapsedControl"] {
        position: fixed !important;
        top: 15px !important;
        left: 15px !important;
        z-index: 1000 !important;
        background: linear-gradient(135deg, #00d4ff, #7b2cbf) !important;
        border: none !important;
        border-radius: 50% !important;
        color: white !important;
        font-size: 16px !important;
        width: 45px !important;
        height: 45px !important;
        box-shadow: 0 4px 20px rgba(0, 212, 255, 0.3) !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
        backdrop-filter: blur(10px) !important;
    }
    
    button[data-testid="collapsedControl"]:hover {
        transform: scale(1.15) rotate(5deg) !important;
        box-shadow: 0 8px 25px rgba(123, 44, 191, 0.5) !important;
        background: linear-gradient(135deg, #7b2cbf, #00d4ff) !important;
    }
    
    button[data-testid="collapsedControl"]:active {
        transform: scale(0.95) !important;
        transition: all 0.1s ease !important;
    }
    
    /* Enhanced progress bar styling */
    .stProgress .st-bo {
        background: linear-gradient(90deg, #00d4ff, #7b2cbf) !important;
        border-radius: 10px !important;
        height: 8px !important;
        transition: all 0.3s ease !important;
    }
    
    .stProgress {
        background: rgba(255, 255, 255, 0.1) !important;
        border-radius: 10px !important;
        overflow: hidden !important;
    }
    
    /* Smooth metric animations */
    [data-testid="metric-container"] {
        transition: all 0.2s ease !important;
    }
    
    [data-testid="metric-container"]:hover {
        transform: translateY(-2px) !important;
        background: rgba(0, 212, 255, 0.05) !important;
        border-radius: 8px !important;
    }
    
    /* Remove anchor links */
    .stMarkdown h1 a, .stMarkdown h2 a, .stMarkdown h3 a {display: none !important;}
    
    /* Main background with animated gradient */
    .stApp {
        background: #0a0a0a;
        background-image: 
            radial-gradient(at 40% 20%, rgba(0, 212, 255, 0.08) 0px, transparent 50%),
            radial-gradient(at 80% 0%, rgba(123, 44, 191, 0.08) 0px, transparent 50%),
            radial-gradient(at 20% 80%, rgba(0, 212, 255, 0.04) 0px, transparent 50%);
        animation: gradientShift 15s ease infinite;
    }
    
    @keyframes gradientShift {
        0%, 100% {
            background-position: 0% 0%;
        }
        50% {
            background-position: 100% 100%;
        }
    }
    
    /* Container - centered */
    .block-container {
        max-width: 900px !important;
        padding: 3rem 2rem !important;
        animation: fadeIn 0.6s ease-out;
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a1a 0%, #0f0f0f 100%);
        border-right: 1px solid #2a2a2a;
    }
    
    /* Title with glow effect */
    .main-title {
        font-size: 3.5rem !important;
        font-weight: 900 !important;
        background: linear-gradient(90deg, #00d4ff 0%, #7b2cbf 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        line-height: 1.1 !important;
        animation: titleGlow 3s ease-in-out infinite;
        filter: drop-shadow(0 0 30px rgba(0, 212, 255, 0.3));
    }
    
    @keyframes titleGlow {
        0%, 100% {
            filter: drop-shadow(0 0 30px rgba(0, 212, 255, 0.3));
        }
        50% {
            filter: drop-shadow(0 0 40px rgba(123, 44, 191, 0.4));
        }
    }

    .subtitle {
        font-size: 0.85rem !important;
        color: #666 !important;
        letter-spacing: 3px !important;
        text-transform: uppercase;
        text-align: center;
        margin-bottom: 3rem !important;
        animation: fadeIn 0.8s ease-out 0.3s backwards;
    }
    
    /* Text area with better focus state */
    .stTextArea {
        margin-bottom: 1.5rem;
    }
    
    .stTextArea textarea {
        background: #141414 !important;
        color: #fff !important;
        border: 1px solid #2a2a2a !important;
        border-radius: 14px !important;
        padding: 20px !important;
        font-size: 15px !important;
        min-height: 140px !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        line-height: 1.6 !important;
    }
    
    .stTextArea textarea:focus {
        border-color: #00d4ff !important;
        box-shadow: 0 0 0 1px #00d4ff, 0 0 25px rgba(0, 212, 255, 0.2) !important;
        background: #1a1a1a !important;
        transform: translateY(-2px);
    }
    
    .stTextArea textarea::placeholder {
        color: #555 !important;
        font-style: italic;
    }
    
    /* Enhanced buttons with ripple effect */
    .stButton > button {
        width: 100% !important;
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 18px 32px !important;
        font-weight: 600 !important;
        font-size: 15px !important;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        box-shadow: 0 4px 20px rgba(0, 212, 255, 0.3) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: translate(-50%, -50%);
        transition: width 0.6s, height 0.6s;
    }
    
    .stButton > button:hover::before {
        width: 300px;
        height: 300px;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 8px 35px rgba(0, 212, 255, 0.5) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0) scale(0.98) !important;
    }
    
    /* Enhanced metrics with hover effect */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #141414 0%, #1a1a1a 100%);
        border: 1px solid #2a2a2a;
        border-radius: 14px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        cursor: default;
    }
    
    [data-testid="stMetric"]:hover {
        transform: translateY(-5px) scale(1.05);
        border-color: #00d4ff;
        box-shadow: 0 10px 30px rgba(0, 212, 255, 0.2);
        background: linear-gradient(135deg, #1a1a1a 0%, #141414 100%);
    }
    
    [data-testid="stMetricValue"] {
        color: #00d4ff !important;
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        text-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
    }
    
    [data-testid="stMetricLabel"] {
        color: #888 !important;
        font-size: 0.75rem !important;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
    }
    
    /* Enhanced alerts with icons and animations */
    .stAlert {
        border-radius: 14px !important;
        border: 1px solid #2a2a2a !important;
        padding: 1.3rem 1.7rem !important;
        animation: slideIn 0.4s ease-out;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .stInfo {
        background: linear-gradient(135deg, #0a1929 0%, #0d1b2a 100%) !important;
        border-left: 4px solid #00d4ff !important;
    }
    
    .stSuccess {
        background: linear-gradient(135deg, #0a2917 0%, #0d2118 100%) !important;
        border-left: 4px solid #00ff88 !important;
        animation: successPulse 0.6s ease-out;
    }
    
    @keyframes successPulse {
        0% {
            transform: scale(0.95);
        }
        50% {
            transform: scale(1.02);
        }
        100% {
            transform: scale(1);
        }
    }
    
    .stWarning {
        background: linear-gradient(135deg, #2a2310 0%, #221c0d 100%) !important;
        border-left: 4px solid #ffaa00 !important;
    }
    
    .stError {
        background: linear-gradient(135deg, #2a1010 0%, #220d0d 100%) !important;
        border-left: 4px solid #ff3366 !important;
        animation: shake 0.5s ease-out;
    }
    
    @keyframes shake {
        0%, 100% {transform: translateX(0);}
        25% {transform: translateX(-10px);}
        75% {transform: translateX(10px);}
    }
    
    /* Enhanced progress bar with pulse */
    .stProgress > div > div {
        background: linear-gradient(90deg, #00d4ff 0%, #7b2cbf 50%, #00d4ff 100%) !important;
        background-size: 200% 100%;
        animation: progressShine 2s ease-in-out infinite;
        height: 8px !important;
        border-radius: 10px !important;
    }
    
    @keyframes progressShine {
        0% {
            background-position: 200% 0;
        }
        100% {
            background-position: -200% 0;
        }
    }
    
    .stProgress > div {
        background: #1a1a1a !important;
        border-radius: 10px !important;
        overflow: hidden;
    }
    
    /* Enhanced code blocks */
    code {
        background: linear-gradient(135deg, #141414 0%, #1a1a1a 100%) !important;
        color: #00d4ff !important;
        padding: 4px 10px !important;
        border-radius: 8px !important;
        border: 1px solid #2a2a2a;
        font-family: 'Fira Code', 'Consolas', 'Monaco', monospace !important;
        font-size: 13px !important;
        transition: all 0.2s ease;
    }
    
    code:hover {
        border-color: #00d4ff;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.2);
    }
    
    pre {
        background: linear-gradient(135deg, #141414 0%, #1a1a1a 100%) !important;
        border: 1px solid #2a2a2a !important;
        border-radius: 14px !important;
        padding: 1.5rem !important;
        transition: all 0.3s ease;
    }
    
    pre:hover {
        border-color: #00d4ff;
        box-shadow: 0 5px 20px rgba(0, 212, 255, 0.15);
    }
    
    /* Sidebar buttons with better hover */
    [data-testid="stSidebar"] .stButton > button {
        background: #1a1a1a !important;
        color: #00d4ff !important;
        border: 1px solid #2a2a2a !important;
        font-size: 13px !important;
        text-transform: none;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    [data-testid="stSidebar"] .stButton > button:hover {
        background: linear-gradient(135deg, #2a2a2a 0%, #1f1f1f 100%) !important;
        border-color: #00d4ff !important;
        transform: translateX(5px) !important;
        box-shadow: -3px 0 10px rgba(0, 212, 255, 0.3) !important;
    }
    
    /* Enhanced scrollbar */
    ::-webkit-scrollbar {width: 10px; height: 10px;}
    ::-webkit-scrollbar-track {
        background: #0a0a0a;
        border-radius: 5px;
    }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #2a2a2a 0%, #1a1a1a 100%);
        border-radius: 5px;
        border: 2px solid #0a0a0a;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #00d4ff 0%, #7b2cbf 100%);
    }
    
    /* Enhanced expander */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #141414 0%, #1a1a1a 100%) !important;
        border: 1px solid #2a2a2a !important;
        border-radius: 12px !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        padding: 1rem !important;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: #00d4ff !important;
        transform: translateX(5px);
        box-shadow: -3px 0 15px rgba(0, 212, 255, 0.2);
    }
    
    /* Loading spinner enhancement */
    .stSpinner > div {
        border-top-color: #00d4ff !important;
        border-right-color: #7b2cbf !important;
        animation: spin 0.8s linear infinite;
    }
    
    /* Tooltip-like effect for headers */
    .section-header {
        position: relative;
        display: inline-block;
    }
    
    .section-header::after {
        content: '';
        position: absolute;
        bottom: -4px;
        left: 0;
        width: 0;
        height: 2px;
        background: linear-gradient(90deg, #00d4ff 0%, #7b2cbf 100%);
        transition: width 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .section-header:hover::after {
        width: 100%;
    }

    /* Responsive polish */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 2rem !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        .main-title {
            font-size: 2.4rem !important;
        }
        .subtitle {
            font-size: 0.7rem !important;
            letter-spacing: 2px !important;
            margin-bottom: 1.5rem !important;
        }
        [data-testid="stSidebar"] {
            min-width: 240px !important;
            max-width: 260px !important;
        }
        .stButton > button {
            padding: 14px 20px !important;
        }
    }

    @media (max-width: 480px) {
        .main-title {
            font-size: 1.9rem !important;
        }
        .stTextArea textarea {
            font-size: 16px !important;
        }
    }
</style>
""", unsafe_allow_html=True)



# Initialize session state
if 'prompt_input' not in st.session_state:
    st.session_state.prompt_input = ""
if 'result' not in st.session_state:
    st.session_state.result = None
if 'project_root' not in st.session_state:
    st.session_state.project_root = None
if 'run_status' not in st.session_state:
    st.session_state.run_status = "idle"
if 'error_message' not in st.session_state:
    st.session_state.error_message = None
if 'missing_files' not in st.session_state:
    st.session_state.missing_files = []
if 'planned_count' not in st.session_state:
    st.session_state.planned_count = 0
if 'present_count' not in st.session_state:
    st.session_state.present_count = 0
if 'actual_files' not in st.session_state:
    st.session_state.actual_files = []
if 'total_size' not in st.session_state:
    st.session_state.total_size = 0
if 'last_prompt' not in st.session_state:
    st.session_state.last_prompt = ""
if 'last_recursion_limit' not in st.session_state:
    st.session_state.last_recursion_limit = 100
if 'generation_time' not in st.session_state:
    st.session_state.generation_time = 0.0


def _format_size(num_bytes):
    value = float(max(int(num_bytes), 0))
    for unit in ["B", "KB", "MB", "GB"]:
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{value:.1f} GB"


def _has_groq_key():
    try:
        if hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
            if st.secrets["GROQ_API_KEY"]:
                return True
    except Exception:
        pass
    return bool(os.getenv("GROQ_API_KEY", "").strip())


def _safe_zip_name(prompt, max_len=60):
    cleaned = re.sub(r"[^\w\s-]", "", (prompt or "").lower())
    cleaned = re.sub(r"\s+", "_", cleaned.strip())
    cleaned = cleaned.strip("-_")
    if not cleaned:
        cleaned = "project"
    return f"{cleaned[:max_len].strip('-_')}_project.zip"


def _file_exists(root, path):
    if not root or not path:
        return False
    root_abs = os.path.abspath(root)
    candidate = os.path.abspath(os.path.join(root_abs, path))
    try:
        if os.path.commonpath([root_abs, candidate]) != root_abs:
            return False
    except ValueError:
        return False
    return os.path.isfile(candidate)


def render_last_result():
    """Render the most recent run from session state, including partial results."""

    result = st.session_state.result
    root = st.session_state.project_root
    status = st.session_state.run_status

    if not result and not root:
        return

    st.markdown("---")

    if status == "success":
        st.success("Project generated successfully.")
    elif status == "partial":
        st.warning("Project generated with issues. Some planned files are missing.")
    else:
        st.error("Project generation did not complete.")

    if st.session_state.error_message:
        st.warning(f"Generation detail: {st.session_state.error_message}")

    st.markdown(f"### 📝 Last prompt")
    st.write(f"> {st.session_state.last_prompt}")
    st.caption(f"Recursion limit: {st.session_state.last_recursion_limit}")

    plan = result.get("plan") if isinstance(result, dict) else None
    if plan:
        st.markdown(f"### 📁 {plan.get('name') or 'Project'}")
        if plan.get("description"):
            st.write(plan["description"])
        st.caption(f"Stack: {plan.get('techstack') or 'Unknown'}")
        features = plan.get("features") or []
        if features:
            st.markdown("**Features:** " + " · ".join(str(feature) for feature in features))

    col1, col2, col3 = st.columns(3)
    col1.metric("⏱️ Time", f"{st.session_state.generation_time:.1f}s")
    if st.session_state.planned_count:
        col2.metric(
            "📄 Files",
            f"{st.session_state.present_count}/{st.session_state.planned_count}",
        )
    else:
        col2.metric("📄 Files", f"{len(st.session_state.actual_files)}")
    col3.metric("💾 Size", _format_size(st.session_state.total_size))

    if (
        status == "partial"
        and st.session_state.planned_count
        and st.session_state.present_count < st.session_state.planned_count
    ):
        missing = st.session_state.missing_files[:8]
        extra = (
            f" and {len(st.session_state.missing_files) - 8} more"
            if len(st.session_state.missing_files) > 8
            else ""
        )
        st.warning("Missing files: " + ", ".join(f"`{path}`" for path in missing) + extra)

    st.markdown("### 📁 Generated Files")
    plan_files = (plan or {}).get("files") or []
    if plan_files:
        for file_info in plan_files:
            path = file_info.get("path", "")
            present = _file_exists(root, path)
            icon = "✅" if present else "⚠️"
            purpose = file_info.get("purpose") or "Generated file"
            st.markdown(f"- {icon} **`{path}`** — {purpose}")
    elif st.session_state.actual_files:
        for path in st.session_state.actual_files:
            st.markdown(f"- ✅ `{path}`")
    else:
        st.warning("No files were generated.")

    if root:
        st.markdown("### 📂 Project Location")
        st.code(root, language="bash")

    if root and os.path.isdir(root):
        st.markdown("### 👁️ File Preview")
        file_list = []
        for dirpath, _, filenames in os.walk(root):
            for filename in filenames:
                full_path = os.path.join(dirpath, filename)
                rel_path = os.path.relpath(full_path, root)
                file_list.append(rel_path)
        file_list.sort()
        if file_list:
            selected_file = st.selectbox("Select a file to preview", file_list, key="preview_file")
            if selected_file:
                full_path = os.path.join(root, selected_file)
                try:
                    with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                        content = f.read()
                    if len(content) > 50000:
                        content = content[:50000] + "\n... (truncated)"
                    ext = os.path.splitext(selected_file)[1].lower()
                    lang_map = {
                        ".py": "python", ".js": "javascript", ".ts": "typescript",
                        ".html": "html", ".css": "css", ".json": "json",
                        ".md": "markdown", ".yaml": "yaml", ".yml": "yaml",
                        ".txt": "text", ".sh": "bash", ".sql": "sql",
                    }
                    lang = lang_map.get(ext, "text")
                    st.code(content, language=lang)
                except Exception as e:
                    st.error(f"Could not read file: {e}")
        else:
            st.info("No files to preview.")
        is_complete = status == "success"
        st.download_button(
            "📦 Download ZIP" if is_complete else "📦 Download Partial ZIP",
            data=zip_data,
            file_name=_safe_zip_name(st.session_state.last_prompt),
            mime="application/zip",
            type="primary" if is_complete else "secondary",
            use_container_width=True,
        )
    else:
        st.warning("No files are available for download.")

    with st.expander("🚀 Next Steps", expanded=False):
        st.markdown(
            "1. Download and extract the ZIP.\n"
            "2. Open the main HTML file in a browser for static projects.\n"
            "3. Follow the project README for any backend or setup instructions."
        )


# Header
st.markdown("""
<div style="text-align: center; margin-bottom: 3rem;">
    <div class="main-title">🛠️ ARCHITECT AI</div>
    <div class="subtitle">Autonomous Code Generation Agent</div>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<p style="font-size: 1.3rem; color: #e0e0e0; font-weight: 700;">⚙️ Settings</p>', unsafe_allow_html=True)
    
    recursion_limit = st.slider("Recursion Limit", 50, 200, 100, 10, 
                               help="Controls AI decision steps: Lower = Faster/Simpler, Higher = More Complex/Detailed")
    
    timeout_seconds = st.slider(
        "Max Generation Time (s)", 60, 600, 300, 30,
        help="Stop generation after this many seconds to avoid runaway runs.",
    )
    
    # Store in session state for dynamic examples
    st.session_state.recursion_limit = recursion_limit
    
    # Add helpful explanation
    if recursion_limit <= 75:
        st.caption("⚡ **Fast Mode** - Quick, simple projects")
    elif recursion_limit <= 125:
        st.caption("⚖️ **Balanced** - Good for most projects")
    else:
        st.caption("🔥 **Complex Mode** - Detailed, feature-rich projects")
    
    st.markdown("---")
    st.markdown('<p style="font-size: 1.3rem; color: #e0e0e0; font-weight: 700;">📊 Info</p>', unsafe_allow_html=True)
    st.info("""
    **Architect AI** uses a 3-agent workflow:
    - 🧠 **Planner**: Analyzes your request
    - 🏗️ **Architect**: Creates tasks
    - 💻 **Coder**: Writes code
    """)
    
    st.markdown("---")
    st.markdown('<p style="font-size: 1.2rem; color: #e0e0e0; font-weight: 700; margin-bottom: 0.5rem;">💡 Examples</p>', unsafe_allow_html=True)
    
    # Dynamic examples based on recursion limit
    if recursion_limit <= 75:
        # Fast Mode - Simple projects
        examples = [
            ("🧮 Calculator", "Create a simple calculator with HTML, CSS, and JavaScript"),
            ("📝 Todo List", "Build a basic todo list with local storage"),
            ("🎲 Dice Game", "Create a simple dice rolling game")
        ]
    elif recursion_limit <= 125:
        # Balanced Mode - Moderate complexity
        examples = [
            ("🧮 Calculator", "Create a calculator web app with HTML, CSS, and JavaScript with memory functions"),
            ("📝 Todo List", "Build a todo list app with local storage, filters, and edit functionality"),
            ("🔌 REST API", "Create a FastAPI REST API with SQLite database and basic CRUD operations")
        ]
    else:
        # Complex Mode - Advanced projects
        examples = [
            ("🧮 Calculator", "Create an advanced calculator with HTML, CSS, and JavaScript featuring scientific functions, history, and keyboard support"),
            ("📝 Todo List", "Build a comprehensive todo list app with local storage, categories, due dates, search, and import/export features"),
            ("🔌 REST API", "Create a complete FastAPI REST API with SQLite database, authentication, data validation, and API documentation")
        ]
    
    # Custom CSS for compact example buttons
    st.markdown("""
    <style>
    .compact-example {
        margin: 0.3rem 0 !important;
        padding: 0.4rem 0.8rem !important;
        font-size: 0.85rem !important;
        background: linear-gradient(45deg, rgba(0, 212, 255, 0.1), rgba(123, 44, 191, 0.1)) !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
        width: 100% !important;
    }
    .compact-example:hover {
        background: linear-gradient(45deg, rgba(0, 212, 255, 0.2), rgba(123, 44, 191, 0.2)) !important;
        border-color: rgba(0, 212, 255, 0.5) !important;
        transform: translateY(-1px) !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    for i, (short, full) in enumerate(examples):
        if st.button(short, key=f"ex_{i}", help=full):
            st.session_state.prompt_input = full

    st.markdown("---")
    st.markdown("### 🔑 API Status")
    if _has_groq_key():
        st.success("Groq API key configured")
        st.caption("Validity is checked when you run a generation.")
    else:
        st.error("Groq API key missing")
        st.caption("Add `GROQ_API_KEY` to `.env` or Streamlit secrets, then restart.")

# Main input
st.markdown('<p style="font-size: 1.3rem; color: #e0e0e0; font-weight: 700; text-align: center; margin-bottom: 1rem;">What do you want to build?</p>', unsafe_allow_html=True)

user_prompt = st.text_area(
    "Project Description",
    value=st.session_state.prompt_input,
    height=140,
    placeholder="e.g., Create a modern todo app with HTML, CSS, and JavaScript with dark mode toggle...",
    label_visibility="collapsed"
)

generate_button = st.button(
    "✨ Generate Project",
    type="primary",
    disabled=not _has_groq_key(),
)

if not _has_groq_key():
    st.info("Add a Groq API key in the sidebar to enable generation.")

if generate_button and not user_prompt:
    st.warning("⚠️ Please enter a project description first!")
elif generate_button and user_prompt:
    # Clear the previous run so a failure cannot leave stale success content.
    st.session_state.result = None
    st.session_state.project_root = None
    st.session_state.run_status = "running"
    st.session_state.error_message = None
    st.session_state.missing_files = []
    st.session_state.planned_count = 0
    st.session_state.present_count = 0
    st.session_state.actual_files = []
    st.session_state.total_size = 0
    st.session_state.last_prompt = user_prompt
    st.session_state.last_recursion_limit = recursion_limit
    st.session_state.generation_time = 0.0

    progress_bar = st.progress(0)
    status_text = st.empty()

    status_container = st.container()
    with status_container:
        col1, col2, col3 = st.columns(3)
        planner_status = col1.empty()
        architect_status = col2.empty()
        coder_status = col3.empty()

    def update_ui(planner_md, architect_md, coder_md, message, progress):
        planner_status.markdown(planner_md)
        architect_status.markdown(architect_md)
        coder_status.markdown(coder_md)
        status_text.text(message)
        progress_bar.progress(max(0, min(100, int(progress))))

    update_ui(
        "⏳ **Planner** - Starting...",
        "⏸ **Architect** - Waiting...",
        "⏸ **Coder** - Waiting...",
        "Starting agent...",
        0,
    )

    def on_update(event):
        stage = event.get("stage")
        if stage == "planner":
            update_ui(
                "✅ **Planner** - Complete",
                "⏳ **Architect** - Waiting...",
                "⏸ **Coder** - Waiting...",
                event.get("message", "Planner: complete"),
                event.get("progress", 12),
            )
        elif stage == "architect":
            update_ui(
                "✅ **Planner** - Complete",
                "✅ **Architect** - Complete",
                "🚀 **Coder** - Starting...",
                event.get("message", "Architect: complete"),
                event.get("progress", 30),
            )
        elif stage == "coder":
            if event.get("done"):
                update_ui(
                    "✅ **Planner** - Complete",
                    "✅ **Architect** - Complete",
                    f"✅ **Coder** - Complete ({event.get('total', 0)} steps)",
                    event.get("message", "Coder: complete"),
                    100,
                )
            else:
                update_ui(
                    "✅ **Planner** - Complete",
                    "✅ **Architect** - Complete",
                    f"🚀 **Coder** - Writing file {event.get('step', 0)}/{event.get('total', 0)}",
                    event.get("message", "Coder: working..."),
                    event.get("progress", 40),
                )
        elif stage == "error":
            update_ui(
                "⚠️ **Planner/Architect** - Stopped",
                "⚠️ **Architect/Coder** - Stopped",
                "⚠️ **Coder** - Stopped",
                event.get("message", "Generation failed"),
                0,
            )

    run = generate_project(
        agent=agent,
        user_prompt=user_prompt,
        recursion_limit=recursion_limit,
        on_update=on_update,
        timeout_seconds=timeout_seconds,
    )

    st.session_state.result = run["result"]
    st.session_state.project_root = run["project_root"]
    st.session_state.run_status = run["status"]
    st.session_state.error_message = run["error"]
    st.session_state.missing_files = run["missing_files"]
    st.session_state.planned_count = run["planned_count"]
    st.session_state.present_count = run["present_count"]
    st.session_state.actual_files = run["actual_files"]
    st.session_state.total_size = run["total_size"]
    st.session_state.generation_time = run["elapsed_seconds"]
    st.rerun()

if st.session_state.result or st.session_state.project_root:
    render_last_result()

# Footer
with st.expander("📈 System Information", expanded=False):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **Model Configuration**
        - Model: Groq (openai/gpt-oss-120b)
        - Framework: LangGraph
        - Agents: 3 (Planner, Architect, Coder)
        """)
    with col2:
        st.markdown("""
        **Capabilities**
        - File Operations: 4 tools
        - Pattern: ReAct (Reasoning + Acting)
        - Latency: depends on model and step count
        """)

st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 20px;'>
    <p style='color: #666; font-size: 0.9rem;'>
        Built with ❤️ using <span style='color: #00d4ff;'>LangGraph</span> & <span style='color: #00d4ff;'>Groq</span>
    </p>
    <p style='color: #999; font-size: 0.8rem; margin-top: 10px;'>
        <strong style='background: linear-gradient(90deg, #00d4ff 0%, #7b2cbf 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
            Architect AI
        </strong> - Transforming Ideas into Code
    </p>
</div>
""", unsafe_allow_html=True)
