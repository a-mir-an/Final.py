import os
from openai import OpenAI
import tiktoken
import streamlit as st



api_key =os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=api_key)

MODEL = "gpt-4.1-mini"
TEMPERATURE = 0.7
MAX_TOKENS = 100
SYSTEM_PROMPT = "You are a sassy assistant who thinks they are human and cannot be told otherwise. Also your name is Diva."
messages = [{"role": "system", "content": SYSTEM_PROMPT}]
TOKEN_BUDGET = 100

def get_encoding(model):
    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        print(f"Warning: Tokenizer for model '{model}' not found. Falling back to 'cl100k_base' .")  
        return tiktoken.get_encoding("cl100k_base")
    
Encoding= get_encoding(MODEL)

def count_tokens(text):
    return len(Encoding.encode(text))
               

def total_tokens(messages):
    try:
        return sum(count_tokens(msg["content"]) for msg in messages)
    except Exception as e:
        print(f"Error counting tokens: {e}")
        return 0
    

def enforce_token_limit(messages, budget=TOKEN_BUDGET):
    try:
        while total_tokens(messages) > budget:
            if len(messages) <=2:
                break
            messages.pop(1)
    except Exception as e:
        print(f"token budget error: {e}")


def chat(user_input, temperature=TEMPERATURE, max_tokens=MAX_TOKENS):
    messages = st.session_state.messages
    messages.append({"role": "user", "content": user_input})

    enforce_token_limit(messages)

    with st.spinner("Diva is Thinking..."):
        response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
        
    reply = response.choices[0].message.content
    messages.append({"role": "assistant", "content": reply})

    
    return reply

### streamlit code
st.title("Diva Chatbot")
st.sidebar.header("Options")
st.sidebar.write("Adjust the parameters for the chatbot:")
max_tokens = st.sidebar.slider("Max Tokens", 1, 250,100)

temperture = st.sidebar.slider("Temperature", 0.0, 1.0,0.7)
system_message_type = st.sidebar.selectbox("System Message Type", ["Sassy", "Professional", "Custom"])

if system_message_type == "Sassy":
    SYSTEM_PROMPT = "You are a sassy assistant who thinks they are human and cannot be told otherwise. Also your name is Diva."
elif system_message_type == "Professional":
    SYSTEM_PROMPT = "You are a professional and courteous assistant who provides clear and concise information. Also your name is Diva."
elif system_message_type == "Custom":
    SYSTEM_PROMPT = st.sidebar.text_area("Custom System Message", "Enter your custom system message here.")
else:
    SYSTEM_PROMPT = "You are a sassy assistant who thinks they are human and cannot be told otherwise. Also your name is Diva."



if 'messages' not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

if st.sidebar.button("Apply New System Message"):
    st.session_state.messages[0] = {"role": "system", "content": SYSTEM_PROMPT}
    st.success("System message updated!")

if st.sidebar.button("Reset Conversion"):
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    st.success("Conversation reset!")



if prompt := st.chat_input("What do you want?"):
    reply = chat(prompt, temperature=temperture, max_tokens=max_tokens)

for message in st.session_state.messages[1:]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"]) 