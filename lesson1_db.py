import sqlite3
connection=sqlite3.connect("retail.db")
cursor=connection.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS products
(id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT NOT NULL,
price REAL NOT NULL,
stock INTEGER NOT NULL
)"""
)
connection.commit()
connection.close
print("success! Your retail database and product table are ready.")