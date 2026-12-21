import os, sqlite3, time
import pandas as pd
import streamlit as st
from app.assistant import new_chat, chat
from app.db import init_db, DB

st.set_page_config(page_title="Defect Inspection Assistant", layout="wide")
init_db()
os.makedirs("data/uploads", exist_ok=True)

# ---- session state ----
if "session" not in st.session_state:
    st.session_state.session = new_chat()
    st.session_state.messages = []
    st.session_state.last_file_id = None

# ---- sidebar ----
with st.sidebar:
    st.header("Inspection input")
    line = st.selectbox("Production line", ["line_A", "line_B", "line_C", "unknown"], index=3)
    uploaded = st.file_uploader("Upload a surface image", type=["jpg", "jpeg", "png", "bmp"])
    if uploaded:
        st.image(uploaded, caption="Ready to inspect", use_container_width=True)
        st.caption("It will be attached to your next chat message.")

def load_df():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return pd.read_sql_query("SELECT * FROM inspections", con)
    finally:
        con.close()

tab_chat, tab_dash = st.tabs(["Chat", "Dashboard"])

# ---- chat tab ----
with tab_chat:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            if m.get("image"):
                st.image(m["image"], width=250)
            st.markdown(m["text"])

    prompt = st.chat_input("Ask about an image or about past inspections...")
    if prompt:
        image_path = None
        # attach the uploaded image only once
        if uploaded and uploaded.file_id != st.session_state.last_file_id:
            image_path = f"data/uploads/{int(time.time())}_{uploaded.name}"
            with open(image_path, "wb") as f:
                f.write(uploaded.getbuffer())
            st.session_state.last_file_id = uploaded.file_id

        user_text = prompt
        if image_path:
            user_text += f"\n(Production line: {line})"

        st.session_state.messages.append({"role": "user", "text": prompt, "image": image_path})
        with st.chat_message("user"):
            if image_path:
                st.image(image_path, width=250)
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    reply = chat(st.session_state.session, user_text, image_path)
                except Exception as e:
                    reply = f"Something went wrong: {e}"
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "text": reply, "image": None})

# ---- dashboard tab ----
with tab_dash:
    df = load_df()
    if df.empty:
        st.info("No inspections logged yet. Run seed_db.py or inspect an image in the Chat tab.")
    else:
                sources = st.multiselect("Data source", sorted(df.source.unique()), default=sorted(df.source.unique()))