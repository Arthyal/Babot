from langgraph.graph import StateGraph, START , END
from langgraph.graph.message import add_messages
from typing import TypedDict,Literal, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langsmith import traceable
import os

load_dotenv()

key = os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",   # good default; try "qwen-2.5-32b" or "mixtral-8x7b-32768" too
    api_key=key,
    temperature=0.7,
    max_tokens=1024,
)

class State(TypedDict):
    
    messages:Annotated[list[BaseMessage],add_messages]

@traceable(name='chat_node')
def chat(state:State):
    messages=state['messages']
    response=llm.invoke(messages)
    
    return {'messages':[response]}

checkpointer=MemorySaver()
graph=StateGraph(State)


#graph.add_node("question",question)
graph.add_node("chat",chat)

graph.add_edge(START,"chat")
graph.add_edge("chat",END)

workflow=graph.compile(checkpointer=checkpointer)

if __name__ == "__main__":
    thread_id='1'

    while True:
        user_message=input('Type here: ')
        print('user:',user_message)
        if user_message.strip().lower() in ['quit','bye','exit']:
            break
        config={'configurable':{'thread_id':thread_id}}
        response=workflow.invoke({'messages':[HumanMessage(content=user_message)]},config=config)
        print('AI:', response['messages'][-1].content)