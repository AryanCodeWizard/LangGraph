from dotenv import load_dotenv
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing import Annotated, TypedDict

load_dotenv()

# Setup model (Using standard stable model name)
model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def chat_node(state: ChatState):
    messages = state["messages"]
    response = model.invoke(messages)
    return {"messages": [response]}


import sqlite3
conn=sqlite3.connect(database='chatbot.db',check_same_thread=False)

checkpointer = SqliteSaver(conn=conn)
graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)


chatbot = graph.compile(checkpointer=checkpointer)

#test

# Fixed: 'thread_id' and 'messages' keys corrected
CONFIG = {'configurable': {'thread_id': 'thread-1'}}
result = chatbot.invoke(
    {'messages': [HumanMessage(content="What is the capital of India")]},
    config=CONFIG
)

print(result)
