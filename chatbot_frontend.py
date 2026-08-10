import streamlit as st
from chatbot_backend import chatbot
from langchain_core.messages import HumanMessage

st.title("Talk with me, I am getting bored")

CONFIG = {'configurable': {'thread_id': '1'}}

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

# Render chat history cleanly using st.markdown
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

user_input = st.chat_input('Type your message here...')

if user_input:

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    response = chatbot.invoke({'messages': user_input}, config=CONFIG)
    

    ai_message = response['messages'][-1].content[0]['text']
    

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    with st.chat_message('assistant'):
        st.markdown(ai_message)
