import streamlit as st
import os
from groq import Groq
from pypdf import PdfReader
import time
import pandas as pd
import plotly.express as px
import datetime

# ==========================================
# 1. Page Configuration
# ==========================================
st.set_page_config(
    page_title="DocuMind AI Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Dark Mode state
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

# Initialize Groq Client
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY"))
if not GROQ_API_KEY:
    st.error("⚠️ Groq API Key missing! Please add it to Streamlit Secrets.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

# ==========================================
# 2. Dynamic Dark/Light Theme CSS
# ==========================================
if st.session_state.dark_mode:
    bg_color = "#0e1117"
    card_bg = "#161b22"
    border_color = "#30363d"
    text_color = "#f0f6fc"
    subtext_color = "#8b949e"
    uploader_bg = "#1c2128"
    uploader_border = "#484f58"
    plot_line_color = "#818cf8"
    input_bg = "#1f2937"
    input_text = "#ffffff"
else:
    bg_color = "#F8F9FB"
    card_bg = "#FFFFFF"
    border_color = "#E5E7EB"
    text_color = "#1F2937"
    subtext_color = "#6B7280"
    uploader_bg = "#FFFFFF"
    uploader_border = "#6366F1"
    plot_line_color = "#6366F1"
    input_bg = "#ffffff"
    input_text = "#111827"

st.markdown(f"""
<style>
    .stApp {{
        background-color: {bg_color} !important;
        color: {text_color} !important;
    }}
    
    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}
    
    h1, h2, h3, h4, h5, h6, label, p, span {{
        color: {text_color} !important;
    }}

    [data-testid="stSidebar"] {{
        background-color: {card_bg} !important;
        border-right: 1px solid {border_color};
    }}
    
    .sidebar-doc-heading {{
        color: {subtext_color};
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        margin-top: 20px;
        margin-bottom: 10px;
    }}

    .block-container {{
        padding-top: 2rem !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
    }}

    .creator-credit {{
        color: {subtext_color} !important;
        font-size: 0.95rem;
        font-style: italic;
        margin-top: -10px;
        margin-bottom: 15px;
    }}

    [data-testid="stFileUploader"] {{
        background-color: {uploader_bg} !important;
        border: 2px dashed {uploader_border} !important;
        border-radius: 12px !important;
        padding: 15px !important;
    }}
    
    [data-testid="stFileUploaderDropzone"] {{
        background-color: transparent !important;
    }}

    [data-testid="stFileUploaderDropzone"] button {{
        background-color: {plot_line_color} !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
    }}

    [data-testid="stFileUploaderDropzone"] span {{
        color: {text_color} !important;
    }}

    /* 🎯 Fix Chat Input Typing & Text Color Visibility */
    .stChatInput textarea {{
        color: {input_text} !important;
        background-color: {input_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 8px !important;
    }}

    .stChatInput textarea::placeholder {{
        color: {subtext_color} !important;
    }}

    .action-card {{
        background: {card_bg};
        padding: 18px;
        border-radius: 12px;
        border: 1px solid {border_color};
        text-align: center;
        transition: transform 0.2s ease;
    }}
    
    .action-card:hover {{
        transform: translateY(-4px);
        border-color: {plot_line_color};
    }}
    
    .action-title {{
        font-weight: 600;
        color: {text_color};
        margin-top: 5px;
    }}
    
    .action-desc {{
        font-size: 0.8rem;
        color: {subtext_color};
    }}

    .info-panel-card {{
        background: {card_bg};
        padding: 18px;
        border-radius: 12px;
        border: 1px solid {border_color};
        margin-bottom: 15px;
    }}

    #MainMenu, footer, header {{visibility: hidden;}}
    [data-testid="stHeader"] {{display:none;}}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. Document Extraction & State
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pipeline_status" not in st.session_state:
    st.session_state.pipeline_status = {
        "Reading Documents": "Pending",
        "Extracting Content": "Pending",
        "Building Context": "Pending",
        "Generating Insights": "Pending"
    }

def read_document(file):
    text = ""
    if file.name.endswith(".pdf"):
        reader = PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() or ""
    else:
        text = file.read().decode("utf-8")
    return text

# ==========================================
# 4. App Layout (Three Columns)
# ==========================================
sidebar_col, main_col, info_col = st.columns([1.5, 6, 2.5], gap="large")

# ------------------------------------------
# COLUMN 1: Sidebar
# ------------------------------------------
with sidebar_col:
    st.markdown("### ⚡ DocuMind")
    
    dark_mode_toggle = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    if dark_mode_toggle != st.session_state.dark_mode:
        st.session_state.dark_mode = dark_mode_toggle
        st.rerun()

    st.divider()
    
    st.markdown("#### **Navigation**")
    st.markdown("🏠 **Workspace**")
    st.markdown("📂 **Collections**")
    st.markdown("🕒 **History**")
    st.markdown("⚙️ **Settings**")
    
    st.markdown('<p class="sidebar-doc-heading">DOCUMENTS</p>', unsafe_allow_html=True)
    
    mock_docs = [
        {"name": "Annual_Report_2024.pdf", "icon": "📄"},
        {"name": "Market_Research.txt", "icon": "📄"},
        {"name": "Product_Manual.pdf", "icon": "📄"}
    ]
    
    for doc in mock_docs:
        col1, col2 = st.columns([1, 5])
        col1.write(doc["icon"])
        col2.write(f"**{doc['name']}**")

    st.divider()
    st.caption("🔒 **Cloud Powered & Fast** via Groq (Llama 3.3)")
    st.caption("👨‍💻 Developed by **Muhammad Shayan**")

# ------------------------------------------
# COLUMN 2: Main Application Area
# ------------------------------------------
with main_col:
    current_hour = datetime.datetime.now().hour
    
    if 5 <= current_hour < 12:
        greeting = "Good morning 👋"
        tagline = "What would you like to know today?"
    elif 12 <= current_hour < 17:
        greeting = "Good afternoon ☀️"
        tagline = "What would you like to know today?"
    elif 17 <= current_hour < 22:
        greeting = "Good evening 🌆"
        tagline = "What would you like to know today?"
    else:
        greeting = "Good evening 🦉"
        tagline = "Night owl mode activated 🌙 Burning the midnight oil?"

    st.markdown(f"## {greeting}")
    st.markdown(f"### **{tagline}**")
    st.markdown('<p class="creator-credit">An AI Agent workspace engineered by Muhammad Shayan.</p>', unsafe_allow_html=True)

    # Document Upload Area
    st.markdown("#### 📂 **Upload Document**")
    uploaded_file = st.file_uploader(
        "Choose a PDF or TXT file to analyze",
        type=["pdf", "txt"],
        label_visibility="visible"
    )

    current_doc_text = ""
    if uploaded_file:
        with st.spinner("Processing document..."):
            st.session_state.pipeline_status["Reading Documents"] = "In Progress"
            time.sleep(0.2)
            current_doc_text = read_document(uploaded_file)
            st.session_state.pipeline_status["Reading Documents"] = "Completed"
            st.session_state.pipeline_status["Extracting Content"] = "Completed"
            st.success(f"✅ Loaded: **{uploaded_file.name}**")
    else:
        st.info("👈 Please upload a document to begin.")

    # Quick Action Cards
    st.markdown("#### ✨ **Quick Actions**")
    q_col1, q_col2, q_col3, q_col4 = st.columns(4)
    
    actions = [
        {"icon": "📝", "title": "Summarize", "desc": "Get key insights"},
        {"icon": "🔍", "title": "Explain", "desc": "Understand deeply"},
        {"icon": "📊", "title": "Extract Data", "desc": "Tables, metrics"},
        {"icon": "⚠️", "title": "Find Risks", "desc": "Identify issues"}
    ]
    
    with q_col1:
        st.markdown(f'<div class="action-card"><div>{actions[0]["icon"]}</div><div class="action-title">{actions[0]["title"]}</div><div class="action-desc">{actions[0]["desc"]}</div></div>', unsafe_allow_html=True)
    with q_col2:
        st.markdown(f'<div class="action-card"><div>{actions[1]["icon"]}</div><div class="action-title">{actions[1]["title"]}</div><div class="action-desc">{actions[1]["desc"]}</div></div>', unsafe_allow_html=True)
    with q_col3:
        st.markdown(f'<div class="action-card"><div>{actions[2]["icon"]}</div><div class="action-title">{actions[2]["title"]}</div><div class="action-desc">{actions[2]["desc"]}</div></div>', unsafe_allow_html=True)
    with q_col4:
        st.markdown(f'<div class="action-card"><div>{actions[3]["icon"]}</div><div class="action-title">{actions[3]["title"]}</div><div class="action-desc">{actions[3]["desc"]}</div></div>', unsafe_allow_html=True)

    # Chat Conversation Area
    st.markdown("---")
    st.markdown("#### 💬 **Conversation**")
    
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    if prompt := st.chat_input("Ask anything about your documents..."):
        if not uploaded_file:
            st.warning("⚠️ Please upload a document first!")
        else:
            st.session_state.pipeline_status["Building Context"] = "In Progress"
            
            st.session_state.messages.append({"role": "user", "content": prompt})
            with chat_container.chat_message("user"):
                st.markdown(prompt)

            with chat_container.chat_message("assistant"):
                with st.spinner("DocuMind is thinking..."):
                    try:
                        full_prompt = f"Context from uploaded document:\n{current_doc_text[:15000]}\n\nUser Question: {prompt}\nAnswer accurately based on context:"
                        
                        # Fixed Groq API Call
                        response = client.chat.completions.create(
                            messages=[{"role": "user", "content": full_prompt}],
                            model="llama-3.3-70b-versatile"
                        )
                        
                        answer = response.choices[0].message.content
                        st.markdown(answer)
                        
                        st.session_state.pipeline_status["Building Context"] = "Completed"
                        st.session_state.pipeline_status["Generating Insights"] = "Completed"
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                        
                    except Exception as e:
                        st.error(f"Error generating response: {e}")

# ------------------------------------------
# COLUMN 3: Info Panel (Right)
# ------------------------------------------
with info_col:
    # AI Engine Status
    st.markdown('<div class="info-panel-card">', unsafe_allow_html=True)
    st.markdown("📡 **AI Engine Status**")
    st.caption("Model: `Llama 3.3 (Groq)`")
    st.success("Ready to assist you")
    st.markdown('</div>', unsafe_allow_html=True)

    # Today's Activity Chart
    st.markdown('<div class="info-panel-card">', unsafe_allow_html=True)
    st.markdown("**Today's Activity**")
    
    df = pd.DataFrame({
        'Time': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        'Activity': [5, 10, 8, 15, 20, 18, 25, 30, 28, 35]
    })
    
    fig = px.line(df, x='Time', y='Activity')
    fig.update_layout(
        height=100,
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis_visible=False,
        yaxis_visible=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    fig.update_traces(line_color=plot_line_color, line_width=3)
    
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    
    c1, c2 = st.columns(2)
    c1.metric("Processed", "12")
    c2.metric("Accuracy", "98%")
    st.markdown('</div>', unsafe_allow_html=True)

    # Pipeline Status
    st.markdown('<div class="info-panel-card">', unsafe_allow_html=True)
    st.markdown("**Processing Pipeline**")
    
    status_map = {
        "Pending": "⚪",
        "In Progress": "🔄",
        "Completed": "✅"
    }
    
    for step, status in st.session_state.pipeline_status.items():
        col_icon, col_step = st.columns([1, 6])
        col_icon.write(status_map[status])
        col_step.markdown(f"**{step}**")
        col_step.caption(status)
        
    st.markdown('</div>', unsafe_allow_html=True)
