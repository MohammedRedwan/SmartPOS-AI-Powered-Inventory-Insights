import sqlite3
import pandas as pd
import streamlit as st

DB_NAME = "smartpos.db"

def get_conn():
    return sqlite3.connect(DB_NAME)

st.title("📊 SmartPOS Inventory Dashboard")

# ----- PRODUCTS SECTION -----
st.subheader("📦 Current Inventory")

with get_conn() as conn:
    df_products = pd.read_sql_query(
        "SELECT product_id, name, stock_qty, reorder_level FROM products",
        conn
    )

if df_products.empty:
    st.info("No products in the database yet.")
else:
    st.dataframe(df_products)

# ----- HIGH DEMAND (TOP SELLING) SECTION -----
st.subheader("🔥 High Demand Products (Top Selling)")

with get_conn() as conn:
    df_sales = pd.read_sql_query("""
        SELECT p.product_id,
               p.name,
               SUM(s.quantity) AS total_sold
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_sold DESC
    """, conn)

if df_sales.empty:
    st.info("No sales data yet.")
else:
    st.dataframe(df_sales)

    # Bar chart: name vs total_sold
    chart_data = df_sales.set_index("name")["total_sold"]
    st.bar_chart(chart_data)