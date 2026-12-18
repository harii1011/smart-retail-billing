import sqlite3
from datetime import datetime

import pandas as pd
import streamlit as st  # type: ignore

# Page setup (must be the first Streamlit command)
st.set_page_config(page_title="Smart Retail POS", layout="wide")
st.title("Smart Retail Management Dashboard")

# Helper function to connect to our existing database
def get_connection():
    return sqlite3.connect("retail.db")

# --- SIDEBAR: ADD NEW PRODUCT ---
st.sidebar.header("Add New Product")
with st.sidebar.form("add_product_form", clear_on_submit=True):
    new_name = st.text_input("Product Name")
    new_price = st.number_input("Selling Price (Rs.)", min_value=1.0, step=10.0)
    new_stock = st.number_input("Initial Stock", min_value=1, step=1)
    submitted = st.form_submit_button("Save Product")

    if submitted and new_name.strip():
        conn = get_connection()
        conn.execute(
            "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
            (new_name.strip(), new_price, int(new_stock))
        )
        conn.commit()
        conn.close()
        st.sidebar.success(f"Added '{new_name}'!")

# --- LOAD DATA WITH PANDAS ---
conn = get_connection()
products_df = pd.read_sql_query("SELECT * FROM products", conn)
sales_df = pd.read_sql_query("SELECT * FROM sales", conn)
conn.close()

# --- TOP KPI METRICS ---
col1, col2, col3 = st.columns(3)
total_revenue = sales_df["grand_total"].sum() if not sales_df.empty else 0.0
total_gst = sales_df["gst_amount"].sum() if not sales_df.empty else 0.0
low_stock_count = len(products_df[products_df["stock"] <= 3])

col1.metric("Total Revenue", f"Rs. {total_revenue:,.2f}")
col2.metric("Total GST Collected (5%)", f"Rs. {total_gst:,.2f}")
col3.metric("Low Stock Alerts (<= 3)", low_stock_count)

st.divider()

# --- MAIN AREA: BILLING (LEFT) & INVENTORY (RIGHT) ---
left_col, right_col = st.columns([1, 1.3])

with left_col:
    st.subheader("Quick Billing (POS)")
    if products_df.empty:
        st.info("Add products from the sidebar first.")
    else:
        # Map product names to their IDs for a clean dropdown
        product_map = {
            f"{row['name']} (Rs.{row['price']} | Stock: {row['stock']})": row["id"]
            for _, row in products_df.iterrows()
        }
        selected_label = st.selectbox("Select Product", list(product_map.keys()))
        sell_qty = st.number_input("Quantity", min_value=1, step=1)

        if st.button("Complete Sale", type="primary"):
            p_id = product_map[selected_label]
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name, price, stock FROM products WHERE id = ?", (p_id,))
            name, price, current_stock = cursor.fetchone()

            if sell_qty > current_stock:
                st.error(f"Only {current_stock} units left in stock!")
            else:
                subtotal = price * sell_qty
                gst = subtotal * 0.05
                total = subtotal + gst
                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                cursor.execute("UPDATE products SET stock = ? WHERE id = ?", (current_stock - sell_qty, p_id))
                cursor.execute(
                    "INSERT INTO sales (product_name, quantity, subtotal, gst_amount, grand_total, sold_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (name, int(sell_qty), subtotal, gst, total, ts)
                )
                conn.commit()
                st.success(f"Sold {sell_qty} x {name} for Rs. {total:.2f}!")
                st.rerun()  # Refresh dashboard numbers immediately
            conn.close()

with right_col:
    st.subheader("Live Inventory")
    st.dataframe(products_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Recent Sales Log")
st.dataframe(sales_df, use_container_width=True, hide_index=True)