import tkinter as tk
from tkinter import ttk
import sqlite3
import random

# ---------------------------
# DATABASE SETUP
# ---------------------------
def setup_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # ---------------------------
    # TABLES + CONSTRAINTS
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
    # REAL TRIGGER
    # ---------------------------
    cursor.execute("""
    CREATE TRIGGER IF NOT EXISTS auto_sentiment
    AFTER INSERT ON user_review
    FOR EACH ROW
    BEGIN
        INSERT INTO review_sentiment (sentiment_id, review_id, sentiment_type, sentiment_score)
        VALUES (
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
    # VIEW (acts like stored procedure output)
    # ---------------------------
    cursor.execute("""
    CREATE VIEW IF NOT EXISTS review_details AS
    SELECT u.name, p.product_name, r.review_text, r.rating
    FROM user_review r
    JOIN app_user u ON r.user_id = u.user_id
    JOIN product_info p ON r.product_id = p.product_id
    """)

    # ---------------------------
    # INSERT DATA (ONLY ONCE)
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

        # CATEGORIES
        cursor.executemany("INSERT INTO product_category VALUES (?,?)", [
            (1,'Electronics'),
            (2,'Clothing'),
            (3,'Home Appliances'),
            (4,'Books')
        ])

        # PRODUCTS
        cursor.executemany("INSERT INTO product_info VALUES (?,?,?)", [
            (1,'Mobile Phone',1),
            (2,'Laptop',1),
            (3,'Headphones',1),
            (4,'T-Shirt',2),
            (5,'Jeans',2),
            (6,'Microwave',3),
            (7,'Novel Book',4)
        ])

        # REVIEW MAP
        review_map = {
            5: ["Excellent","Perfect"],
            4: ["Very Good","Good"],
            3: ["Average","Moderate"],
            2: ["Bad","Poor"],
            1: ["Worst","Terrible"]
        }

        # REVIEWS
        for i in range(1, 101):
            rating = random.randint(1,5)
            review_text = random.choice(review_map[rating])

            cursor.execute("""
            INSERT INTO user_review VALUES (?,?,?,?,?,DATE('now'))
            """, (i, i, random.randint(1,7), review_text, rating))

    conn.commit()
    conn.close()


# ---------------------------
# IMPROVED PROCEDURE (DB STYLE)
# ---------------------------
def get_reviews_by_product(product_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Uses VIEW (like stored procedure logic)
    cursor.execute("""
    SELECT name, product_name, review_text, rating
    FROM review_details
    WHERE product_name = (
        SELECT product_name 
        FROM product_info 
        WHERE product_id = ?
    )
    """, (product_id,))

    result = cursor.fetchall()
    conn.close()
    return result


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

    for row in tree.get_children():
        tree.delete(row)

    for row in rows:
        tree.insert("", tk.END, values=row)

    conn.close()


# ---------------------------
# GUI
# ---------------------------
setup_database()

root = tk.Tk()
root.title("Review Search")

sentiment_var = tk.StringVar()

ttk.Label(root, text="Select Sentiment").pack(pady=10)

dropdown = ttk.Combobox(root, textvariable=sentiment_var, state="readonly")
dropdown["values"] = ("Positive", "Negative", "Neutral")
dropdown.pack()

ttk.Button(root, text="Search", command=fetch_data).pack(pady=10)

columns = ("User", "Product", "Review", "Rating", "Sentiment")
tree = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)

tree.pack(fill="both", expand=True)

root.mainloop()
SELECT 
    p.product_name,
    s.sentiment_type,
    COUNT(*) AS total_reviews,
    AVG(r.rating) AS avg_rating
FROM user_review r
JOIN product_info p ON r.product_id = p.product_id
JOIN review_sentiment s ON r.review_id = s.review_id
GROUP BY p.product_name, s.sentiment_type
ORDER BY avg_rating DESC;