import sqlite3
from datetime import datetime

def setup_sales_table():
    connection = sqlite3.connect("retail.db")
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            gst_amount REAL NOT NULL,
            grand_total REAL NOT NULL,
            sold_at TEXT NOT NULL
        )
    """)
    connection.commit()
    connection.close()

def view_products():
    connection = sqlite3.connect("retail.db")
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM products")
    items = cursor.fetchall()
    connection.close()

    print("\n--- CURRENT INVENTORY ---")
    for item in items:
        print(f"ID: {item[0]} | {item[1]} | Price: Rs.{item[2]:.2f} | Stock: {item[3]}")

def sell_and_record(product_id, quantity):
    connection = sqlite3.connect("retail.db")
    cursor = connection.cursor()

    cursor.execute("SELECT name, price, stock FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()

    if product is None:
        print("Error: Product ID not found!")
        connection.close()
        return

    name, price, current_stock = product

    if quantity > current_stock:
        print(f"Error: Only {current_stock} left in stock for '{name}'.")
        connection.close()
        return

    subtotal = price * quantity
    gst_amount = subtotal * 0.18
    grand_total = subtotal + gst_amount
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "UPDATE products SET stock = ? WHERE id = ?",
        (current_stock - quantity, product_id)
    )

    cursor.execute("""
        INSERT INTO sales (product_name, quantity, subtotal, gst_amount, grand_total, sold_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, quantity, subtotal, gst_amount, grand_total, timestamp))

    connection.commit()
    connection.close()

    print(f"\nSold {quantity} x {name} | Total: Rs.{grand_total:.2f} | Saved at {timestamp}")

def view_sales_report():
    connection = sqlite3.connect("retail.db")
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM sales")
    records = cursor.fetchall()

    cursor.execute("SELECT SUM(grand_total), SUM(gst_amount) FROM sales")
    totals = cursor.fetchone()
    connection.close()

    print("\n=== SALES HISTORY & REVENUE ===")
    if not records:
        print("No sales recorded yet.")
        return

    for row in records:
        print(f"Bill #{row[0]} | {row[6]} | {row[1]} (x{row[2]}) | Total: Rs.{row[5]:.2f}")

    total_revenue = totals[0] or 0.0
    total_gst = totals[1] or 0.0
    print("---------------------------------")
    print(f"TOTAL REVENUE: Rs.{total_revenue:.2f} (Includes Rs.{total_gst:.2f} GST)")

setup_sales_table()

while True:
    print("\n=== SMART RETAIL MANAGER ===")
    print("1. View Inventory")
    print("2. Make a Sale")
    print("3. View Sales Report")
    print("4. Exit")

    choice = input("Choose an option (1-4): ")

    if choice == "1":
        view_products()
    elif choice == "2":
        view_products()
        try:
            p_id = int(input("\nEnter Product ID: "))
            qty = int(input("Enter quantity: "))
            if qty > 0:
                sell_and_record(p_id, qty)
            else:
                print("Quantity must be at least 1.")
        except ValueError:
            print("Please enter valid numbers.")
    elif choice == "3":
        view_sales_report()
    elif choice == "4":
        print("Goodbye!")
        break
    else:
        print("Invalid option.")