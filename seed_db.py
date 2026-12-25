"""Create a small sample shop database."""
import random
import sqlite3
from datetime import date, timedelta

def seed(path="shop.db"):
    random.seed(42)
    con = sqlite3.connect(path)
    con.executescript("""
    DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS products;
    CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT, city TEXT);
    CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, price REAL);
    CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
        product_id INTEGER REFERENCES products(id), quantity INTEGER, order_date TEXT);
    """)
    names = ["Asha", "Ravi", "Meena", "Kiran", "Divya", "Arjun", "Sana", "Vikram"]
    cities = ["Hyderabad", "Bengaluru", "Pune", "Chennai"]
    con.executemany("INSERT INTO customers(name, city) VALUES (?, ?)",
                    [(n, random.choice(cities)) for n in names])
    con.executemany("INSERT INTO products(name, price) VALUES (?, ?)",
                    [("Keyboard", 900), ("Mouse", 400), ("Monitor", 8500), ("Headset", 1500)])
    con.executemany("INSERT INTO orders(customer_id, product_id, quantity, order_date) VALUES (?,?,?,?)",
                    [(random.randint(1, 8), random.randint(1, 4), random.randint(1, 3),
                      str(date(2026, 1, 1) + timedelta(days=random.randint(0, 300)))) for _ in range(200)])
    con.commit()
    con.close()

if __name__ == "__main__":
    seed()
    print("Created shop.db")
