import sqlite3
import time
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.metrics import confusion_matrix

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "human_checksum.db"

ITEMS = {
    "Apple": ["Fruit", "Vegetable", "Animal", "Other"],
    "Carrot": ["Fruit", "Vegetable", "Animal", "Other"],
    "Dog": ["Fruit", "Vegetable", "Animal", "Other"],
    "Rose": ["Flower", "Tree", "Animal", "Other"],
    "Banana": ["Fruit", "Vegetable", "Animal", "Other"],
    "Parrot": ["Fruit", "Bird", "Animal", "Other"],
    "Mango": ["Fruit", "Vegetable", "Animal", "Other"],
    "Sunflower": ["Flower", "Tree", "Animal", "Other"],
}
REFERENCE = {
    "Apple": "Fruit", "Carrot": "Vegetable", "Dog": "Animal",
    "Rose": "Flower", "Banana": "Fruit", "Parrot": "Bird",
    "Mango": "Fruit", "Sunflower": "Flower",
}

st.set_page_config(page_title="The Human Checksum", page_icon="🧩", layout="wide")


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                participant_id TEXT NOT NULL,
                item TEXT NOT NULL,
                answer TEXT NOT NULL,
                confidence INTEGER NOT NULL CHECK(confidence BETWEEN 1 AND 5),
                response_time REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(participant_id, item)
            )
        """)
        conn.commit()


def load_responses():
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM responses ORDER BY created_at", conn)


initialize_database()

st.title("🧩 The Human Checksum")
st.caption("A mini research application for studying human classification agreement.")

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Participant Classification", "Research Dashboard", "About"]
)

if page == "Home":
    st.header("Project Overview")
    st.write(
        "The Human Checksum investigates how different people classify the same "
        "everyday objects and how disagreements affect data quality."
    )
    st.info(
        "**Research question:** How do errors emerge when different people "
        "independently record, interpret, or classify the same information?"
    )
    a, b, c = st.columns(3)
    a.metric("Classification items", len(ITEMS))
    b.metric("Categories", len(set(REFERENCE.values())))
    b.write("Fruit, Vegetable, Animal, Flower, Bird")
    c.metric("Storage", "SQLite")
    st.subheader("How to use")
    st.markdown(
        "1. Each volunteer enters an anonymous participant ID.\n"
        "2. The participant classifies each item independently.\n"
        "3. The app records the answer, confidence, and response time.\n"
        "4. Open **Research Dashboard** to explore agreement and disagreements."
    )
    st.warning(
        "Use anonymous IDs only. Ask for informed consent before collecting "
        "real volunteer responses. The reference labels are used for comparison."
    )

elif page == "Participant Classification":
    st.header("Participant Classification")
    participant_id = st.text_input(
        "Anonymous Participant ID",
        placeholder="Example: P01",
        help="Use the same ID if you return later. Do not enter your name or other personal details."
    ).strip()

    if not participant_id:
        st.info("Enter an anonymous participant ID to begin.")
    else:
        df_existing = load_responses()
        done = set(
            df_existing.loc[
                df_existing["participant_id"] == participant_id, "item"
            ].tolist()
        ) if not df_existing.empty else set()
        remaining = [item for item in ITEMS if item not in done]

        st.progress(len(done) / len(ITEMS), text=f"{len(done)} of {len(ITEMS)} items completed")

        if not remaining:
            st.success("You have completed all classification items. Thank you!")
        else:
            item = st.selectbox("Choose an item to classify", remaining, key="item_select")
            st.subheader(f"What category does **{item}** belong to?")
            st.write("Select the category that best describes the item.")
            answer = st.radio("Your classification", ITEMS[item], key=f"answer_{item}")
            confidence = st.slider(
                "How confident are you in your answer?",
                min_value=1, max_value=5, value=3,
                help="1 = Not confident, 5 = Very confident",
                key=f"confidence_{item}"
            )

            timer_key = f"start_{participant_id}_{item}"
            if timer_key not in st.session_state:
                st.session_state[timer_key] = time.time()

            if st.button("Submit classification", type="primary"):
                elapsed = round(max(0.0, time.time() - st.session_state[timer_key]), 2)
                try:
                    with get_connection() as conn:
                        conn.execute(
                            """INSERT INTO responses
                            (participant_id, item, answer, confidence, response_time)
                            VALUES (?, ?, ?, ?, ?)""",
                            (participant_id, item, answer, confidence, elapsed)
                        )
                        conn.commit()
                    st.success(f"Response saved for {item}.")
                    st.session_state.pop(timer_key, None)
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("A response for this item and participant ID already exists.")

elif page == "Research Dashboard":
    st.header("Research Dashboard")
    df = load_responses()

    if df.empty:
        st.warning("No responses have been collected yet. Complete some classification tasks first.")
    else:
        df["reference"] = df["item"].map(REFERENCE)
        df["correct"] = df["answer"] == df["reference"]

        # Per-item agreement: largest category count divided by number of responses.
        item_agreement = (
            df.groupby("item")["answer"]
            .apply(lambda values: values.value_counts(normalize=True).max())
            .rename("agreement")
            .reset_index()
        )
        overall_agreement = item_agreement["agreement"].mean() * 100

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total responses", len(df))
        m2.metric("Participants", df["participant_id"].nunique())
        m3.metric("Average item agreement", f"{overall_agreement:.1f}%")
        m4.metric("Reference-label accuracy", f"{df['correct'].mean() * 100:.1f}%")

        st.caption(
            "Agreement is calculated among the responses currently collected. "
            "Items with only one response show 100% agreement, so collect multiple "
            "participants' responses before interpreting this measure."
        )

        left, right = st.columns(2)
        with left:
            st.subheader("Agreement by item")
            fig = px.bar(
                item_agreement, x="item", y="agreement",
                range_y=[0, 1], labels={"item": "Item", "agreement": "Agreement proportion"}
            )
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.subheader("Confidence distribution")
            fig = px.histogram(
                df, x="confidence", nbins=5,
                labels={"confidence": "Confidence (1–5)"}
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Average response time by item")
        timing = df.groupby("item", as_index=False)["response_time"].mean()
        fig = px.bar(timing, x="item", y="response_time",
                     labels={"response_time": "Seconds", "item": "Item"})
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Reference label vs participant answer")
        labels = sorted(set(REFERENCE.values()) | set(df["answer"].unique()))
        matrix = confusion_matrix(df["reference"], df["answer"], labels=labels)
        fig = px.imshow(
            matrix, x=labels, y=labels, text_auto=True,
            labels={"x": "Participant answer", "y": "Reference label", "color": "Count"},
            aspect="auto"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Collected responses")
        st.dataframe(
            df[["participant_id", "item", "answer", "reference",
                "correct", "confidence", "response_time", "created_at"]],
            use_container_width=True
        )
        st.download_button(
            "Download responses as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="human_checksum_responses.csv",
            mime="text/csv"
        )

elif page == "About":
    st.header("About this mini project")
    st.markdown(
        """
        **The Human Checksum** is a small CSE research prototype. It demonstrates
        how independently collected human labels can be compared.

        **Technologies:** Python, Streamlit, SQLite, Pandas, Plotly and scikit-learn.

        **Current scope:** text-based everyday-object classification, anonymous
        participant IDs, confidence ratings, response-time recording, descriptive
        agreement analysis, confusion matrix and CSV export.

        **Limitations:** This mini version does not calculate Cohen's Kappa,
        Fleiss' Kappa or Krippendorff's Alpha, and it does not implement the
        improved-guidelines experiment. The confusion matrix compares responses
        with predefined reference labels; it is not an inter-rater reliability
        metric. Response time is approximate and includes time spent before
        submitting the displayed task.
        """
    )
    st.caption("For classroom demonstration and supervised research use.")
