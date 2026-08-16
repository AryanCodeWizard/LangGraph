import sqlite3
import uuid
import streamlit as st
from chatbot_backend import chatbot
from langchain_core.messages import HumanMessage

# ==========================================
# 1. SQLITE DATABASE SETUP
# ==========================================
DB_NAME = "chat_database.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS threads (
            thread_id TEXT PRIMARY KEY
        )
    ''')
    conn.commit()
    conn.close()

def get_db_threads():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT thread_id FROM threads")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def add_thread_db(thread_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO threads (thread_id) VALUES (?)", (thread_id,))
    conn.commit()
    conn.close()

# Initialize the database table on startup
init_db()

# ==========================================
# 2. UTILITY FUNCTIONS SECTION
# ==========================================
def generate_thread_id():
    thread_id = uuid.uuid4()
    return str(thread_id)

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(thread_id)
    st.session_state['message_history'] = []
    st.rerun()

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)
        add_thread_db(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

# ==========================================
# 3. APPLICATION HEADER SECTION
# ==========================================
st.title("Talk with me, I am getting bored")

# ==========================================
# 4. STATE INITIALIZATION SECTION
# ==========================================
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

# Load persisted threads from SQLite into session state
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = get_db_threads()

add_thread(st.session_state['thread_id'])

# ==========================================
# 5. SIDEBAR NAVIGATION & UI SECTION
# ==========================================
st.sidebar.title('Your AI Assistant')

if st.sidebar.button('New chat'):
    reset_chat()

st.sidebar.header('My conversation')

for index, thread_id in enumerate(st.session_state['chat_threads']):
    if st.sidebar.button(str(thread_id), key=f"btn_{thread_id}_{index}"):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)
        
        temp_messages = []
        for message in messages:
            if isinstance(message, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'
                         
            content_str = ""
            if isinstance(message.content, list) and len(message.content) > 0:
                content_str = message.content[0].get("text", "") if isinstance(message.content[0], dict) else getattr(message.content[0], "text", "")
            elif isinstance(message.content, str):
                content_str = message.content
             
            temp_messages.append({'role': role, 'content': content_str})
                 
        st.session_state['message_history'] = temp_messages
        st.rerun()

# ==========================================
# 6. HISTORICAL CHAT RENDERING SECTION
# ==========================================
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

# ==========================================
# 7. USER INPUT CAPTURE SECTION
# ==========================================
user_input = st.chat_input('Type your message here...')

# ==========================================
# 8. BACKEND ROUTING CONFIGURATION SECTION
# ==========================================
CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

# ==========================================
# 9. LIVE MESSAGE PROCESSING & STREAMING SECTION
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
