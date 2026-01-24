# 📚 Library Management System (CMPE 351 Project)

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red)
![SQLite](https://img.shields.io/badge/Database-SQLite-green)

A comprehensive **Library & Book Lending System** developed as part of the CMPE 351 course. This application demonstrates full-stack capabilities using **Python** for logic, **Streamlit** for the frontend, and **SQLite** for relational database management.

It is designed to handle core library operations efficiently, including book inventory management, member registration, and tracking book loans using relational database principles.

## 🚀 Features

### 📖 Book Management (CRUD)
* **View Inventory:** Browse the complete collection of books with joined data (Author & Genre names).
* **Add Books:** Register new books into the system with dynamic author and genre selection.
* **Update Details:** Edit existing book information seamlessly.
* **Delete:** Remove outdated or lost books from the inventory.

### 👥 Member Management
* **Registration:** Register new library members.
* **Validation:** Prevents duplicate registrations with unique email constraints.
* **Tracking:** View a complete list of active members and their join dates.

### 🔄 Loan System
* **Issue Loans:** Assign books to members instantly.
* **Active Loans Report:** Utilizes complex **SQL JOINs** to display detailed loan data (Who borrowed what and when).
* **Real-time Updates:** Database reflects changes immediately upon transaction.

## 🛠️ Database Design
The system uses a normalized **Relational Database** schema with 5 main tables:
1.  **Books:** Stores book metadata (`title`, `year`, foreign keys).
2.  **Authors:** Stores unique author names.
3.  **Genres:** Stores book categories.
4.  **Members:** Stores user details (`name`, `email`).
5.  **Loans:** Transaction table linking `Books` and `Members`.

## 📦 Installation & Setup

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/yourusername/library-management-system.git](https://github.com/yourusername/library-management-system.git)
    cd library-management-system
    ```

2.  **Install dependencies**
    Make sure you have Python installed. Then run:
    ```bash
    pip install streamlit pandas
    ```

3.  **Run the Application**
    ```bash
    streamlit run app.py
    ```
    *The application will automatically generate the `library.db` database file with sample data upon the first launch.*

## 💻 Usage

1.  Open your browser (usually at `http://localhost:8501`).
2.  Use the **Sidebar Menu** to navigate:
    * **Home:** System Overview.
    * **Manage Books:** Add, Edit, or Delete books.
    * **Manage Members:** Register new users.
    * **Loan Status:** Issue books and view active rentals.

## 📝 License
This project is open-source and available under the [MIT License](LICENSE).
