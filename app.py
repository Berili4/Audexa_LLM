import streamlit as st
from datetime import datetime
import requests
import json
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from processor.prompt_builder import PromptBuilder

# Import org handler dynamically
org_structure_path = Path(__file__).parent / 'organizational-structure'
sys.path.append(str(org_structure_path))
from organizational_structure.org_handler import OrganizationalDataHandler

# Page configuration
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for ChatGPT-like styling
st.markdown("""
<style>
    .stApp {
        background-color: #343541;
    }

    [data-testid="stSidebar"] {
        background-color: #202123;
    }

    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }

    .user-message {
        background-color: #343541;
    }

    .assistant-message {
        background-color: #444654;
    }

    .stTextInput > div > div > input {
        background-color: #40414f;
        color: #ececf1;
        border-color: #565869;
    }

    .stButton > button {
        background-color: #10a37f;
        color: white;
        border: none;
        border-radius: 0.375rem;
        padding: 0.5rem 1rem;
    }

    .stButton > button:hover {
        background-color: #1a7f64;
    }

    [data-testid="stSidebar"] * {
        color: #ececf1;
    }

    .main * {
        color: #ececf1;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

if "model_config" not in st.session_state:
    st.session_state.model_config = {
        "temperature": 0.7,
        "max_tokens": 2048,
        "top_p": 0.9,
        "model": "deepseek-r1:latest"
    }

if "ollama_config" not in st.session_state:
    st.session_state.ollama_config = {
        "base_url": "http://localhost:11434",
        "connected": False
    }

# Organizational data handler
if "org_handler" not in st.session_state:
    st.session_state.org_handler = OrganizationalDataHandler()
    st.session_state.prompt_builder = None
    st.session_state.org_data_loaded = False


# Function to check Ollama connection
def check_ollama_connection():
    try:
        response = requests.get(
            f"{st.session_state.ollama_config['base_url']}/api/tags",
            timeout=2
        )
        if response.status_code == 200:
            st.session_state.ollama_config["connected"] = True
            return True, response.json().get('models', [])
        return False, []
    except:
        st.session_state.ollama_config["connected"] = False
        return False, []


# Function to send message to Ollama with full conversation context
def send_to_ollama():
    try:
        messages = []

        # Add system prompt with org data if loaded
        if st.session_state.org_data_loaded and st.session_state.prompt_builder:
            system_prompt = st.session_state.prompt_builder.build_system_prompt()
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        else:
            # Default system prompt
            messages.append({
                "role": "system",
                "content": "You are a helpful AI assistant."
            })

        # Add all conversation history
        messages.extend(st.session_state.conversation_history)

        # Prepare payload
        payload = {
            "model": st.session_state.model_config["model"],
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": st.session_state.model_config["temperature"],
                "num_predict": st.session_state.model_config["max_tokens"],
                "top_p": st.session_state.model_config["top_p"]
            }
        }

        # Send request
        response = requests.post(
            f"{st.session_state.ollama_config['base_url']}/api/chat",
            json=payload,
            timeout=120
        )

        if response.status_code == 200:
            result = response.json()
            return True, result['message']['content']
        else:
            return False, f"Error: {response.status_code}"

    except Exception as e:
        return False, f"Error: {str(e)}"


# Sidebar
with st.sidebar:
    st.title("💬 AI Chat Assistant")

    st.markdown("---")

    # Organizational Data Upload Section
    st.subheader("📂 Organizational Data")

    uploaded_file = st.file_uploader(
        "Upload org data (JSON)",
        type=['json'],
        help="Upload organizational structure data (<10KB)"
    )

    if uploaded_file is not None:
        try:
            json_data = uploaded_file.read().decode('utf-8')

            # Check file size
            file_size_kb = len(json_data) / 1024

            if file_size_kb > 10:
                st.error(f"❌ File too large: {file_size_kb:.1f}KB (max 10KB)")
            else:
                # Load into handler
                if st.session_state.org_handler.load_from_json(json_data):
                    st.session_state.org_data_loaded = True
                    st.session_state.prompt_builder = PromptBuilder(st.session_state.org_handler)

                    # Validate data
                    validation = st.session_state.org_handler.validate_data()

                    if validation['valid']:
                        org_info = st.session_state.org_handler.get_organization_info()
                        st.success(f"✅ {org_info.get('name', 'Organization')}")
                        st.caption(f"👥 {validation['total_employees']} employees | {file_size_kb:.1f}KB")
                    else:
                        st.warning("⚠️ Data loaded with issues")
                        with st.expander("View Issues"):
                            for issue in validation['issues']:
                                st.text(f"• {issue}")
                else:
                    st.error("❌ Failed to load data")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

    if st.session_state.org_data_loaded:
        if st.button("🗑️ Clear Org Data", use_container_width=True):
            st.session_state.org_handler = OrganizationalDataHandler()
            st.session_state.prompt_builder = None
            st.session_state.org_data_loaded = False
            st.rerun()

    st.markdown("---")

    # New chat button
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.conversation_history = []
        st.rerun()

    st.markdown("---")

    # Ollama Configuration
    st.subheader("🔌 Ollama Connection")

    ollama_url = st.text_input(
        "Base URL",
        value=st.session_state.ollama_config["base_url"],
        help="Ollama server URL"
    )
    st.session_state.ollama_config["base_url"] = ollama_url

    is_connected, available_models = check_ollama_connection()

    if is_connected:
        st.success("✅ Connected")
        model_names = [model['name'] for model in available_models]
        if model_names:
            current_model = st.session_state.model_config["model"]
            if current_model not in model_names:
                current_model = model_names[0]

            selected_model = st.selectbox(
                "Model",
                options=model_names,
                index=model_names.index(current_model) if current_model in model_names else 0
            )
            st.session_state.model_config["model"] = selected_model
    else:
        st.error("❌ Not connected")

    st.markdown("---")

    # Model settings
    st.subheader("⚙️ Model Settings")

    st.session_state.model_config["temperature"] = st.slider(
        "Temperature",
        0.0, 2.0,
        st.session_state.model_config["temperature"],
        0.1
    )

    st.session_state.model_config["max_tokens"] = st.slider(
        "Max Tokens",
        256, 4096,
        st.session_state.model_config["max_tokens"],
        256
    )

    st.markdown("---")

    # Context info
    st.subheader("💭 Context")
    st.info(f"Messages: {len(st.session_state.conversation_history)}")
    if st.session_state.org_data_loaded:
        org_info = st.session_state.org_handler.get_organization_info()
        st.success(f"Org Data: {org_info.get('name', 'Loaded')}")

# Main chat area
st.title("Chat")

# Display messages
for message in st.session_state.messages:
    role = message["role"]
    content = message["content"]

    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>👤 You</strong>
            <p style="margin-top: 0.5rem;">{content}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message assistant-message">
            <strong>🤖 Assistant</strong>
            <p style="margin-top: 0.5rem;">{content}</p>
        </div>
        """, unsafe_allow_html=True)

# Chat input
st.markdown("---")
col1, col2 = st.columns([6, 1])

with col1:
    user_input = st.text_input(
        "Message",
        placeholder="Type your message here...",
        label_visibility="collapsed",
        key="user_input"
    )

with col2:
    send_button = st.button("Send", use_container_width=True)

# Handle sending
if send_button and user_input:
    if not st.session_state.ollama_config["connected"]:
        st.error("⚠️ Connect to Ollama first!")
    else:
        # Add user message
        st.session_state.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now()
        })

        # Get response
        with st.spinner("🤔 Thinking..."):
            success, response = send_to_ollama()

        if success:
            # Add assistant response
            st.session_state.conversation_history.append({
                "role": "assistant",
                "content": response
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now()
            })
        else:
            st.error(response)

        st.rerun()

# Footer
st.markdown("---")
st.caption(f"🚀 Powered by {st.session_state.model_config['model']} via Ollama | Built with Streamlit")