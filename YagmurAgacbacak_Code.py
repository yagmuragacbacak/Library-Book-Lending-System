import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# --- 1. Database Construction  ---
def get_db_connection():
    conn = sqlite3.connect('library.db')
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db_connection()
    c = conn.cursor()
    
    # 1. Authors Table 
    c.execute('''
        CREATE TABLE IF NOT EXISTS authors (
            author_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    ''')

    # 2. Genres Table 
    c.execute('''
        CREATE TABLE IF NOT EXISTS genres (
            genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    ''')

    # 3. Books Table 
    c.execute('''
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author_id INTEGER,
            genre_id INTEGER,
            published_year INTEGER,
            FOREIGN KEY (author_id) REFERENCES authors (author_id),
            FOREIGN KEY (genre_id) REFERENCES genres (genre_id)
        )
    ''')
    
    # 4. Members Table 
    c.execute('''
        CREATE TABLE IF NOT EXISTS members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            join_date DATE
        )
    ''')
    
    # 5. Loans Table 
    c.execute('''
        CREATE TABLE IF NOT EXISTS loans (
            loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER,
            member_id INTEGER,
            loan_date DATE,
            FOREIGN KEY (book_id) REFERENCES books (book_id),
            FOREIGN KEY (member_id) REFERENCES members (member_id)
        )
    ''')
    conn.commit()
    conn.close()

# --- Sample Records  ---
def insert_sample_data():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Insert Authors 
    c.execute('SELECT count(*) FROM authors')
    if c.fetchone()[0] == 0:
        authors_data = [('Jane Austen',), ('George Orwell',), ('J.K. Rowling',), ('Suzanne Collins',), ('Fyodor Dostoevsky',)]
        c.executemany('INSERT INTO authors (name) VALUES (?)', authors_data)

    # Insert Genres 
    c.execute('SELECT count(*) FROM genres')
    if c.fetchone()[0] == 0:
        genres_data = [('Classic',), ('Dystopian',), ('Fantasy',), ('Psychological Fiction',), ('Sci-Fi',)]
        c.executemany('INSERT INTO genres (name) VALUES (?)', genres_data)

    # Insert Books 
    c.execute('SELECT count(*) FROM books')
    if c.fetchone()[0] == 0:
        # IDs 
        books_data = [
            ('Pride and Prejudice', 1, 1, 1813),          # Jane Austen, Classic
            ('1984', 2, 2, 1949),                         # George Orwell, Dystopian
            ('Harry Potter', 3, 3, 1999),                 # J.K. Rowling, Fantasy
            ('The Hunger Games', 4, 3, 2008),             # Suzanne Collins, Fantasy
            ('Crime and Punishment', 5, 4, 1866)          # Dostoevsky, Psych
        ]
        c.executemany('INSERT INTO books (title, author_id, genre_id, published_year) VALUES (?,?,?,?)', books_data)
        
    # Members Data
    c.execute('SELECT count(*) FROM members')
    if c.fetchone()[0] == 0:
        members_data = [
            ('Alperen Kuşak', 'alperen@example.com', '2023-01-15'),
            ('Yağmur Deniz', 'yagmur@example.com', '2023-02-20'),
            ('Kaan Baki', 'kaan@example.com', '2023-03-10'),
            ('Duygu Kaya', 'duygu@example.com', '2023-04-05'),
            ('Mustafa Ak', 'mustafa@example.com', '2023-05-12')
        ]
        c.executemany('INSERT INTO members (name, email, join_date) VALUES (?,?,?)', members_data)

    # Loan Data 
    c.execute('SELECT count(*) FROM loans')
    if c.fetchone()[0] == 0:
        loans_data = [(1, 1, '2023-10-01'), (2, 3, '2023-10-05'), (3, 2, '2023-10-10')]
        c.executemany('INSERT INTO loans (book_id, member_id, loan_date) VALUES (?,?,?)', loans_data)
        
    conn.commit()
    conn.close()

# Start App
create_tables()
insert_sample_data()

# --- 2. STREAMLIT Application ---

st.set_page_config(page_title="Library Management System", layout="wide")
st.title("Library & Book Lending System")
st.markdown("CMPE 351 Project")

menu = ["Home", "Manage Books", "Manage Members", "Loan Status"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Home":
    st.subheader("Welcome to the Library System")
    st.info("System operates with 5 Tables: Books, Members, Loans, Authors, and Genres.")

elif choice == "Manage Books":
    st.subheader("Book Management")
    tab1, tab2, tab3, tab4 = st.tabs(["View All Books", "Add Book", "Update Book", "Delete Book"])
    
    conn = get_db_connection()
    
    # 1. READ
    with tab1:
        st.write("Current Inventory (Joined Data):")
        sql = """
            SELECT b.book_id, b.title, a.name as Author, g.name as Genre, b.published_year 
            FROM books b
            JOIN authors a ON b.author_id = a.author_id
            JOIN genres g ON b.genre_id = g.genre_id
        """
        df = pd.read_sql_query(sql, conn)
        st.dataframe(df)
        
    # Helper to get author and genre mappings
    authors_df = pd.read_sql_query("SELECT * FROM authors", conn)
    genres_df = pd.read_sql_query("SELECT * FROM genres", conn)
    
    author_dict = {row['name']: row['author_id'] for i, row in authors_df.iterrows()}
    genre_dict = {row['name']: row['genre_id'] for i, row in genres_df.iterrows()}
    
    # 2. CREATE 
    with tab2:
        st.write("Add a New Book")
        with st.form("add_book_form"):
            new_title = st.text_input("Book Title")
            # User picks Name, we store ID
            sel_author = st.selectbox("Author", list(author_dict.keys()))
            sel_genre = st.selectbox("Genre", list(genre_dict.keys()))
            new_year = st.number_input("Year", min_value=1000, max_value=2025, step=1)
            
            submitted = st.form_submit_button("Add Book")
            
            if submitted:
                c = conn.cursor()
                c.execute("INSERT INTO books (title, author_id, genre_id, published_year) VALUES (?,?,?,?)", 
                          (new_title, author_dict[sel_author], genre_dict[sel_genre], new_year))
                conn.commit()
                st.success(f"'{new_title}' added successfully!")
                st.rerun()

    # 3. UPDATE 
    with tab3:
        st.write("Update Book Details")
        book_list = pd.read_sql_query("SELECT book_id, title FROM books", conn)
        book_options = {f"{row['book_id']} - {row['title']}": row['book_id'] for index, row in book_list.iterrows()}
        
        selected_book_label = st.selectbox("Select Book to Update", list(book_options.keys()))
        selected_book_id = book_options[selected_book_label]
        
        if selected_book_id:
            curr_book = conn.execute("SELECT * FROM books WHERE book_id=?", (selected_book_id,)).fetchone()
            
            # Find author/genre name from ID to set default index
            curr_auth_name = next((k for k, v in author_dict.items() if v == curr_book['author_id']), list(author_dict.keys())[0])
            curr_genre_name = next((k for k, v in genre_dict.items() if v == curr_book['genre_id']), list(genre_dict.keys())[0])

            with st.form("update_book_form"):
                up_title = st.text_input("New Title", value=curr_book['title'])
                up_author = st.selectbox("New Author", list(author_dict.keys()), index=list(author_dict.keys()).index(curr_auth_name))
                up_genre = st.selectbox("New Genre", list(genre_dict.keys()), index=list(genre_dict.keys()).index(curr_genre_name))
                up_submitted = st.form_submit_button("Update Book")
                
                if up_submitted:
                    c = conn.cursor()
                    c.execute("UPDATE books SET title=?, author_id=?, genre_id=? WHERE book_id=?", 
                              (up_title, author_dict[up_author], genre_dict[up_genre], selected_book_id))
                    conn.commit()
                    st.success("Book updated successfully!")
                    st.rerun()

    # 4. DELETE 
    with tab4:
        st.write("Delete a Book")
        del_book_label = st.selectbox("Select Book to Delete", list(book_options.keys()), key="del_select")
        del_book_id = book_options[del_book_label]
        
        if st.button("Delete Book"):
            c = conn.cursor()
            c.execute("DELETE FROM books WHERE book_id=?", (del_book_id,))
            conn.commit()
            st.warning(f"Book with ID {del_book_id} deleted.")
            st.rerun()
            
    conn.close()

elif choice == "Manage Members":
    st.subheader("Member Management")
    conn = get_db_connection()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write("Member List")
        members_df = pd.read_sql_query("SELECT * FROM members", conn)
        st.dataframe(members_df)
        
    with col2:
        st.write("Add Member")
        with st.form("add_member"):
            m_name = st.text_input("Name")
            m_email = st.text_input("Email")
            m_submit = st.form_submit_button("Register")
            
            if m_submit:
                try:
                    c = conn.cursor()
                    c.execute("INSERT INTO members (name, email, join_date) VALUES (?,?,?)", 
                              (m_name, m_email, date.today()))
                    conn.commit()
                    st.success("Member added!")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Error: Email already exists!")
    conn.close()

elif choice == "Loan Status":
    st.subheader("Active Loans Report (Complex JOIN)")
    st.markdown("Combines data from **Loans, Books, Members, and Authors** tables.")
    
    conn = get_db_connection()
    
    # --- COMPLEX JOIN ---
    sql_query = """
    SELECT 
        loans.loan_id,
        members.name AS Member_Name,
        books.title AS Book_Title,
        authors.name AS Author_Name,
        loans.loan_date
    FROM loans
    JOIN members ON loans.member_id = members.member_id
    JOIN books ON loans.book_id = books.book_id
    JOIN authors ON books.author_id = authors.author_id
    ORDER BY loans.loan_date DESC
    """
    
    with st.expander("Show SQL Query"):
        st.code(sql_query, language='sql')
    
    try:
        df_loans = pd.read_sql_query(sql_query, conn)
        if not df_loans.empty:
            st.dataframe(df_loans, use_container_width=True)
        else:
            st.info("No active loans found.")
    except Exception as e:
        st.error(f"Error executing query: {e}")
        
    st.divider()
    st.subheader("Issue a New Loan")
    
    books = pd.read_sql_query("SELECT book_id, title FROM books", conn)
    members = pd.read_sql_query("SELECT member_id, name FROM members", conn)
    
    book_choice = {f"{row['title']}": row['book_id'] for i, row in books.iterrows()}
    member_choice = {f"{row['name']}": row['member_id'] for i, row in members.iterrows()}
    
    c1, c2 = st.columns(2)
    selected_book_title = c1.selectbox("Choose Book", list(book_choice.keys()))
    selected_member_name = c2.selectbox("Choose Member", list(member_choice.keys()))
    
    if st.button("Loan Book"):
        b_id = book_choice[selected_book_title]
        m_id = member_choice[selected_member_name]
        
        c = conn.cursor()
        c.execute("INSERT INTO loans (book_id, member_id, loan_date) VALUES (?,?,?)", (b_id, m_id, date.today()))
        conn.commit()
        st.success(f"Book issued to {selected_member_name}!")
        st.rerun()

    conn.close()
