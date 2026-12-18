import sqlite3
import pandas as pd
import streamlit as st
from google import genai

st.set_page_config(page_title="Smart Retail AI Co-Pilot", layout="wide")
st.title("Smart Retail AI Co-Pilot")

st.sidebar.header("AI Settings")
api_key = st.sidebar.text_input("Enter your Gemini API Key", type="password")

conn = sqlite3.connect("retail.db")
products_df = pd.read_sql_query("SELECT * FROM products", conn)
sales_df = pd.read_sql_query("SELECT * FROM sales", conn)
conn.close()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Current Inventory")
    st.dataframe(products_df, width="stretch", hide_index=True)
with col2:
    st.subheader("Sales History")
    st.dataframe(sales_df, width="stretch", hide_index=True)

st.divider()

st.subheader("Ask Your AI Store Manager")
user_question = st.text_input(
    "Ask anything about your inventory, profit, or restocking:",
    placeholder="e.g., Which item has the best profit margin, and what needs restocking?"
)

if st.button("Ask AI", type="primary"):
    if not api_key:
        st.warning("Please paste your Gemini API key in the left sidebar first.")
    elif not user_question.strip():
        st.warning("Type a question first!")
    else:
        with st.spinner("Analyzing your store data..."):
            try:
                inventory_text = products_df.to_string(index=False)
                sales_text = sales_df.to_string(index=False) if not sales_df.empty else "No sales yet."

                prompt = f"""
You are a helpful AI Retail Analyst for a store. Answer the owner's question accurately
using ONLY the live database tables below. Keep your answer clear, practical, and concise.

=== LIVE INVENTORY TABLE ===
{inventory_text}

=== LIVE SALES TABLE ===
{sales_text}

=== STORE OWNER'S QUESTION ===
{user_question}
"""
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )

                st.success("AI Analysis:")
                st.write(response.text)

            except Exception as e:
                st.error(f"AI Error: {e}")