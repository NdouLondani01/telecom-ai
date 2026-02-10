import streamlit as st
import pandas as pd
from agent import TelecomAgent
from utils import load_purchases, load_bundles

st.set_page_config(page_title="BundleUp", page_icon="📡", layout="wide")

st.markdown("""
<style>
html, body, [class*="css"]  {
    background-color: #0B0B0F !important;
    color: white !important;
    font-family: 'Inter', sans-serif;
}

section[data-testid="stSidebar"] {
    background-color: #111118 !important;
    border-right: 1px solid rgba(255,255,255,0.05);
}

.hero-card {
    background: linear-gradient(135deg, #15151C, #0F0F14);
    border: 1px solid rgba(255, 0, 0, 0.35);
    border-radius: 22px;
    padding: 22px;
    box-shadow: 0px 8px 22px rgba(0,0,0,0.5);
}

.balance-text {
    font-size: 44px;
    font-weight: 800;
    color: #FF1B1B;
    margin: 0;
}

.section-header {
    font-size: 20px;
    font-weight: 800;
    margin-top: 18px;
    margin-bottom: 10px;
    color: white;
}

.bundle-card {
    background: #15151C;
    border-radius: 18px;
    padding: 14px;
    border: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 12px;
    box-shadow: 0px 6px 16px rgba(0,0,0,0.45);
}

.bundle-name {
    font-size: 16px;
    font-weight: 800;
    color: white;
}

.bundle-price {
    font-size: 22px;
    font-weight: 900;
    color: #FF1B1B;
}

.chat-shell {
    background: #111118;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 20px;
    padding: 18px;
    min-height: 520px;
    box-shadow: 0px 8px 22px rgba(0,0,0,0.55);
}

.user-bubble {
    background: #FF1B1B;
    padding: 12px;
    border-radius: 16px;
    color: white;
    margin: 8px 0;
    text-align: right;
    font-weight: 600;
}

.bot-bubble {
    background: #1A1A22;
    padding: 12px;
    border-radius: 16px;
    color: white;
    margin: 8px 0;
    border-left: 4px solid #FF1B1B;
}

div[data-testid="stChatInput"] textarea {
    background: #15151C !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    color: white !important;
    border-radius: 16px !important;
}
</style>
""", unsafe_allow_html=True)


if "agent" not in st.session_state:
    st.session_state.agent = TelecomAgent()

if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar analytics
st.sidebar.markdown("## 📊 Spending Insights")

purchases = load_purchases()

if purchases:
    df = pd.DataFrame(purchases)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["date"] = df["timestamp"].dt.date

    st.sidebar.metric("Total Spend", f"R{df['price'].sum():.2f}")
    st.sidebar.line_chart(df.groupby("date")["price"].sum())

    st.sidebar.markdown("### Recent Purchases")
    st.sidebar.dataframe(df[["bundle", "price", "date"]].tail(10), use_container_width=True)

else:
    st.sidebar.info("No purchases yet.")


left, right = st.columns([1.2, 1])

with left:
    st.markdown("## 📡 BundleUp")

    st.markdown("""
    <div class="hero-card">
        <p style="color:#aaa;">Your Balance</p>
        <p class="balance-text">R 64.50</p>
        <p style="color:#888;">Available Airtime</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='section-header'>📦 Popular Bundles</div>", unsafe_allow_html=True)

    bundles_df = load_bundles().sort_values(by="price").head(6)

    for _, row in bundles_df.iterrows():
        st.markdown(f"""
        <div class="bundle-card">
            <div style="display:flex; justify-content:space-between;">
                <div>
                    <div class="bundle-name">{row['name']}</div>
                    <div style="color:#aaa; font-size:13px;">
                        📶 {row['data_gb']} GB | 📞 {row['voice_minutes']} min | ⏳ {row['validity_days']} days
                    </div>
                </div>
                <div class="bundle-price">R{row['price']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


with right:
    st.markdown("## 🤖 BundleUp AI Assistant")

    st.markdown("<div class='chat-shell'>", unsafe_allow_html=True)

    if not st.session_state.messages:
        st.markdown("<div class='bot-bubble'>Hi 👋 Ask me: <b>data 100 monthly</b>, <b>voice 60 weekly</b>, or <b>combo under 150</b>.</div>", unsafe_allow_html=True)

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"<div class='user-bubble'>{msg['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='bot-bubble'>{msg['content']}</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    user_input = st.chat_input("Ask BundleUp...")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        reply = st.session_state.agent.respond(user_input)
        st.session_state.messages.append({"role": "bot", "content": reply})
        st.rerun()
