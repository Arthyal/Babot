import streamlit as st
from backend import workflow
from langchain_core.messages import HumanMessage

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

config={'configurable':{'thread_id':'thread-1'}}
# Display previous messages
for message in st.session_state['message_history']:

    with st.chat_message(message['role']):
        st.text(message['content'])


user_input = st.chat_input('Type here')

if user_input:

    # Store user message
    st.session_state['message_history'].append({
        'role': 'user',
        'content': user_input
    })

    # Display user message
    with st.chat_message('user'):
        st.text(user_input)

    
    response=workflow.invoke({'messages':[HumanMessage(content=user_input)]},config=config)
    ai=response['messages'][-1].content
    # Store assistant message
    st.session_state['message_history'].append({
        'role': 'assistant',
        'content': ai
    })

    # Display assistant message
    with st.chat_message('assistant'):
        st.text(ai)