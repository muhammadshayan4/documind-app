import streamlit as st
import os
from groq import Groq
import pypdf

# 1. Page Configuration
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="🤖",
    layout="wide"
)

# 2. Custom CSS (Fixes Chat Input Text Visibility & Dark Theme Issues)
st.markdown("""
    <style>
    /* Fix Chat Input Text & Background Visibility */
    .stChatInput textarea {
        color: #FFFFFF !important;
        background-color: #1E293B !important;
    }
    
    /* Input box placeholder text color */
    .stChatInput textarea::placeholder {
        color: #94A3B8 !important;
    }

    /* Message Boxes Styling */
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Sidebar Configuration
with st.sidebar:
    st.title("📄 DocuMind AI")
    st.write("🔒 Cloud Powered & Fast via Llama 3.3 (Groq)")
    st.write("👨‍💻 Developed by **Muhammad Shayan**")
    st.markdown("---")
    
    # File Uploader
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

# 5. Extract Text from PDF Files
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
    st.sidebar.success(f"✅ Processed {len(uploaded_files)} Document(s)")

# 6. Main Chat UI
st.header("💬 Conversation")

# Clear Chat Button
if st.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Render Past Chat Messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input & AI Processing
if prompt := st.chat_input("Ask anything about your documents..."):
    
    # Display User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Prepare Context Prompt for Groq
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

    # Generate AI Response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing document & thinking..."):
            try:
                # Updated Model Name (Llama 3.3 70B Versatile)
                response = client.chat.completions.create(
                    messages=[{"role": "user", "content": full_prompt}],
                    model="llama-3.3-70b-versatile"
                )
                
                answer = response.choices[0].message.content
                st.markdown(answer)
                
                # Save Assistant Message
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
            except Exception as e:
                st.error(f"Error generating response: {e}")
