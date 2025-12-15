import streamlit as st
import networkx as nx
import plotly.graph_objects as go
from collections import defaultdict
import datetime

st.set_page_config(page_title="Live Social Network Miner", layout="wide")

# In-memory storage
if "users" not in st.session_state:
    st.session_state.users = set()
    st.session_state.messages = []
    st.session_state.graph = nx.Graph()
    st.session_state.trust = defaultdict(int)

POSITIVE_WORDS = ["good", "great", "excellent", "happy", "love", "awesome"]
NEGATIVE_WORDS = ["bad", "poor", "hate", "worst", "sad", "angry"]

def analyze_sentiment(text):
    score = 0
    for word in POSITIVE_WORDS:
        if word in text.lower():
            score += 1
    for word in NEGATIVE_WORDS:
        if word in text.lower():
            score -= 1
    return score

st.title("🔗 Live Social Network Mining System")

with st.sidebar:
    st.header("👤 User Login")
    user = st.text_input("Enter your username")

    if st.button("Join Network") and user:
        st.session_state.users.add(user)
        st.session_state.graph.add_node(user)

if user:
    st.subheader("💬 Post a Message")
    message = st.text_area("Write your opinion")
    target_user = st.selectbox("Reply to (optional)", ["None"] + list(st.session_state.users))

    col1, col2 = st.columns(2)
    with col1:
        like = st.button("👍 Like")
    with col2:
        dislike = st.button("👎 Dislike")

    if st.button("Post"):
        sentiment = analyze_sentiment(message)
        timestamp = datetime.datetime.now()

        st.session_state.messages.append({
            "user": user,
            "message": message,
            "sentiment": sentiment,
            "time": timestamp
        })

        if target_user != "None" and target_user != user:
            st.session_state.graph.add_edge(user, target_user, weight=1)

        if like and target_user != "None":
            st.session_state.trust[target_user] += 1

        if dislike and target_user != "None":
            st.session_state.trust[target_user] -= 1

st.subheader("📊 Social Network Visualization")

if len(st.session_state.graph.nodes) > 0:
    pos = nx.spring_layout(st.session_state.graph)

    edge_x, edge_y = [], []
    for edge in st.session_state.graph.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]

    node_x, node_y, node_text, node_color = [], [], [], []

    for node in st.session_state.graph.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        trust_score = st.session_state.trust[node]
        node_color.append(trust_score)
        node_text.append(f"{node}<br>Trust: {trust_score}")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1),
        hoverinfo='none',
        mode='lines'))

    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=list(st.session_state.graph.nodes()),
        hovertext=node_text,
        marker=dict(
            size=25,
            color=node_color,
            colorscale='RdYlGn',
            showscale=True
        )
    ))

    fig.update_layout(
        title="Live Social Network Graph",
        showlegend=False,
        hovermode='closest'
    )

    st.plotly_chart(fig, use_container_width=True)

st.subheader("🧠 Community Detection")

if len(st.session_state.graph.nodes) > 2:
    communities = list(nx.algorithms.community.greedy_modularity_communities(st.session_state.graph))
    for i, c in enumerate(communities):
        st.write(f"Community {i+1}: {list(c)}")

st.subheader("📝 Opinion Timeline")

for msg in st.session_state.messages[::-1]:
    st.write(f"**{msg['user']}** ({msg['time'].strftime('%H:%M:%S')}): {msg['message']} | Sentiment Score: {msg['sentiment']}")
