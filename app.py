import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime
from google import genai

st.set_page_config(page_title="Smart Retail POS & AI Suite", layout="wide")
st.title("Smart Retail Management & AI Suite")

def get_connection():
    return sqlite3.connect("retail.db")


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cost_price REAL DEFAULT 0.0,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            gst_amount REAL NOT NULL,
            grand_total REAL NOT NULL,
            profit REAL DEFAULT 0.0,
            sold_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

st.sidebar.header("AI Co-Pilot Settings")
api_key = st.sidebar.text_input("Gemini API Key", type="password")

st.sidebar.divider()
st.sidebar.header("Add New Product")
with st.sidebar.form("add_product_form", clear_on_submit=True):
    new_name = st.text_input("Product Name")
    cost_price = st.number_input("Cost Price (Rs.)", min_value=0.0, step=10.0)
    sell_price = st.number_input("Selling Price (Rs.)", min_value=1.0, step=10.0)
    new_stock = st.number_input("Initial Stock", min_value=1, step=1)
    submitted = st.form_submit_button("Save Product")

    if submitted and new_name.strip():
        conn = get_connection()
        conn.execute(
            "INSERT INTO products (name, cost_price, price, stock) VALUES (?, ?, ?, ?)",
            (new_name.strip(), cost_price, sell_price, int(new_stock))
        )
        conn.commit()
        conn.close()
        st.sidebar.success(f"Added '{new_name}'!")

conn = get_connection()
products_df = pd.read_sql_query("SELECT * FROM products", conn)
sales_df = pd.read_sql_query("SELECT * FROM sales", conn)
conn.close()

c1, c2, c3, c4 = st.columns(4)
total_rev = sales_df["grand_total"].sum() if not sales_df.empty else 0.0
total_profit = sales_df["profit"].sum() if not sales_df.empty else 0.0
total_gst = sales_df["gst_amount"].sum() if not sales_df.empty else 0.0
low_stock = len(products_df[products_df["stock"] <= 3])

c1.metric("Total Revenue", f"Rs. {total_rev:,.2f}")
c2.metric("Net Profit", f"Rs. {total_profit:,.2f}")
c3.metric("GST Collected (5%)", f"Rs. {total_gst:,.2f}")
c4.metric("Low Stock Alerts", low_stock)

st.divider()

tab_pos, tab_analytics, tab_ai = st.tabs([
    "POS Billing & Inventory",
    "Profit & Sales Analytics",
    "AI Retail Co-Pilot"
])

with tab_pos:
    left, right = st.columns([1, 1.3])
    with left:
        st.subheader("Quick Billing (5% GST)")
        if products_df.empty:
            st.info("Add products from the left sidebar to begin billing.")
        else:
            product_map = {
                f"{r['name']} (Rs.{r['price']} | Stock: {r['stock']})": r["id"]
                for _, r in products_df.iterrows()
            }
            selected = st.selectbox("Select Product", list(product_map.keys()))
            qty = st.number_input("Quantity", min_value=1, step=1)

            if st.button("Complete Sale", type="primary"):
                p_id = product_map[selected]
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT name, cost_price, price, stock FROM products WHERE id = ?", (p_id,))
                name, c_price, s_price, stock = cur.fetchone()

                if qty > stock:
                    st.error(f"Only {stock} units available in stock!")
                else:
                    subtotal = s_price * qty
                    gst = subtotal * 0.05
                    total = subtotal + gst
                    profit = (s_price - (c_price or 0.0)) * qty
                    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    cur.execute("UPDATE products SET stock = ? WHERE id = ?", (stock - qty, p_id))
                    cur.execute(
                        """INSERT INTO sales (product_name, quantity, subtotal, gst_amount, grand_total, profit, sold_at)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (name, int(qty), subtotal, gst, total, profit, ts)
                    )
                    conn.commit()
                    st.success(f"Sold {qty} x {name} | Total: Rs.{total:.2f} | Profit: Rs.{profit:.2f}")
                    st.rerun()
                conn.close()

    with right:
        st.subheader("Live Inventory")
        if not products_df.empty:
            display_df = products_df.copy()
            display_df["unit_profit"] = display_df["price"] - display_df["cost_price"].fillna(0)
            st.dataframe(display_df, width="stretch", hide_index=True)

with tab_analytics:
    if sales_df.empty:
        st.info("Record a sale in Tab 1 to view charts and sales history.")
    else:
        chart1, chart2 = st.columns(2)
        with chart1:
            st.subheader("Revenue by Product")
            st.bar_chart(sales_df.groupby("product_name")["grand_total"].sum())
        with chart2:
            st.subheader("Net Profit by Product")
            st.bar_chart(sales_df.groupby("product_name")["profit"].sum())

        st.subheader("Complete Sales Ledger")
        st.dataframe(sales_df, width="stretch", hide_index=True)

with tab_ai:
    st.subheader("Ask Your AI Store Manager")
    question = st.text_input(
        "Ask about profit margins, restocking priorities, or sales performance:",
        placeholder="e.g., Which product makes the highest profit per unit and what should I restock?"
    )

    if st.button("Analyze with Gemini", type="primary"):
        if not api_key:
            st.warning("Paste your Gemini API key in the left sidebar first.")
        elif not question.strip():
            st.warning("Enter a question first!")
        else:
            with st.spinner("Analyzing store database..."):
                try:
                    inv_txt = products_df.to_string(index=False)
                    sales_txt = sales_df.to_string(index=False) if not sales_df.empty else "No sales yet."

                    prompt = f"""
You are a sharp AI Retail Business Analyst. Answer the owner's question accurately
using ONLY the live store database below. Give clear numbers and actionable advice.

=== INVENTORY ===
{inv_txt}

=== SALES LEDGER ===
{sales_txt}

=== QUESTION ===
{question}
"""
                    client = genai.Client(api_key=api_key)
                    resp = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                    )
                    st.success("AI Insights:")
                    st.write(resp.text)
                except Exception as e:
                    st.error(f"AI Error: {e}")