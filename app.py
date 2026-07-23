import streamlit as st
import os
from groq import Groq
import pypdf

# 1. Page Configuration
st.set_page_config(
    page_title="DocuMind AI Workspace",
    page_icon="🧠",
    layout="wide"
)

# 2. Complete Custom UI Styling (Restoring exact modern theme & fixing text input)
st.markdown("""
    <style>
    /* Main Background & Font Styling */
    .stApp {
        background-color: #0E1117;
        color: #E0E0E0;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }
    
    /* Custom Card Containers */
    .css-card {
        background-color: #1F2937;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #374151;
        margin-bottom: 20px;
    }

    /* Chat Input Styling & Text Visibility Fix */
    .stChatInput textarea {
        color: #FFFFFF !important;
        background-color: #1E293B !important;
        border: 1px solid #475569 !important;
        border-radius: 8px !important;
    }
    
    .stChatInput textarea::placeholder {
        color: #94A3B8 !important;
    }

    /* Button Styling */
    .stButton>button {
        background-color: #2563EB;
        color: white;
        border-radius: 8px;
        border: none;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #1D4ED8;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Sidebar UI
with st.sidebar:
    st.title("🧠 DocuMind AI")
    st.markdown("---")
    st.caption("🔒 Cloud Powered & Fast via Llama 3.3 (Groq)")
    st.caption("👨‍💻 Developed by **Muhammad Shayan**")
    st.markdown("---")
    
    uploaded_files = st.file_uploader(
        "Upload PDF documents", 
        type=["pdf"], 
        accept_multiple_files=True
    )

# 4. Initialize Groq Client & Session States
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY"))

if not GROQ_API_KEY:
    st.error("⚠️ Groq API Key missing! Please add it to Streamlit Secrets.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

# 5. PDF Processing Logic
if uploaded_files:
    extracted_text = ""
    for uploaded_file in uploaded_files:
        try:
            pdf_reader = pypdf.PdfReader(uploaded_file)
            for page in pdf_reader.pages:
                extracted_text += page.extract_text() or ""
        except Exception as e:
            st.error(f"Error reading {uploaded_file.name}: {e}")
            
    st.session_state.document_text = extracted_text
    st.sidebar.success(f"✅ Loaded {len(uploaded_files)} Document(s)")

# 6. Main Header & Controls
col1, col2 = st.columns([0.8, 0.2])
with col1:
    st.title("💬 Conversation Workspace")
with col2:
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.markdown("---")

# Render Past Chat Messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input & AI Processing
if prompt := st.chat_input("Ask anything about your documents..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if st.session_state.document_text:
        full_prompt = f"""
        You are an intelligent document assistant. Context from the uploaded documents is provided below.
        Answer the user's question accurately based ONLY on this context.

        --- Context ---
        {st.session_state.document_text[:15000]} 
        --- End Context ---

        Question: {prompt}
        """
    else:
        full_prompt = prompt

    with st.chat_message("assistant"):
        with st.spinner("Analyzing document & thinking..."):
            try:
                response = client.chat.completions.create(
                    messages=[{"role": "user", "content": full_prompt}],
                    model="llama-3.3-70b-versatile"
                )
                
                answer = response.choices[0].message.content
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
            except Exception as e:
                st.error(f"Error generating response: {e}")
