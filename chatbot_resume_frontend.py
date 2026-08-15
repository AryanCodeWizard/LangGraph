import streamlit as st
from chatbot_backend import chatbot
from langchain_core.messages import HumanMessage
import uuid


# ==========================================
# 1. UTILITY FUNCTIONS SECTION
# ==========================================
def generate_thread_id():
    thread_id = uuid.uuid4()
    return str(thread_id)

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []
    # Trigger a rerun so the UI clears immediately when the button is clicked
    st.rerun()

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    # Added fallback to empty state dictionary if backend doesn't have messages yet
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

# ==========================================
# 2. APPLICATION HEADER SECTION
# ==========================================
st.title("Talk with me, I am getting bored")


# ==========================================
# 3. STATE INITIALIZATION SECTION
# ==========================================
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

add_thread(st.session_state['thread_id'])


# ==========================================
# 4. SIDEBAR NAVIGATION & UI SECTION
# ==========================================
st.sidebar.title('Your AI Assistant')

if st.sidebar.button('New chat'):
    reset_chat()

st.sidebar.header('My conversation')

# Enumerating loops allows creating unique keys for button IDs
for index, thread_id in enumerate(st.session_state['chat_threads']):
    # FIX 1: Added unique key parameter so Streamlit does not throw duplicate widget errors
    if st.sidebar.button(str(thread_id), key=f"btn_{thread_id}_{index}"):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []
        for message in messages:
            # FIX 2: Corrected syntax from colon to equals operator
            if isinstance(message, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'
            
            # Target text value safely whether content is a string or Gemini list structural array
            content_str = ""
            if isinstance(message.content, list) and len(message.content) > 0:
                content_str = message.content[0].get("text", "") if isinstance(message.content[0], dict) else getattr(message.content[0], "text", "")
            elif isinstance(message.content, str):
                content_str = message.content

            temp_messages.append({'role': role, 'content': content_str})
        
        st.session_state['message_history'] = temp_messages
        # FIX 3: Rerun page immediately to force old chat screen data updates
        st.rerun()


# ==========================================
# 5. HISTORICAL CHAT RENDERING SECTION
# ==========================================
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])


# ==========================================
# 6. USER INPUT CAPTURE SECTION
# ==========================================
user_input = st.chat_input('Type your message here...')


# ==========================================
# 7. BACKEND ROUTING CONFIGURATION SECTION
# ==========================================
CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}


# ==========================================
# 8. LIVE MESSAGE PROCESSING & STREAMING SECTION
# ==========================================
if user_input:

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            message_chunk.content[0].get("text", "") for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages",
            )
            if message_chunk.content and isinstance(message_chunk.content, list) and "text" in message_chunk.content[0]
        )
        st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
