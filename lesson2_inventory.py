import sqlite3
def add_product(name,price,stock):
    connection=sqlite3.connect("retail.db")
    cursor=connection.cursor()
    cursor.execute("INSERT INTO PRODUCTS(name, price, stock) VALUES(?, ?, ?)",
                    (name, price, stock)
                   )
    connection.commit()
    connection.close()
    print(f"Added {name} | Price: {price} | Stock: {stock} to the database.")


def view_products():
    connection=sqlite3.connect("retail.db")
    cursor=connection.cursor()
    cursor.execute("SELECT * FROM products")
    items = cursor.fetchall()
    connection.close()

    print("\n--- Inventory ---")
    for item in items:
        print(f"ID: {item[0]} | Name: {item[1]} | Price: {item[2]} | Stock: {item[3]}")

add_product("cotton kurti",750.0,10)
add_product("silk saree",1500.0,5)

view_products()