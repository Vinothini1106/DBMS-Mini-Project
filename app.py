import tkinter as tk
from tkinter import ttk
import sqlite3
import random
import matplotlib.pyplot as plt

# ---------------------------
# DATABASE SETUP
# ---------------------------
def setup_database():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # ---------------------------
    # TABLES WITH FOREIGN KEYS
    # ---------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS app_user (
        user_id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT UNIQUE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS product_category (
        category_id INTEGER PRIMARY KEY,
        category_name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS product_info (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT,
        category_id INTEGER,
        FOREIGN KEY (category_id) REFERENCES product_category(category_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_review (
        review_id INTEGER PRIMARY KEY,
        user_id INTEGER,
        product_id INTEGER,
        review_text TEXT,
        rating INTEGER CHECK (rating BETWEEN 1 AND 5),
        review_date TEXT,
        FOREIGN KEY (user_id) REFERENCES app_user(user_id),
        FOREIGN KEY (product_id) REFERENCES product_info(product_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS review_sentiment (
        sentiment_id INTEGER PRIMARY KEY,
        review_id INTEGER,
        sentiment_type TEXT,
        sentiment_score REAL,
        FOREIGN KEY (review_id) REFERENCES user_review(review_id)
    )
    """)

    # ---------------------------
    # INDEX
    # ---------------------------
    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_user_review
    ON user_review(user_id)
    """)

    # ---------------------------
    # TRIGGER (REAL)
    # ---------------------------
    cursor.execute("DROP TRIGGER IF EXISTS auto_sentiment")

    cursor.execute("""
    CREATE TRIGGER auto_sentiment
    AFTER INSERT ON user_review
    FOR EACH ROW
    BEGIN
        INSERT INTO review_sentiment VALUES (
            NEW.review_id,
            NEW.review_id,
            CASE 
                WHEN NEW.rating >= 4 THEN 'Positive'
                WHEN NEW.rating = 3 THEN 'Neutral'
                ELSE 'Negative'
            END,
            CASE 
                WHEN NEW.rating >= 4 THEN 0.9
                WHEN NEW.rating = 3 THEN 0.5
                ELSE 0.2
            END
        );
    END;
    """)

    # ---------------------------
    # VIEW (PROCEDURE LOGIC)
    # ---------------------------
    cursor.execute("""
    CREATE VIEW IF NOT EXISTS review_details AS
    SELECT u.name, p.product_name, r.review_text, r.rating
    FROM user_review r
    JOIN app_user u ON r.user_id = u.user_id
    JOIN product_info p ON r.product_id = p.product_id
    """)

    # ---------------------------
    # INSERT DATA (ONCE)
    # ---------------------------
    cursor.execute("SELECT COUNT(*) FROM app_user")
    if cursor.fetchone()[0] == 0:

        first_names = ["Arun","Priya","Kiran","Sneha","Rahul","Divya","Vijay"]
        last_names = ["Kumar","Sharma","Reddy","Iyer","Nair","Patel"]

        # USERS
        for i in range(1, 101):
            first = random.choice(first_names)
            last = random.choice(last_names)
            name = first + " " + last
            email = f"{first.lower()}.{last.lower()}{i}@gmail.com"

            cursor.execute(
                "INSERT INTO app_user VALUES (?,?,?)",
                (i, name, email)
            )

        # SAME 4 CATEGORIES
        cursor.executemany("INSERT INTO product_category VALUES (?,?)", [
            (1,'Electronics'),
            (2,'Clothing'),
            (3,'Home Appliances'),
            (4,'Books')
        ])

        # SAME 7 PRODUCTS
        cursor.executemany("INSERT INTO product_info VALUES (?,?,?)", [
            (1,'Mobile Phone',1),
            (2,'Laptop',1),
            (3,'Headphones',1),
            (4,'T-Shirt',2),
            (5,'Jeans',2),
            (6,'Microwave',3),
            (7,'Novel Book',4)
        ])

        review_map = {
            5: ["Excellent","Perfect"],
            4: ["Very Good","Good"],
            3: ["Average","Moderate"],
            2: ["Bad","Poor"],
            1: ["Worst","Terrible"]
        }

        for i in range(1, 101):
            rating = random.randint(1,5)
            review_text = random.choice(review_map[rating])

            cursor.execute("""
            INSERT INTO user_review VALUES (?,?,?,?,?,DATE('now'))
            """, (i, i, random.randint(1,7), review_text, rating))

    conn.commit()
    conn.close()


# ---------------------------
# GRAPH ANALYTICS (GROUP BY)
# ---------------------------
def show_analytics():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT sentiment_type, COUNT(*)
    FROM review_sentiment
    GROUP BY sentiment_type
    """)

    data = cursor.fetchall()
    conn.close()

    labels = [x[0] for x in data]
    values = [x[1] for x in data]

    colors = ["green", "orange", "red"]

    plt.figure(figsize=(6,4))
    bars = plt.bar(labels, values, color=colors)

    plt.title("Sentiment Analysis Dashboard")
    plt.xlabel("Sentiment Type")
    plt.ylabel("Number of Reviews")

    # VALUES ON TOP
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x()+bar.get_width()/2, height+1,
                 str(height), ha='center', fontweight='bold')

    plt.tight_layout()
    plt.show()


# ---------------------------
# FETCH DATA (NESTED QUERY)
# ---------------------------
def fetch_data():
    sentiment = sentiment_var.get()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    query = """
    SELECT u.name, p.product_name, r.review_text, r.rating, s.sentiment_type
    FROM user_review r
    JOIN app_user u ON r.user_id = u.user_id
    JOIN product_info p ON r.product_id = p.product_id
    JOIN review_sentiment s ON r.review_id = s.review_id
    WHERE r.review_id IN (
        SELECT review_id 
        FROM review_sentiment 
        WHERE LOWER(sentiment_type) = ?
    )
    """

    cursor.execute(query, (sentiment.lower(),))
    rows = cursor.fetchall()
    conn.close()

    for row in tree.get_children():
        tree.delete(row)

    for row in rows:
        tree.insert("", tk.END, values=row)


# ---------------------------
# GUI (PROFESSIONAL)
# ---------------------------
setup_database()

root = tk.Tk()
root.title("Online Review Analytics System")
root.geometry("900x500")
root.configure(bg="#f5f7fa")

title = tk.Label(root, text="Review Sentiment Dashboard",
                 font=("Arial", 20, "bold"),
                 bg="#f5f7fa", fg="#333")
title.pack(pady=15)

frame = tk.Frame(root, bg="#f5f7fa")
frame.pack(pady=10)

sentiment_var = tk.StringVar()

ttk.Label(frame, text="Select Sentiment:",
          font=("Arial", 12)).grid(row=0, column=0, padx=10)

dropdown = ttk.Combobox(frame, textvariable=sentiment_var, state="readonly")
dropdown["values"] = ("Positive", "Negative", "Neutral")
dropdown.grid(row=0, column=1, padx=10)

btn_frame = tk.Frame(root, bg="#f5f7fa")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Search",
          bg="#4CAF50", fg="white",
          font=("Arial", 11, "bold"),
          command=fetch_data).grid(row=0, column=0, padx=10)

tk.Button(btn_frame, text="Analytics Graph",
          bg="#2196F3", fg="white",
          font=("Arial", 11, "bold"),
          command=show_analytics).grid(row=0, column=1, padx=10)

columns = ("User", "Product", "Review", "Rating", "Sentiment")
tree = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=150)

tree.pack(fill="both", expand=True, padx=20, pady=10)

root.mainloop()