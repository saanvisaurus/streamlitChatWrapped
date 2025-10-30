import streamlit as st
import json
import pandas as pd
import matplotlib.pyplot as plt
import re
from collections import Counter
from datetime import datetime

st.set_page_config(page_title="Your AI Wrapped 2025", layout="centered")
st.title("Your AI Wrapped 2025")

uploaded_file = st.file_uploader("Upload `conversations.json`", type="json")

if uploaded_file:
    try:
        data = json.load(uploaded_file)
    except:
        st.error("Invalid JSON file.")
        st.stop()

    messages = []
    for conv in data:
        title = conv.get("title", "Untitled")
        mapping = conv.get("mapping", {})
        current = conv.get("current_node")
        while current and current in mapping:
            node = mapping[current]
            msg = node.get("message")
            if msg and msg.get("content", {}).get("content_type") == "text":
                parts = msg["content"].get("parts", [])
                text = " ".join(str(p) for p in parts).strip()
                if text:
                    author = "You" if msg["author"]["role"] == "user" else "AI"
                    ts = msg.get("create_time")
                    if ts:
                        messages.append({
                            "author": author,
                            "text": text,
                            "timestamp": datetime.fromtimestamp(ts),
                            "title": title
                        })
            current = node.get("parent")
        messages = messages[::-1]

    if not messages:
        st.error("No messages found.")
        st.stop()

    df = pd.DataFrame(messages)
    df['month'] = df['timestamp'].dt.to_period('M')
    you = df[df['author'] == 'You']

    if you.empty:
        st.error("No messages from you.")
        st.stop()

    total_chats = df['title'].nunique()
    your_msgs = len(you)
    total_words = sum(len(re.findall(r'\w+', t)) for t in you['text'])
    avg_words = total_words / your_msgs if your_msgs else 0

    # Charts
    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots()
        you.groupby('month').size().sort_values(ascending=False).head(5).plot.bar(ax=ax, color='#1DB954')
        ax.set_title("Busiest Months")
        ax.set_ylabel("Messages")
        plt.xticks(rotation=45)
        st.pyplot(fig)

    with col2:
        text = " ".join(you['text']).lower()
        topics = {
            'Coding': len(re.findall(r'\b(python|code|wrapper|api|grok)\b', text)),
            'Learning': len(re.findall(r'\b(what|how|explain|why)\b', text)),
            'Science': len(re.findall(r'\b(turing|machine|molarity)\b', text))
        }
        fig, ax = plt.subplots()
        ax.pie(topics.values(), labels=topics.keys(), autopct='%1.1f%%', colors=['#FF6B35', '#4ECDC4', '#45B7D1'])
        ax.set_title("Top Topics")
        st.pyplot(fig)

    # Top words
    stop = {'the','and','to','a','in','is','you','i','of','it','your','that','for','with','on','this','are','was','have','but','not','from','as','at','be','or','an','by','we','can','will','if','do','just','so','has','one','there','all','would','their','what','so','up','out','about','who','get','which','go','me','when','make','can','like','time','no','just','him','know','take','people','into','year','your','good','some','could','them','see','other','than','then','now','look','only','come','its','over','think','also','back','after','use','two','how','our','work','first','well','way','even','new','want','because','any','these','give','day','most','us'}
    words = re.findall(r'\w+', text)
    top_words = Counter(w for w in words if w not in stop and len(w) > 3).most_common(8)

    st.write("### Top Words You Used")
    cols = st.columns(4)
    for i, (word, count) in enumerate(top_words):
        with cols[i % 4]:
            st.markdown(f"<div style='background:#1DA1F2;color:white;padding:15px;border-radius:10px;text-align:center;'><strong>{word}</strong><br><span style='font-size:1.2em;'>{count}</span></div>", unsafe_allow_html=True)

    st.success(f"**{total_chats} Chats • {your_msgs} Messages • {avg_words:.0f} Avg Words**")
    st.balloons()

else:
    st.info("Upload your `conversations.json` from ChatGPT or Grok to see your Wrapped!")