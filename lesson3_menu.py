import sqlite3
def add_product(name,price,stock):
    connection=sqlite3.connect("retail.db")
    cursor=connection.cursor()
    cursor.execute("INSERT INTO PRODUCTS(name, price, stock) VALUES(?, ?, ?)",
                    (name, price, stock)
                   )
    connection.commit()
    connection.close()
    print(f"Product {name} added successfully with price {price} and stock {stock}.")
def view_products():
    connection=sqlite3.connect("retail.db")
    cursor=connection.cursor()
    cursor.execute("SELECT * FROM products")
    items=cursor.fetchall()
    connection.close()

    print("\n--- Inventory ---")
    if not items:
        print("No products found in the inventory.")
    for item in items:
        print(f"ID: {item[0]} | Name: {item[1]} | Price: {item[2]} | Stock: {item[3]}")
while True:
    print("\n--- SMART RETAIL MENU ---")
    print("1. Add Product")
    print("2. View Products")
    print("3. Exit")
    choice = input("Enter your choice (1-3): ")

    if choice == '1':
        name = input("Enter product name: ")
        price = float(input("Enter product price: "))
        stock = int(input("Enter product stock: "))
        add_product(name, price, stock)
    elif choice == '2':
        view_products()
    elif choice == '3':
        print("Exiting the program.")
        break
    else:
        print("Invalid choice. Please try again.")