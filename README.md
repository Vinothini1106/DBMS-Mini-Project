# Online Review and Sentiment Metadata Database

## Project Overview

The **Online Review and Sentiment Metadata Database** is a database management system designed to store, manage, and analyze online product reviews.

The system organizes user reviews, product details, ratings, and sentiment information using a structured relational database. It automatically classifies reviews into Positive, Negative, and Neutral sentiments based on rating values.

## Objectives

- Design a normalized relational database.
- Store and manage user reviews and product information.
- Maintain data integrity using primary keys, foreign keys, and constraints.
- Automate sentiment classification based on ratings.
- Retrieve and analyze review information efficiently.
- Provide a user-friendly graphical interface.

## Technologies Used

- **Programming Language:** Python
- **Database:** SQLite
- **GUI:** Tkinter
- **Data Visualization:** Matplotlib
- **Query Language:** SQL

## Database Design

The project consists of five main tables:

| Table | Description |
|---|---|
| User | Stores user details |
| Category | Stores product categories |
| Product | Stores product information |
| Review | Stores user reviews and ratings |
| Sentiment | Stores sentiment type and score |

The database follows normalization principles from 1NF to 5NF to reduce redundancy and maintain data consistency.

## Key Features

- Add and manage product reviews.
- Store user and product information.
- Classify reviews into Positive, Negative, and Neutral sentiments.
- Search and filter reviews based on sentiment.
- Display review details in a graphical dashboard.
- Visualize sentiment distribution using bar charts.
- Execute SQL queries, joins, and subqueries.

## Application Screenshots
### Project Output – Dashboard and Analytics Graph

![Project Dashboard and Analytics Graph](project-output.png)
The application provides a Review Sentiment Dashboard with sentiment filtering and an Analytics Graph for visualizing review distributions.

## Dataset

The project was tested with:

- 100 Users
- 7 Products
- 4 Categories
- 100 Reviews
- 100 Sentiment Records

### Sentiment Distribution

- Positive: 44
- Neutral: 16
- Negative: 40

## Project Structure

```text
mini_dbms/
│
├── app.py
├── database.db
├── database.sql
└── .gitignore
```

## How to Run the Project

1. Install Python on your system.
2. Clone this repository:

```bash
git clone https://github.com/Vinothini1106/DBMS-Mini-Project.git
```

3. Navigate to the project directory:

```bash
cd DBMS-Mini-Project
```

4. Install the required library:

```bash
python -m pip install matplotlib
```

5. Run the application:

```bash
python app.py
```

## Future Enhancements

-
