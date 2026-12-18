import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Smart Retail Analytics", layout="wide")
st.title("Smart Retail POS & Profit Analytics")

def get_connection():
    return sqlite3.connect("retail.db")

def upgrade_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(products)")
    product_cols = [col[1] for col in cursor.fetchall()]
    if "cost_price" not in product_cols:
        cursor.execute("ALTER TABLE products ADD COLUMN cost_price REAL DEFAULT 0.0")

    cursor.execute("PRAGMA table_info(sales)")
    sales_cols = [col[1] for col in cursor.fetchall()]
    if "profit" not in sales_cols:
        cursor.execute("ALTER TABLE sales ADD COLUMN profit REAL DEFAULT 0.0")

    conn.commit()
    conn.close()

upgrade_database()

st.sidebar.header("Add / Restock Product")
with st.sidebar.form("product_form", clear_on_submit=True):
    new_name = st.text_input("Product Name")
    cost_price = st.number_input("Cost Price - What you paid (Rs.)", min_value=0.0, step=10.0)
    sell_price = st.number_input("Selling Price - Customer price (Rs.)", min_value=1.0, step=10.0)
    new_stock = st.number_input("Stock Quantity", min_value=1, step=1)
    submitted = st.form_submit_button("Save Product")

    if submitted and new_name.strip():
        conn = get_connection()
        conn.execute(
            "INSERT INTO products (name, cost_price, price, stock) VALUES (?, ?, ?, ?)",
            (new_name.strip(), cost_price, sell_price, int(new_stock))
        )
        conn.commit()
        conn.close()
        st.sidebar.success(f"Saved '{new_name}'!")

conn = get_connection()
products_df = pd.read_sql_query("SELECT * FROM products", conn)
sales_df = pd.read_sql_query("SELECT * FROM sales", conn)
conn.close()

col1, col2, col3, col4 = st.columns(4)
total_revenue = sales_df["grand_total"].sum() if not sales_df.empty else 0.0
total_profit = sales_df["profit"].sum() if not sales_df.empty else 0.0
total_gst = sales_df["gst_amount"].sum() if not sales_df.empty else 0.0
low_stock = len(products_df[products_df["stock"] <= 3])

col1.metric("Total Revenue", f"Rs. {total_revenue:,.2f}")
col2.metric("Total Net Profit", f"Rs. {total_profit:,.2f}")
col3.metric("GST Collected (5%)", f"Rs. {total_gst:,.2f}")
col4.metric("Low Stock Items", low_stock)

st.divider()

left_col, right_col = st.columns([1, 1.3])

with left_col:
    st.subheader("Quick Billing (POS)")
    if not products_df.empty:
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
            cursor.execute("SELECT name, cost_price, price, stock FROM products WHERE id = ?", (p_id,))
            name, c_price, s_price, current_stock = cursor.fetchone()

            if sell_qty > current_stock:
                st.error(f"Only {current_stock} units left in stock!")
            else:
                subtotal = s_price * sell_qty
                gst = subtotal * 0.18
                total = subtotal + gst
                sale_profit = (s_price - (c_price or 0.0)) * sell_qty
                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                cursor.execute("UPDATE products SET stock = ? WHERE id = ?", (current_stock - sell_qty, p_id))
                cursor.execute(
                    """INSERT INTO sales (product_name, quantity, subtotal, gst_amount, grand_total, profit, sold_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (name, int(sell_qty), subtotal, gst, total, sale_profit, ts)
                )
                conn.commit()
                st.success(f"Sold {sell_qty} x {name} | Profit: Rs. {sale_profit:.2f}")
                st.rerun()
            conn.close()

with right_col:
    st.subheader("Revenue by Product")
    if sales_df.empty:
        st.info("Make a sale to generate your first chart!")
    else:
        chart_data = sales_df.groupby("product_name")["grand_total"].sum()
        st.bar_chart(chart_data)

st.divider()

st.subheader("Inventory & Profit Margins")
if not products_df.empty:
    products_df["unit_profit"] = products_df["price"] - products_df["cost_price"].fillna(0)
    st.dataframe(products_df, use_container_width=True, hide_index=True)