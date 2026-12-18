import sqlite3
def view_products():
    connection =sqlite3.connect("retail.db")
    cursor=connection.cursor()
    cursor.execute("SELECT * FROM products")
    items=cursor.fetchall()
    connection.close()

    print("\n--- Current Inventory ---")
    for item in items:
        print(f"ID: {item[0]} | Name: {item[1]} | Price: {item[2]} | Stock: {item[3]}")
def sell_product(product_id, quantity):
    connection=sqlite3.connect("retail.db")
    cursor=connection.cursor()
    cursor.execute("SELECT name, price, stock FROM products WHERE id=?", (product_id,))
    product=cursor.fetchone()

    if product is None:
        print("Error: Product not found.")
        connection.close()
        return
    name, price, current_stock = product
    if quantity>current_stock:
        print(f"Error: Only {current_stock} left in stock for '{name}'.")
        connection.close()
        return

    subtotal=price*quantity
    gst_amount=subtotal*0.18
    grandtotal=subtotal+gst_amount

    new_stock=current_stock-quantity
    cursor.execute("UPDATE products SET stock=? WHERE id=?", (new_stock, product_id))
    connection.commit()
    connection.close()

    print(f"\n--- Billing Details ---")
    print(f"item: {name} | Quantity: {quantity}")
    print(f"unit Price: Rs.{price:.2f}")
    print(f"Subtotal: Rs.{subtotal:.2f}")
    print(f"GST (18%): Rs.{gst_amount:.2f}")
    print(f"Grand Total: Rs.{grandtotal:.2f}")
    print(f"Stock updated. New stock for '{name}': {new_stock}")
while True:
    print("\n===SMART RETAIL POS===")
    print("1. view Inventory")
    print("2. make a Sale (Billing)")
    print("3. Exit")

    choice=input("Enter your choice (1-3): ")
    if choice ==  "1":
        view_products()
    elif choice == "2":
        view_products()
        try:
            p_id=int(input("Enter the product ID to sell: "))
            qty=int(input("Enter the quantity to sell: "))
            if qty<=0:
                print("Quantity must be atleast 1.")
            else:
                sell_product(p_id, qty)
        except ValueError:
            print("Invalid input. Please enter valid numbers for product ID and quantity.")
    elif choice == "3":
        print("Closing Pos. Goodbye!")
        break
    else:
        print("Invalid choice. Please try again.")