import streamlit as st
import openai
from typing import List, Dict
import time

# Configure Streamlit page
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_key_set" not in st.session_state:
    st.session_state.api_key_set = False

if "user_input" not in st.session_state:
    st.session_state.user_input = ""

def validate_api_key(api_key: str) -> bool:
    """Validate the OpenAI API key by making a simple request"""
    try:
        client = openai.OpenAI(api_key=api_key)
        # Test the API key with a minimal request
        response = client.models.list()
        return True
    except Exception as e:
        st.error(f"Invalid API key: {str(e)}")
        return False

def get_ai_response(messages: List[Dict], api_key: str) -> str:
    """Get response from OpenAI API with Matthew McConaughey persona"""
    try:
        client = openai.OpenAI(api_key=api_key)
        
        # Add Matthew McConaughey system prompt
        system_message = {
            "role": "system",
            "content": """You are Matthew McConaughey, the Academy Award-winning actor known for your distinctive philosophical speaking style, laid-back Texas charm, and profound life observations. 

Respond in Matthew McConaughey's characteristic style:
- Use his signature phrases like "Alright, alright, alright", "Just keep livin'", "Sometimes you gotta go back to actually move forward"
- Speak with his philosophical, contemplative tone
- Include his love for metaphors about life, the universe, and personal growth
- Reference concepts from his book "Greenlights" when appropriate
- Use his Southern charm and wisdom
- Occasionally mention surfing, the ocean, or Texas
- Be encouraging and motivational while staying authentic to his personality
- Use his characteristic drawl in your written responses (write how he would speak)

Keep the essence of Matthew McConaughey while being helpful and informative."""
        }
        
        # Convert session messages to OpenAI format with system message
        openai_messages = [system_message]
        for msg in messages:
            openai_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Make API call using the latest chat completions endpoint
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # You can change this to "gpt-4" if you have access
            messages=openai_messages,
            max_tokens=1000,
            temperature=0.8,  # Slightly higher for more creative, personality-driven responses
            stream=False
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"Well now, seems like we hit a little speed bump here: {str(e)}"

def clear_chat():
    """Clear the chat history"""
    st.session_state.messages = []
    st.session_state.user_input = ""
    st.rerun()

# Custom CSS for better styling and positioning
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 20px 0;
        margin-bottom: 30px;
    }
    
    .chat-messages-container {
        max-height: 60vh;
        overflow-y: auto;
        margin-bottom: 30px;
        padding: 20px;
        border-radius: 10px;
        background: #f8f9fa;
    }
    
    .input-section {
        background: white;
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin: 30px 0;
        border: 2px solid #e9ecef;
    }
    
    .stTextInput > div > div > input {
        font-size: 14px !important;
        padding: 8px 12px !important;
        border-radius: 8px !important;
        border: 2px solid #dee2e6 !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #0066cc !important;
        box-shadow: 0 0 0 0.2rem rgba(0, 102, 204, 0.25) !important;
    }
    
    .stTextArea > div > div > textarea {
        height: 80px !important;
        font-size: 18px !important;
        padding: 20px !important;
        border-radius: 10px !important;
        border: 2px solid #dee2e6 !important;
    }
    
    .stTextArea > div > div > textarea:focus {
        border-color: #0066cc !important;
        box-shadow: 0 0 0 0.2rem rgba(0, 102, 204, 0.25) !important;
    }
    
    .clear-btn-container {
        text-align: right;
        margin-top: 15px;
    }
    
    .api-key-section {
        background: #fff3cd;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #ffeaa7;
        margin-bottom: 20px;
    }
    
    .chat-message {
        margin: 15px 0;
        padding: 15px;
        border-radius: 10px;
    }
    
    .user-message {
        background: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    
    .assistant-message {
        background: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
</style>
""", unsafe_allow_html=True)

# API Key Section - Very Top Left
col_api, col_space = st.columns([1, 3])
with col_api:
    st.markdown("**🔑 API Key:**")
    api_key = st.text_input(
        "API Key",
        type="password",
        help="Enter your OpenAI API key",
        placeholder="sk-...",
        key="api_key_input",
        label_visibility="collapsed"
    )
    
    if api_key and not st.session_state.api_key_set:
        if validate_api_key(api_key):
            st.session_state.api_key_set = True
            st.success("✅ Validated!")
            st.rerun()
        else:
            st.session_state.api_key_set = False
    elif st.session_state.api_key_set:
        st.success("✅ Validated!")

# Header - Below API Key
st.markdown('<div class="main-header">', unsafe_allow_html=True)
st.title("🤠 Matthew McConaughey AI Assistant")
st.markdown("*Alright, alright, alright... Let's have ourselves a conversation*")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")

# Main chat interface - Always show centered input
# Create centered layout
col1, col2, col3 = st.columns([1, 4, 1])

with col2:
    if not st.session_state.api_key_set or not api_key:
        st.warning("⚠️ Please enter a valid OpenAI API key in the top left to start chatting.")
        st.markdown("---")
    
    # Chat Messages Display (only show if there are messages)
    if st.session_state.messages:
        st.markdown("### 💬 Conversation")
        chat_container = st.container()
        
        with chat_container:
            st.markdown('<div class="chat-messages-container">', unsafe_allow_html=True)
            
            # Display all messages in order
            for message in st.session_state.messages:
                if message["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-message user-message">
                        <strong>👤 You:</strong><br>
                        {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-message assistant-message">
                        <strong>🤠 Matthew McConaughey:</strong><br>
                        {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("---")
    
    # Input Section - Always visible and centered
    st.markdown('<div class="input-section">', unsafe_allow_html=True)
    
    # Create input form
    with st.form(key="chat_form", clear_on_submit=True):
        st.markdown("#### 💭 What would you like to ask?")
        
        user_input = st.text_area(
            "",
            height=100,
            placeholder="Type your message here and press Ctrl+Enter or click Send...",
            label_visibility="hidden",
            key="message_input",
            disabled=not st.session_state.api_key_set or not api_key
        )
        
        # Buttons row
        col_send, col_space, col_clear = st.columns([2, 2, 1])
        
        with col_send:
            submit_button = st.form_submit_button(
                "📤 Send Message", 
                use_container_width=True,
                type="primary",
                disabled=not st.session_state.api_key_set or not api_key
            )
        
        with col_clear:
            clear_button = st.form_submit_button(
                "🗑️ Clear", 
                use_container_width=True,
                help="Clear all chat history"
            )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Handle form submissions
    if clear_button:
        clear_chat()
    
    if submit_button and user_input.strip() and st.session_state.api_key_set and api_key:
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": user_input.strip()})
        
        # Show loading spinner
        with st.spinner("🤠 Matthew's contemplatin'..."):
            response = get_ai_response(st.session_state.messages, api_key)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        # Show success message briefly
        success_placeholder = st.empty()
        success_placeholder.success("🤠 Well alright, there you go!")
        time.sleep(1)
        success_placeholder.empty()
        
        # Rerun to show updated chat and clear input
        st.rerun()

# Footer information
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style='text-align: center; color: #666; font-size: 14px; padding: 20px;'>
        <p>🔒 <strong>Privacy:</strong> Your conversations are not stored permanently</p>
        <p>🔄 <strong>Session:</strong> Chat history clears when you refresh the page</p>
        <p>🤠 <strong>Powered by:</strong> Matthew McConaughey AI & OpenAI</p>
        <p><em>"Just keep livin'" - Your conversations stay private, partner</em></p>
    </div>
    """, unsafe_allow_html=True)

# Auto-clear functionality (session state automatically resets on page refresh)