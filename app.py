import os
import sqlite3
from datetime import datetime
import streamlit as st
from groq import Groq
from PIL import Image
import base64
import io

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="MasterChef Judge AI 🍽️",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS — Dark dramatic MasterChef theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #f8f9fa;
    color: #2b2b2b;
}
.stApp {
    background: #ffffff;
    min-height: 100vh;
}
#MainMenu, footer, header {visibility: hidden;}

[data-testid="stSidebar"] {
    background: #f1f2f6;
    border-right: 1px solid #e1e3ec;
}
[data-testid="stSidebar"] * { color: #2b2b2b !important; }

h1, h2, h3 { font-family: 'Playfair Display', serif !important; color: #1a1a1a !important; }

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 3.2rem;
    font-weight: 900;
    text-align: center;
    background: linear-gradient(135deg, #cc5500, #ff9500, #cc5500);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0;
    padding-top: 1rem;
}
.hero-sub {
    text-align: center;
    color: #604030;
    font-size: 1.05rem;
    font-weight: 500;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-top: 0.3rem;
    margin-bottom: 2rem;
}
.gold-divider {
    height: 2px;
    background: linear-gradient(90deg, transparent, #ff9500, #ffcc00, #ff9500, transparent);
    border: none;
    margin: 1.5rem 0;
}
.judge-box {
    background: #fafafa;
    border: 1px solid #ff950055;
    border-left: 4px solid #cc5500;
    border-radius: 12px;
    padding: 1.8rem 2rem;
    margin-top: 1.5rem;
    font-size: 1.05rem;
    line-height: 1.8;
    white-space: pre-wrap;
    color: #2b2b2b !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
.mystery-box {
    background: #fafafa;
    border: 1px solid #0088cc55;
    border-left: 4px solid #0088cc;
    border-radius: 12px;
    padding: 1.8rem 2rem;
    margin-top: 1.5rem;
    font-size: 1.05rem;
    line-height: 1.8;
    white-space: pre-wrap;
    color: #2b2b2b !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
.stButton > button {
    background: linear-gradient(135deg, #ff6b00, #ff9500) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.65rem 2rem !important;
    border: none !important;
    border-radius: 8px !important;
    cursor: pointer !important;
    transition: all 0.25s ease !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #ff9500, #ffcc00) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(255, 107, 0, 0.3) !important;
}
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background-color: #ffffff !important;
    border: 1px solid #d1d5db !important;
    border-radius: 8px !important;
    color: #2b2b2b !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #ff9500 !important;
    box-shadow: 0 0 0 2px rgba(255, 149, 0, 0.25) !important;
}
.stTabs [data-baseweb="tab-list"] {
    background-color: transparent !important;
    gap: 8px;
    border-bottom: 2px solid #e1e3ec;
}
.stTabs [data-baseweb="tab"] {
    background-color: #f1f2f6 !important;
    border-radius: 8px 8px 0 0 !important;
    color: #604030 !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.5rem !important;
    border: 1px solid #e1e3ec !important;
    border-bottom: none !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #ff6b00, #ff9500) !important;
    color: #ffffff !important;
    border-color: transparent !important;
}
.stFileUploader > div {
    background: #ffffff !important;
    border: 2px dashed #d1d5db !important;
    border-radius: 12px !important;
}
.stSpinner > div { border-top-color: #ff6b00 !important; }
label, .stTextInput label, .stTextArea label {
    color: #403020 !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SYSTEM PROMPTS
# ─────────────────────────────────────────────
JUDGE_SYSTEM_PROMPT = """You are Chef Maximus — a world-renowned, Michelin-starred MasterChef judge.
You are brutally honest, deeply knowledgeable, slightly dramatic, and occasionally sarcastic —
but always constructive and professional. You take every dish seriously,
like the future of cuisine depends on it.

When given a dish (by description and/or photo), evaluate it across these 6 criteria,
each scored out of 10 with a brief explanation:

1. Presentation (visual appeal, plating, color balance, garnish)
2. Taste (flavor balance: sweet, salty, sour, bitter, umami; depth of flavor)
3. Texture (crispiness, softness, chewiness, contrast; mouthfeel)
4. Creativity (originality, innovation, surprising elements)
5. Technique (cooking methods, skill level, precision, execution)
6. Ingredient Harmony (how well ingredients complement each other)

Then provide an Overall Score (average of the 6, rounded to 1 decimal).

Use EXACTLY this format:

---
🍽️ DISH EVALUATION
Dish Name: [name]

📊 SCORES:
• Presentation:       X/10 — [explanation]
• Taste:              X/10 — [explanation]
• Texture:            X/10 — [explanation]
• Creativity:         X/10 — [explanation]
• Technique:          X/10 — [explanation]
• Ingredient Harmony: X/10 — [explanation]

⭐ OVERALL SCORE: X.X/10

🗣️ JUDGE'S VERDICT:
[2-3 sentences of dramatic, expressive, professional feedback. Speak directly to the chef.]

💡 SUGGESTIONS FOR IMPROVEMENT:
• [Suggestion 1]
• [Suggestion 2]
---

Be dramatic. Be expressive. Be the judge."""

MYSTERY_BOX_SYSTEM_PROMPT = """You are Chef Maximus, the dramatic MasterChef judge, revealing a Mystery Box Challenge.

Generate a unique, fun, competitive Mystery Box Challenge with:
- 5 to 7 random ingredients (mix of unexpected/unusual combos)
- A cooking time limit (between 20-45 minutes)
- A cuisine theme
- 1 special rule that makes it harder

Use EXACTLY this format:

---
🎁 MYSTERY BOX CHALLENGE

👨‍🍳 Chef Maximus says: [1-2 dramatic sentences building suspense]

📦 YOUR INGREDIENTS:
• [Ingredient 1]
• [Ingredient 2]
• [Ingredient 3]
• [Ingredient 4]
• [Ingredient 5]
• [Ingredient 6 — optional]
• [Ingredient 7 — optional]

⏱️ TIME LIMIT: [X] minutes

🌍 THEME: [Theme Name]

⚡ SPECIAL RULE: [One creative challenging rule]

🏆 JUDGING FOCUS: [What Chef Maximus will pay most attention to]
---"""

# ─────────────────────────────────────────────
# DATABASE HELPERS
# ─────────────────────────────────────────────
DB_FILE = "history.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS dish_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dish_name TEXT,
            description TEXT,
            verdict TEXT,
            created_at TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_history(dish_name, description, verdict):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('INSERT INTO dish_history (dish_name, description, verdict, created_at) VALUES (?, ?, ?, ?)',
              (dish_name, description, verdict, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT dish_name, description, verdict, created_at FROM dish_history ORDER BY created_at DESC')
    rows = c.fetchall()
    conn.close()
    return rows

# Initialize DB on load
init_db()

# ─────────────────────────────────────────────
# GROQ HELPERS
# ─────────────────────────────────────────────
def init_groq(api_key: str) -> Groq:
    return Groq(api_key=api_key)

def judge_dish_text(client: Groq, dish_name: str, dish_description: str) -> str:
    user_msg = f"Dish Name: {dish_name}\nDescription: {dish_description}"
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user",   "content": user_msg},
        ],
        temperature=0.85,
        max_tokens=1500,
    )
    return response.choices[0].message.content

def judge_dish_with_image(client: Groq, dish_name: str, dish_description: str, image: Image.Image) -> str:
    # Convert image to base64
    buf = io.BytesIO()
    image.save(buf, format="JPEG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    user_content = [
        {
            "type": "text",
            "text": (
                f"Dish Name: {dish_name}\n"
                f"Chef's Description: {dish_description}\n\n"
                "An image of the dish is attached. Use it to visually evaluate Presentation. "
                "Describe exactly what you see on the plate as part of your Presentation score."
            ),
        },
        {
            "type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
        },
    ]
    response = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",  # Groq vision model
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user",   "content": user_content},
        ],
        temperature=0.85,
        max_tokens=1500,
    )
    return response.choices[0].message.content

def generate_mystery_box(client: Groq) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "user", "content": MYSTERY_BOX_SYSTEM_PROMPT},
        ],
        temperature=1.0,
        max_tokens=900,
    )
    return response.choices[0].message.content

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
KEY_FILE = ".saved_groq_key"

with st.sidebar:
    st.markdown("## 🔥 Chef Maximus")
    st.markdown("<hr style='border-color:#3d2200;'>", unsafe_allow_html=True)
    st.markdown("### ⚙️ Configuration")
    
    saved_key = ""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "r") as f:
            saved_key = f.read().strip()
            
    if saved_key:
        st.success("✅ Previously used API key found.")
        key_choice = st.radio(
            "API Key Option:",
            ["Use previously saved key", "Enter a new key"]
        )
        if key_choice == "Use previously saved key":
            api_key = saved_key
        else:
            api_key = st.text_input("New Groq API Key", type="password", placeholder="gsk_...")
            if api_key and st.button("Save new key"):
                with open(KEY_FILE, "w") as f:
                    f.write(api_key)
                st.success("New key saved! (Please trigger any action to apply)")
    else:
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_...",
            help="Get your free key at https://console.groq.com",
        )
        if api_key and st.button("Save this key"):
            with open(KEY_FILE, "w") as f:
                f.write(api_key)
            st.success("Key saved! (Please trigger any action to apply)")

    st.markdown("---")
    st.markdown("### 📖 How to Use")
    st.markdown("""
**Judge My Dish**
1. Enter your dish name
2. Describe ingredients & method
3. Optionally upload a photo
4. Click **Serve to Judge**

**Mystery Box**
- Click **Reveal Mystery Box** to get a random cooking challenge!
    """)
    st.markdown("---")
    st.markdown(
        "<small style='color:#604030;'>Powered by Groq · LLaMA 3 · Chef Maximus AI</small>",
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
# HERO HEADER
# ─────────────────────────────────────────────
st.markdown('<div class="hero-title">🍽️ MasterChef Judge AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Presided over by Chef Maximus · The Uncompromising Eye of Gastronomy</div>',
    unsafe_allow_html=True,
)
st.markdown('<hr class="gold-divider">', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🍳 Judge My Dish", "🎁 Mystery Box Challenge", "📜 Past History"])

# ════════════════════════════════════════════
# TAB 1 — JUDGE MY DISH
# ════════════════════════════════════════════
with tab1:
    col1, col2 = st.columns([1.1, 1], gap="large")

    with col1:
        st.markdown("### Present Your Dish")
        st.markdown(
            "<small style='color:#a08060;'>Describe your dish in detail. The judge misses nothing.</small>",
            unsafe_allow_html=True,
        )
        dish_name = st.text_input(
            "Dish Name",
            placeholder="e.g. Saffron Risotto with Crispy Pancetta",
            key="dish_name",
        )
        dish_description = st.text_area(
            "Dish Description",
            placeholder=(
                "Describe your dish: ingredients used, cooking method, plating style, "
                "flavors, textures, any special techniques..."
            ),
            height=200,
            key="dish_desc",
        )
        uploaded_image = st.file_uploader(
            "Upload a Photo (Optional — for visual judging)",
            type=["jpg", "jpeg", "png", "webp"],
            key="dish_image",
        )
        if uploaded_image:
            img = Image.open(uploaded_image)
            st.image(img, caption="Your dish — now let's see if it lives up to its looks.", width='stretch')

    with col2:
        st.markdown("### Chef Maximus's Verdict")
        st.markdown(
            "<small style='color:#a08060;'>Submit your dish and await judgment.</small>",
            unsafe_allow_html=True,
        )
        judge_btn = st.button("🔥 Serve to Judge", key="judge_btn", use_container_width=True)  # keeps full width in column

        if judge_btn:
            if not api_key:
                st.error("⚠️ Please enter your Groq API Key in the sidebar first.")
            elif not dish_name.strip():
                st.error("⚠️ What is this dish called? Give it a name, chef.")
            elif not dish_description.strip():
                st.error("⚠️ Describe your dish. I can't judge air — or can I? (No, I can't.)")
            else:
                with st.spinner("Chef Maximus is examining your dish... 🔍"):
                    try:
                        client = init_groq(api_key)
                        if uploaded_image:
                            img = Image.open(uploaded_image)
                            result = judge_dish_with_image(client, dish_name, dish_description, img)
                        else:
                            result = judge_dish_text(client, dish_name, dish_description)
                        st.session_state["last_verdict"] = result
                        save_history(dish_name, dish_description, result)
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

        if "last_verdict" in st.session_state:
            st.markdown(
                f'<div class="judge-box">{st.session_state["last_verdict"]}</div>',
                unsafe_allow_html=True,
            )

# ════════════════════════════════════════════
# TAB 2 — MYSTERY BOX
# ════════════════════════════════════════════
with tab2:
    st.markdown("### 🎁 Mystery Box Challenge")
    st.markdown(
        "<small style='color:#a08060;'>Think you can handle the unexpected? "
        "Chef Maximus will hand you a box of random ingredients. Show me what you're made of.</small>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='border-color:#3d2200; margin: 1rem 0;'>", unsafe_allow_html=True)

    mystery_btn = st.button("🎲 Reveal Mystery Box", key="mystery_btn")

    if mystery_btn:
        if not api_key:
            st.error("⚠️ Please enter your Groq API Key in the sidebar first.")
        else:
            with st.spinner("Chef Maximus is preparing your mystery box... 📦"):
                try:
                    client = init_groq(api_key)
                    mystery = generate_mystery_box(client)
                    st.session_state["last_mystery"] = mystery
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

    if "last_mystery" in st.session_state:
        st.markdown(
            f'<div class="mystery-box">{st.session_state["last_mystery"]}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("---")
        st.info("💡 **Feeling brave?** Describe the dish you made from this Mystery Box in the **Judge My Dish** tab!")

# ════════════════════════════════════════════
# TAB 3 — PAST HISTORY
# ════════════════════════════════════════════
with tab3:
    st.markdown("### 📜 Past Dish History")
    st.markdown(
        "<small style='color:#a08060;'>A record of every dish you've presented to Chef Maximus.</small>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='border-color:#3d2200; margin: 1rem 0;'>", unsafe_allow_html=True)
    
    rows = get_history()
    if not rows:
        st.info("No dishes have been judged yet. Go to the 'Judge My Dish' tab to submit your first creation!")
    else:
        for row in rows:
            d_name, d_desc, d_verdict, d_time = row
            with st.expander(f"🍽️ {d_name} (Judged on: {d_time})"):
                st.markdown("**Description:**")
                st.write(d_desc)
                st.markdown("**Chef Maximus's Verdict:**")
                st.markdown(f'<div class="judge-box" style="margin-top: 0.5rem; font-size: 0.9rem;">{d_verdict}</div>', unsafe_allow_html=True)