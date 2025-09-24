import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import random
from datetime import datetime
import json


class ExamManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Exam Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')

        # Initialize database
        self.init_database()

        # Current user variables
        self.current_user = None
        self.user_role = None
        self.current_exam_id = None
        self.current_questions = []
        self.user_answers = {}
        self.question_index = 0

        # Create login interface
        self.create_login_interface()

    def init_database(self):
        """Initialize SQLite database with required tables"""
        self.conn = sqlite3.connect('exam_system.db')
        self.cursor = self.conn.cursor()

        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Subjects table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        ''')

        # Questions table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                difficulty TEXT DEFAULT 'Medium',
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects (id),
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        ''')

        # Exams table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                subject_id INTEGER NOT NULL,
                duration INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                passing_marks INTEGER NOT NULL,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects (id),
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        ''')

        # Exam results table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exam_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER NOT NULL,
                student_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                percentage REAL NOT NULL,
                status TEXT NOT NULL,
                answers TEXT,
                start_time TIMESTAMP,
                end_time TIMESTAMP,
                FOREIGN KEY (exam_id) REFERENCES exams (id),
                FOREIGN KEY (student_id) REFERENCES users (id)
            )
        ''')

        # Create default admin user
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE role='admin'")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute('''
                INSERT INTO users (username, password, role, full_name)
                VALUES ('admin', 'admin123', 'admin', 'System Administrator')
            ''')

        self.conn.commit()

    def create_login_interface(self):
        """Create login interface"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        # Main login frame
        login_frame = tk.Frame(self.root, bg='white', padx=40, pady=40)
        login_frame.place(relx=0.5, rely=0.5, anchor='center')

        # Title
        title_label = tk.Label(login_frame, text="Exam Management System",
                               font=('Arial', 24, 'bold'), bg='white', fg='#2c3e50')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 30))

        # Username
        tk.Label(login_frame, text="Username:", font=('Arial', 12), bg='white').grid(row=1, column=0, sticky='e',
                                                                                     padx=(0, 10), pady=10)
        self.username_entry = tk.Entry(login_frame, font=('Arial', 12), width=20)
        self.username_entry.grid(row=1, column=1, pady=10)

        # Password
        tk.Label(login_frame, text="Password:", font=('Arial', 12), bg='white').grid(row=2, column=0, sticky='e',
                                                                                     padx=(0, 10), pady=10)
        self.password_entry = tk.Entry(login_frame, font=('Arial', 12), width=20, show='*')
        self.password_entry.grid(row=2, column=1, pady=10)

        # Role selection
        tk.Label(login_frame, text="Role:", font=('Arial', 12), bg='white').grid(row=3, column=0, sticky='e',
                                                                                 padx=(0, 10), pady=10)
        self.role_var = tk.StringVar(value='student')
        role_frame = tk.Frame(login_frame, bg='white')
        role_frame.grid(row=3, column=1, pady=10)
        tk.Radiobutton(role_frame, text="Admin", variable=self.role_var, value='admin', bg='white').pack(side='left')
        tk.Radiobutton(role_frame, text="Teacher", variable=self.role_var, value='teacher', bg='white').pack(
            side='left')
        tk.Radiobutton(role_frame, text="Student", variable=self.role_var, value='student', bg='white').pack(
            side='left')

        # Buttons
        button_frame = tk.Frame(login_frame, bg='white')
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)

        login_btn = tk.Button(button_frame, text="Login", command=self.login,
                              bg='#3498db', fg='white', font=('Arial', 12, 'bold'), padx=20, pady=5)
        login_btn.pack(side='left', padx=5)

        register_btn = tk.Button(button_frame, text="Register", command=self.show_register,
                                 bg='#2ecc71', fg='white', font=('Arial', 12, 'bold'), padx=20, pady=5)
        register_btn.pack(side='left', padx=5)

        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.login())

    def show_register(self):
        """Show registration dialog"""
        reg_window = tk.Toplevel(self.root)
        reg_window.title("User Registration")
        reg_window.geometry("400x300")
        reg_window.configure(bg='white')
        reg_window.transient(self.root)
        reg_window.grab_set()

        # Registration form
        tk.Label(reg_window, text="User Registration", font=('Arial', 16, 'bold'), bg='white').pack(pady=10)

        # Full name
        tk.Label(reg_window, text="Full Name:", bg='white').pack()
        name_entry = tk.Entry(reg_window, width=30)
        name_entry.pack(pady=5)

        # Username
        tk.Label(reg_window, text="Username:", bg='white').pack()
        username_entry = tk.Entry(reg_window, width=30)
        username_entry.pack(pady=5)

        # Password
        tk.Label(reg_window, text="Password:", bg='white').pack()
        password_entry = tk.Entry(reg_window, width=30, show='*')
        password_entry.pack(pady=5)

        # Role
        tk.Label(reg_window, text="Role:", bg='white').pack()
        role_var = tk.StringVar(value='student')
        role_frame = tk.Frame(reg_window, bg='white')
        role_frame.pack(pady=5)
        tk.Radiobutton(role_frame, text="Teacher", variable=role_var, value='teacher', bg='white').pack(side='left')
        tk.Radiobutton(role_frame, text="Student", variable=role_var, value='student', bg='white').pack(side='left')

        def register_user():
            name = name_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            role = role_var.get()

            if not all([name, username, password]):
                messagebox.showerror("Error", "All fields are required!")
                return

            try:
                self.cursor.execute('''
                    INSERT INTO users (username, password, role, full_name)
                    VALUES (?, ?, ?, ?)
                ''', (username, password, role, name))
                self.conn.commit()
                messagebox.showinfo("Success", "User registered successfully!")
                reg_window.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username already exists!")

        tk.Button(reg_window, text="Register", command=register_user,
                  bg='#2ecc71', fg='white', padx=20, pady=5).pack(pady=20)

    def login(self):
        """Handle user login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_var.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password!")
            return

        self.cursor.execute('''
            SELECT id, username, role, full_name FROM users 
            WHERE username=? AND password=? AND role=?
        ''', (username, password, role))

        user = self.cursor.fetchone()
        if user:
            self.current_user = user[0]
            self.user_role = user[2]
            messagebox.showinfo("Success", f"Welcome {user[3]}!")
            self.create_main_interface()
        else:
            messagebox.showerror("Error", "Invalid credentials!")

    def create_main_interface(self):
        """Create main application interface based on user role"""
        # Clear login interface
        for widget in self.root.winfo_children():
            widget.destroy()

        # Create menu bar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Logout", command=self.logout)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        if self.user_role == 'admin':
            self.create_admin_interface()
        elif self.user_role == 'teacher':
            self.create_teacher_interface()
        else:  # student
            self.create_student_interface()

    def create_admin_interface(self):
        """Create admin interface with all management features"""
        # Dashboard tab
        dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_frame, text="Dashboard")
        self.create_dashboard(dashboard_frame)

        # User management tab
        users_frame = ttk.Frame(self.notebook)
        self.notebook.add(users_frame, text="Manage Users")
        self.create_user_management(users_frame)

        # Subject management tab
        subjects_frame = ttk.Frame(self.notebook)
        self.notebook.add(subjects_frame, text="Manage Subjects")
        self.create_subject_management(subjects_frame)

        # Question bank tab
        questions_frame = ttk.Frame(self.notebook)
        self.notebook.add(questions_frame, text="Question Bank")
        self.create_question_management(questions_frame)

        # Exam management tab
        exams_frame = ttk.Frame(self.notebook)
        self.notebook.add(exams_frame, text="Manage Exams")
        self.create_exam_management(exams_frame)

        # Results tab
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="View Results")
        self.create_results_view(results_frame)

    def create_teacher_interface(self):
        """Create teacher interface"""
        # Subject management tab
        subjects_frame = ttk.Frame(self.notebook)
        self.notebook.add(subjects_frame, text="My Subjects")
        self.create_subject_management(subjects_frame)

        # Question bank tab
        questions_frame = ttk.Frame(self.notebook)
        self.notebook.add(questions_frame, text="Question Bank")
        self.create_question_management(questions_frame)

        # Exam management tab
        exams_frame = ttk.Frame(self.notebook)
        self.notebook.add(exams_frame, text="My Exams")
        self.create_exam_management(exams_frame)

        # Results tab
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="Student Results")
        self.create_results_view(results_frame)

    def create_student_interface(self):
        """Create student interface"""
        # Available exams tab
        exams_frame = ttk.Frame(self.notebook)
        self.notebook.add(exams_frame, text="Available Exams")
        self.create_student_exams(exams_frame)

        # My results tab
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="My Results")
        self.create_student_results(results_frame)

    def create_dashboard(self, parent):
        """Create admin dashboard with statistics"""
        tk.Label(parent, text="System Dashboard", font=('Arial', 16, 'bold')).pack(pady=10)

        stats_frame = tk.Frame(parent)
        stats_frame.pack(fill='x', padx=20, pady=10)

        # Get statistics
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE role='student'")
        students_count = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM users WHERE role='teacher'")
        teachers_count = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM subjects")
        subjects_count = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM questions")
        questions_count = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM exams")
        exams_count = self.cursor.fetchone()[0]

        # Display statistics
        stats = [
            ("Total Students", students_count),
            ("Total Teachers", teachers_count),
            ("Total Subjects", subjects_count),
            ("Total Questions", questions_count),
            ("Total Exams", exams_count)
        ]

        for i, (label, count) in enumerate(stats):
            stat_frame = tk.Frame(stats_frame, bg='lightblue', relief='raised', bd=2)
            stat_frame.grid(row=i // 3, column=i % 3, padx=10, pady=10, sticky='ew')
            tk.Label(stat_frame, text=label, font=('Arial', 12, 'bold'), bg='lightblue').pack()
            tk.Label(stat_frame, text=str(count), font=('Arial', 20, 'bold'), bg='lightblue').pack()

    def create_user_management(self, parent):
        """Create user management interface"""
        tk.Label(parent, text="User Management", font=('Arial', 16, 'bold')).pack(pady=10)

        # User list
        columns = ('ID', 'Username', 'Role', 'Full Name', 'Created At')
        self.users_tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)

        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=150)

        self.users_tree.pack(fill='both', expand=True, padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Refresh", command=self.refresh_users).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Delete User", command=self.delete_user).pack(side='left', padx=5)

        self.refresh_users()

    def refresh_users(self):
        """Refresh users list"""
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)

        self.cursor.execute("SELECT id, username, role, full_name, created_at FROM users ORDER BY created_at DESC")
        for user in self.cursor.fetchall():
            self.users_tree.insert('', 'end', values=user)

    def delete_user(self):
        """Delete selected user"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a user to delete!")
            return

        item = self.users_tree.item(selected[0])
        user_id = item['values'][0]
        username = item['values'][1]

        if messagebox.askyesno("Confirm", f"Delete user '{username}'?"):
            self.cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
            self.conn.commit()
            self.refresh_users()
            messagebox.showinfo("Success", "User deleted successfully!")

    def create_subject_management(self, parent):
        """Create subject management interface"""
        tk.Label(parent, text="Subject Management", font=('Arial', 16, 'bold')).pack(pady=10)

        # Add subject form
        form_frame = tk.Frame(parent)
        form_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(form_frame, text="Subject Name:").grid(row=0, column=0, sticky='w')
        self.subject_name_entry = tk.Entry(form_frame, width=30)
        self.subject_name_entry.grid(row=0, column=1, padx=5)

        tk.Label(form_frame, text="Description:").grid(row=0, column=2, sticky='w')
        self.subject_desc_entry = tk.Entry(form_frame, width=40)
        self.subject_desc_entry.grid(row=0, column=3, padx=5)

        tk.Button(form_frame, text="Add Subject", command=self.add_subject).grid(row=0, column=4, padx=5)

        # Subjects list
        columns = ('ID', 'Name', 'Description', 'Created By', 'Created At')
        self.subjects_tree = ttk.Treeview(parent, columns=columns, show='headings', height=12)

        for col in columns:
            self.subjects_tree.heading(col, text=col)
            self.subjects_tree.column(col, width=150)

        self.subjects_tree.pack(fill='both', expand=True, padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Refresh", command=self.refresh_subjects).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Delete Subject", command=self.delete_subject).pack(side='left', padx=5)

        self.refresh_subjects()

    def add_subject(self):
        """Add new subject"""
        name = self.subject_name_entry.get().strip()
        description = self.subject_desc_entry.get().strip()

        if not name:
            messagebox.showerror("Error", "Subject name is required!")
            return

        try:
            self.cursor.execute('''
                INSERT INTO subjects (name, description, created_by)
                VALUES (?, ?, ?)
            ''', (name, description, self.current_user))
            self.conn.commit()
            self.subject_name_entry.delete(0, 'end')
            self.subject_desc_entry.delete(0, 'end')
            self.refresh_subjects()
            messagebox.showinfo("Success", "Subject added successfully!")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Subject already exists!")

    def refresh_subjects(self):
        """Refresh subjects list"""
        for item in self.subjects_tree.get_children():
            self.subjects_tree.delete(item)

        query = '''
            SELECT s.id, s.name, s.description, u.full_name, s.created_at
            FROM subjects s
            LEFT JOIN users u ON s.created_by = u.id
            ORDER BY s.created_at DESC
        '''
        self.cursor.execute(query)
        for subject in self.cursor.fetchall():
            self.subjects_tree.insert('', 'end', values=subject)

    def delete_subject(self):
        """Delete selected subject"""
        selected = self.subjects_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a subject to delete!")
            return

        item = self.subjects_tree.item(selected[0])
        subject_id = item['values'][0]
        subject_name = item['values'][1]

        if messagebox.askyesno("Confirm", f"Delete subject '{subject_name}'?"):
            self.cursor.execute("DELETE FROM subjects WHERE id=?", (subject_id,))
            self.conn.commit()
            self.refresh_subjects()
            messagebox.showinfo("Success", "Subject deleted successfully!")

    def create_question_management(self, parent):
        """Create question management interface"""
        tk.Label(parent, text="Question Bank Management", font=('Arial', 16, 'bold')).pack(pady=10)

        # Add question form
        form_frame = tk.LabelFrame(parent, text="Add New Question", padx=10, pady=10)
        form_frame.pack(fill='x', padx=20, pady=10)

        # Subject selection
        tk.Label(form_frame, text="Subject:").grid(row=0, column=0, sticky='w')
        self.subject_var = tk.StringVar()
        self.subject_combo = ttk.Combobox(form_frame, textvariable=self.subject_var, width=30)
        self.subject_combo.grid(row=0, column=1, padx=5, columnspan=2, sticky='w')
        self.load_subjects_combo()

        # Question text
        tk.Label(form_frame, text="Question:").grid(row=1, column=0, sticky='nw')
        self.question_text = tk.Text(form_frame, width=60, height=3)
        self.question_text.grid(row=1, column=1, padx=5, columnspan=3, sticky='w')

        # Options
        tk.Label(form_frame, text="Option A:").grid(row=2, column=0, sticky='w')
        self.option_a_entry = tk.Entry(form_frame, width=40)
        self.option_a_entry.grid(row=2, column=1, padx=5, columnspan=2, sticky='w')

        tk.Label(form_frame, text="Option B:").grid(row=3, column=0, sticky='w')
        self.option_b_entry = tk.Entry(form_frame, width=40)
        self.option_b_entry.grid(row=3, column=1, padx=5, columnspan=2, sticky='w')

        tk.Label(form_frame, text="Option C:").grid(row=4, column=0, sticky='w')
        self.option_c_entry = tk.Entry(form_frame, width=40)
        self.option_c_entry.grid(row=4, column=1, padx=5, columnspan=2, sticky='w')

        tk.Label(form_frame, text="Option D:").grid(row=5, column=0, sticky='w')
        self.option_d_entry = tk.Entry(form_frame, width=40)
        self.option_d_entry.grid(row=5, column=1, padx=5, columnspan=2, sticky='w')

        # Correct answer
        tk.Label(form_frame, text="Correct Answer:").grid(row=6, column=0, sticky='w')
        self.correct_var = tk.StringVar(value='A')
        correct_frame = tk.Frame(form_frame)
        correct_frame.grid(row=6, column=1, sticky='w')
        for option in ['A', 'B', 'C', 'D']:
            tk.Radiobutton(correct_frame, text=option, variable=self.correct_var, value=option).pack(side='left')

        # Difficulty
        tk.Label(form_frame, text="Difficulty:").grid(row=7, column=0, sticky='w')
        self.difficulty_var = tk.StringVar(value='Medium')
        difficulty_combo = ttk.Combobox(form_frame, textvariable=self.difficulty_var,
                                        values=['Easy', 'Medium', 'Hard'], width=15)
        difficulty_combo.grid(row=7, column=1, sticky='w')

        tk.Button(form_frame, text="Add Question", command=self.add_question).grid(row=8, column=1, pady=10)

        # Questions list
        columns = ('ID', 'Subject', 'Question', 'Difficulty', 'Created By')
        self.questions_tree = ttk.Treeview(parent, columns=columns, show='headings', height=10)

        for col in columns:
            self.questions_tree.heading(col, text=col)
            if col == 'Question':
                self.questions_tree.column(col, width=300)
            else:
                self.questions_tree.column(col, width=100)

        self.questions_tree.pack(fill='both', expand=True, padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Refresh", command=self.refresh_questions).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Delete Question", command=self.delete_question).pack(side='left', padx=5)
        tk.Button(btn_frame, text="View Details", command=self.view_question_details).pack(side='left', padx=5)

        self.refresh_questions()

    def load_subjects_combo(self):
        """Load subjects into combobox"""
        self.cursor.execute("SELECT name FROM subjects ORDER BY name")
        subjects = [row[0] for row in self.cursor.fetchall()]
        self.subject_combo['values'] = subjects

    def add_question(self):
        """Add new question"""
        subject_name = self.subject_var.get()
        question_text = self.question_text.get('1.0', 'end-1c').strip()
        option_a = self.option_a_entry.get().strip()
        option_b = self.option_b_entry.get().strip()
        option_c = self.option_c_entry.get().strip()
        option_d = self.option_d_entry.get().strip()
        correct_answer = self.correct_var.get()
        difficulty = self.difficulty_var.get()

        if not all([subject_name, question_text, option_a, option_b, option_c, option_d]):
            messagebox.showerror("Error", "All fields are required!")
            return

        # Get subject ID
        self.cursor.execute("SELECT id FROM subjects WHERE name=?", (subject_name,))
        subject_result = self.cursor.fetchone()
        if not subject_result:
            messagebox.showerror("Error", "Invalid subject selected!")
            return

        subject_id = subject_result[0]

        try:
            self.cursor.execute('''
                INSERT INTO questions (subject_id, question_text, option_a, option_b, 
                                     option_c, option_d, correct_answer, difficulty, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (subject_id, question_text, option_a, option_b, option_c, option_d,
                  correct_answer, difficulty, self.current_user))
            self.conn.commit()

            # Clear form
            self.question_text.delete('1.0', 'end')
            self.option_a_entry.delete(0, 'end')
            self.option_b_entry.delete(0, 'end')
            self.option_c_entry.delete(0, 'end')
            self.option_d_entry.delete(0, 'end')

            self.refresh_questions()
            messagebox.showinfo("Success", "Question added successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add question: {str(e)}")

    def refresh_questions(self):
        """Refresh questions list"""
        for item in self.questions_tree.get_children():
            self.questions_tree.delete(item)

        query = '''
            SELECT q.id, s.name, q.question_text, q.difficulty, u.full_name
            FROM questions q
            JOIN subjects s ON q.subject_id = s.id
            LEFT JOIN users u ON q.created_by = u.id
            ORDER BY q.created_at DESC
        '''
        self.cursor.execute(query)
        for question in self.cursor.fetchall():
            # Truncate question text for display
            question_list = list(question)
            if len(question_list[2]) > 50:
                question_list[2] = question_list[2][:50] + "..."
            self.questions_tree.insert('', 'end', values=question_list)

    def view_question_details(self):
        """View full question details"""
        selected = self.questions_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a question to view!")
            return

        item = self.questions_tree.item(selected[0])
        question_id = item['values'][0]

        self.cursor.execute('''
            SELECT q.*, s.name as subject_name
            FROM questions q
            JOIN subjects s ON q.subject_id = s.id
            WHERE q.id = ?
        ''', (question_id,))

        question = self.cursor.fetchone()
        if question:
            # Create detail window
            detail_window = tk.Toplevel(self.root)
            detail_window.title("Question Details")
            detail_window.geometry("600x500")
            detail_window.configure(bg='white')

            tk.Label(detail_window, text="Question Details", font=('Arial', 16, 'bold'), bg='white').pack(pady=10)

            details_frame = tk.Frame(detail_window, bg='white')
            details_frame.pack(fill='both', expand=True, padx=20, pady=10)

            tk.Label(details_frame, text=f"Subject: {question[8]}", font=('Arial', 12, 'bold'), bg='white').pack(
                anchor='w')
            tk.Label(details_frame, text=f"Difficulty: {question[7]}", font=('Arial', 12), bg='white').pack(anchor='w')

            tk.Label(details_frame, text="\nQuestion:", font=('Arial', 12, 'bold'), bg='white').pack(anchor='w')
            question_text = tk.Text(details_frame, height=4, wrap='word')
            question_text.pack(fill='x', pady=5)
            question_text.insert('1.0', question[2])
            question_text.config(state='disabled')

            tk.Label(details_frame, text=f"A) {question[3]}", font=('Arial', 11), bg='white').pack(anchor='w', pady=2)
            tk.Label(details_frame, text=f"B) {question[4]}", font=('Arial', 11), bg='white').pack(anchor='w', pady=2)
            tk.Label(details_frame, text=f"C) {question[5]}", font=('Arial', 11), bg='white').pack(anchor='w', pady=2)
            tk.Label(details_frame, text=f"D) {question[6]}", font=('Arial', 11), bg='white').pack(anchor='w', pady=2)

            tk.Label(details_frame, text=f"\nCorrect Answer: {question[7]}",
                     font=('Arial', 12, 'bold'), fg='green', bg='white').pack(anchor='w')

    def delete_question(self):
        """Delete selected question"""
        selected = self.questions_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a question to delete!")
            return

        item = self.questions_tree.item(selected[0])
        question_id = item['values'][0]

        if messagebox.askyesno("Confirm", "Delete selected question?"):
            self.cursor.execute("DELETE FROM questions WHERE id=?", (question_id,))
            self.conn.commit()
            self.refresh_questions()
            messagebox.showinfo("Success", "Question deleted successfully!")

    def create_exam_management(self, parent):
        """Create exam management interface"""
        tk.Label(parent, text="Exam Management", font=('Arial', 16, 'bold')).pack(pady=10)

        # Add exam form
        form_frame = tk.LabelFrame(parent, text="Create New Exam", padx=10, pady=10)
        form_frame.pack(fill='x', padx=20, pady=10)

        # Exam title
        tk.Label(form_frame, text="Exam Title:").grid(row=0, column=0, sticky='w')
        self.exam_title_entry = tk.Entry(form_frame, width=40)
        self.exam_title_entry.grid(row=0, column=1, padx=5, columnspan=2, sticky='w')

        # Subject selection
        tk.Label(form_frame, text="Subject:").grid(row=1, column=0, sticky='w')
        self.exam_subject_var = tk.StringVar()
        self.exam_subject_combo = ttk.Combobox(form_frame, textvariable=self.exam_subject_var, width=30)
        self.exam_subject_combo.grid(row=1, column=1, padx=5, sticky='w')
        self.load_exam_subjects_combo()

        # Duration
        tk.Label(form_frame, text="Duration (minutes):").grid(row=2, column=0, sticky='w')
        self.duration_entry = tk.Entry(form_frame, width=20)
        self.duration_entry.grid(row=2, column=1, padx=5, sticky='w')

        # Total questions
        tk.Label(form_frame, text="Total Questions:").grid(row=3, column=0, sticky='w')
        self.total_questions_entry = tk.Entry(form_frame, width=20)
        self.total_questions_entry.grid(row=3, column=1, padx=5, sticky='w')

        # Passing marks
        tk.Label(form_frame, text="Passing Marks:").grid(row=4, column=0, sticky='w')
        self.passing_marks_entry = tk.Entry(form_frame, width=20)
        self.passing_marks_entry.grid(row=4, column=1, padx=5, sticky='w')

        tk.Button(form_frame, text="Create Exam", command=self.create_exam).grid(row=5, column=1, pady=10)

        # Exams list
        columns = ('ID', 'Title', 'Subject', 'Duration', 'Questions', 'Passing Marks', 'Created By')
        self.exams_tree = ttk.Treeview(parent, columns=columns, show='headings', height=10)

        for col in columns:
            self.exams_tree.heading(col, text=col)
            if col == 'Title':
                self.exams_tree.column(col, width=200)
            else:
                self.exams_tree.column(col, width=100)

        self.exams_tree.pack(fill='both', expand=True, padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Refresh", command=self.refresh_exams).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Delete Exam", command=self.delete_exam).pack(side='left', padx=5)

        self.refresh_exams()

    def load_exam_subjects_combo(self):
        """Load subjects for exam creation"""
        self.cursor.execute("SELECT name FROM subjects ORDER BY name")
        subjects = [row[0] for row in self.cursor.fetchall()]
        self.exam_subject_combo['values'] = subjects

    def create_exam(self):
        """Create new exam"""
        title = self.exam_title_entry.get().strip()
        subject_name = self.exam_subject_var.get()
        duration = self.duration_entry.get().strip()
        total_questions = self.total_questions_entry.get().strip()
        passing_marks = self.passing_marks_entry.get().strip()

        if not all([title, subject_name, duration, total_questions, passing_marks]):
            messagebox.showerror("Error", "All fields are required!")
            return

        try:
            duration = int(duration)
            total_questions = int(total_questions)
            passing_marks = int(passing_marks)
        except ValueError:
            messagebox.showerror("Error", "Duration, questions, and passing marks must be numbers!")
            return

        # Get subject ID
        self.cursor.execute("SELECT id FROM subjects WHERE name=?", (subject_name,))
        subject_result = self.cursor.fetchone()
        if not subject_result:
            messagebox.showerror("Error", "Invalid subject selected!")
            return

        subject_id = subject_result[0]

        # Check if enough questions exist
        self.cursor.execute("SELECT COUNT(*) FROM questions WHERE subject_id=?", (subject_id,))
        available_questions = self.cursor.fetchone()[0]

        if available_questions < total_questions:
            messagebox.showerror("Error",
                                 f"Not enough questions! Only {available_questions} questions available for this subject.")
            return

        try:
            self.cursor.execute('''
                INSERT INTO exams (title, subject_id, duration, total_questions, passing_marks, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (title, subject_id, duration, total_questions, passing_marks, self.current_user))
            self.conn.commit()

            # Clear form
            self.exam_title_entry.delete(0, 'end')
            self.duration_entry.delete(0, 'end')
            self.total_questions_entry.delete(0, 'end')
            self.passing_marks_entry.delete(0, 'end')

            self.refresh_exams()
            messagebox.showinfo("Success", "Exam created successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create exam: {str(e)}")

    def refresh_exams(self):
        """Refresh exams list"""
        for item in self.exams_tree.get_children():
            self.exams_tree.delete(item)

        query = '''
            SELECT e.id, e.title, s.name, e.duration, e.total_questions, e.passing_marks, u.full_name
            FROM exams e
            JOIN subjects s ON e.subject_id = s.id
            LEFT JOIN users u ON e.created_by = u.id
            ORDER BY e.created_at DESC
        '''

        if self.user_role == 'teacher':
            query = '''
                SELECT e.id, e.title, s.name, e.duration, e.total_questions, e.passing_marks, u.full_name
                FROM exams e
                JOIN subjects s ON e.subject_id = s.id
                LEFT JOIN users u ON e.created_by = u.id
                WHERE e.created_by = ?
                ORDER BY e.created_at DESC
            '''
            self.cursor.execute(query, (self.current_user,))
        else:
            self.cursor.execute(query)

        for exam in self.cursor.fetchall():
            self.exams_tree.insert('', 'end', values=exam)

    def delete_exam(self):
        """Delete selected exam"""
        selected = self.exams_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an exam to delete!")
            return

        item = self.exams_tree.item(selected[0])
        exam_id = item['values'][0]
        exam_title = item['values'][1]

        if messagebox.askyesno("Confirm", f"Delete exam '{exam_title}'?"):
            self.cursor.execute("DELETE FROM exams WHERE id=?", (exam_id,))
            self.conn.commit()
            self.refresh_exams()
            messagebox.showinfo("Success", "Exam deleted successfully!")

    def create_student_exams(self, parent):
        """Create student interface for taking exams"""
        tk.Label(parent, text="Available Exams", font=('Arial', 16, 'bold')).pack(pady=10)

        # Exams list
        columns = ('ID', 'Title', 'Subject', 'Duration (min)', 'Questions', 'Passing Marks')
        self.student_exams_tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)

        for col in columns:
            self.student_exams_tree.heading(col, text=col)
            if col == 'Title':
                self.student_exams_tree.column(col, width=250)
            else:
                self.student_exams_tree.column(col, width=120)

        self.student_exams_tree.pack(fill='both', expand=True, padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Refresh", command=self.refresh_student_exams,
                  bg='#3498db', fg='white', padx=20).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Take Exam", command=self.start_exam,
                  bg='#e74c3c', fg='white', padx=20).pack(side='left', padx=5)

        self.refresh_student_exams()

    def refresh_student_exams(self):
        """Refresh available exams for student"""
        for item in self.student_exams_tree.get_children():
            self.student_exams_tree.delete(item)

        query = '''
            SELECT e.id, e.title, s.name, e.duration, e.total_questions, e.passing_marks
            FROM exams e
            JOIN subjects s ON e.subject_id = s.id
            ORDER BY e.created_at DESC
        '''
        self.cursor.execute(query)
        for exam in self.cursor.fetchall():
            self.student_exams_tree.insert('', 'end', values=exam)

    def start_exam(self):
        """Start selected exam"""
        selected = self.student_exams_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an exam to take!")
            return

        item = self.student_exams_tree.item(selected[0])
        exam_id = item['values'][0]
        exam_title = item['values'][1]
        duration = item['values'][3]
        total_questions = item['values'][4]

        # Check if student has already taken this exam
        self.cursor.execute('''
            SELECT id FROM exam_results 
            WHERE exam_id=? AND student_id=?
        ''', (exam_id, self.current_user))

        if self.cursor.fetchone():
            messagebox.showwarning("Warning", "You have already taken this exam!")
            return

        if messagebox.askyesno("Confirm",
                               f"Start exam '{exam_title}'?\nDuration: {duration} minutes\nQuestions: {total_questions}"):
            self.current_exam_id = exam_id
            self.load_exam_questions()
            self.create_exam_interface()

    def load_exam_questions(self):
        """Load random questions for the exam"""
        # Get exam details
        self.cursor.execute("SELECT subject_id, total_questions FROM exams WHERE id=?", (self.current_exam_id,))
        exam_info = self.cursor.fetchone()
        subject_id, total_questions = exam_info

        # Get random questions from the subject
        self.cursor.execute('''
            SELECT id, question_text, option_a, option_b, option_c, option_d, correct_answer
            FROM questions WHERE subject_id=? 
            ORDER BY RANDOM() 
            LIMIT ?
        ''', (subject_id, total_questions))

        self.current_questions = self.cursor.fetchall()
        self.user_answers = {}
        self.question_index = 0
        self.exam_start_time = datetime.now()

    def create_exam_interface(self):
        """Create exam taking interface"""
        # Create new window for exam
        self.exam_window = tk.Toplevel(self.root)
        self.exam_window.title("Taking Exam")
        self.exam_window.geometry("800x600")
        self.exam_window.configure(bg='white')
        self.exam_window.transient(self.root)
        self.exam_window.grab_set()

        # Get exam details for timer
        self.cursor.execute("SELECT title, duration FROM exams WHERE id=?", (self.current_exam_id,))
        exam_title, duration = self.cursor.fetchone()

        # Header frame
        header_frame = tk.Frame(self.exam_window, bg='#34495e')
        header_frame.pack(fill='x')

        tk.Label(header_frame, text=exam_title, font=('Arial', 16, 'bold'),
                 bg='#34495e', fg='white').pack(side='left', padx=20, pady=10)

        # Timer label
        self.time_remaining = duration * 60  # Convert to seconds
        self.timer_label = tk.Label(header_frame, text="", font=('Arial', 14, 'bold'),
                                    bg='#34495e', fg='yellow')
        self.timer_label.pack(side='right', padx=20, pady=10)

        # Question frame
        self.question_frame = tk.Frame(self.exam_window, bg='white')
        self.question_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Navigation frame
        nav_frame = tk.Frame(self.exam_window, bg='white')
        nav_frame.pack(fill='x', padx=20, pady=10)

        self.prev_btn = tk.Button(nav_frame, text="Previous", command=self.prev_question,
                                  bg='#95a5a6', fg='white', padx=20)
        self.prev_btn.pack(side='left')

        self.next_btn = tk.Button(nav_frame, text="Next", command=self.next_question,
                                  bg='#3498db', fg='white', padx=20)
        self.next_btn.pack(side='left', padx=10)

        self.submit_btn = tk.Button(nav_frame, text="Submit Exam", command=self.submit_exam,
                                    bg='#e74c3c', fg='white', padx=20)
        self.submit_btn.pack(side='right')

        # Question counter
        self.question_counter = tk.Label(nav_frame, text="", font=('Arial', 12), bg='white')
        self.question_counter.pack(side='right', padx=20)

        # Start timer
        self.update_timer()

        # Display first question
        self.display_question()

    def update_timer(self):
        """Update exam timer"""
        if hasattr(self, 'exam_window') and self.exam_window.winfo_exists():
            if self.time_remaining > 0:
                minutes = self.time_remaining // 60
                seconds = self.time_remaining % 60
                self.timer_label.config(text=f"Time Remaining: {minutes:02d}:{seconds:02d}")
                self.time_remaining -= 1
                self.exam_window.after(1000, self.update_timer)
            else:
                messagebox.showwarning("Time Up!", "Exam time has ended. Submitting automatically.")
                self.submit_exam()

    def display_question(self):
        """Display current question"""
        # Clear question frame
        for widget in self.question_frame.winfo_children():
            widget.destroy()

        if self.question_index < len(self.current_questions):
            question = self.current_questions[self.question_index]
            question_id = question[0]

            # Question number and text
            tk.Label(self.question_frame,
                     text=f"Question {self.question_index + 1}:",
                     font=('Arial', 14, 'bold'), bg='white').pack(anchor='w', pady=(0, 10))

            question_text = tk.Text(self.question_frame, height=4, wrap='word',
                                    font=('Arial', 12), bg='#f8f9fa')
            question_text.pack(fill='x', pady=(0, 20))
            question_text.insert('1.0', question[1])
            question_text.config(state='disabled')

            # Options
            self.answer_var = tk.StringVar()
            if question_id in self.user_answers:
                self.answer_var.set(self.user_answers[question_id])

            options = [
                ('A', question[2]),
                ('B', question[3]),
                ('C', question[4]),
                ('D', question[5])
            ]

            for option_letter, option_text in options:
                option_frame = tk.Frame(self.question_frame, bg='white')
                option_frame.pack(fill='x', pady=5)

                radio = tk.Radiobutton(option_frame, text=f"{option_letter}) {option_text}",
                                       variable=self.answer_var, value=option_letter,
                                       font=('Arial', 11), bg='white',
                                       command=lambda: self.save_answer())
                radio.pack(anchor='w')

            # Update navigation buttons
            self.prev_btn.config(state='normal' if self.question_index > 0 else 'disabled')
            self.next_btn.config(
                state='normal' if self.question_index < len(self.current_questions) - 1 else 'disabled')

            # Update counter
            self.question_counter.config(text=f"Question {self.question_index + 1} of {len(self.current_questions)}")

    def save_answer(self):
        """Save current answer"""
        if hasattr(self, 'answer_var'):
            question_id = self.current_questions[self.question_index][0]
            self.user_answers[question_id] = self.answer_var.get()

    def prev_question(self):
        """Go to previous question"""
        if self.question_index > 0:
            self.save_answer()
            self.question_index -= 1
            self.display_question()

    def next_question(self):
        """Go to next question"""
        if self.question_index < len(self.current_questions) - 1:
            self.save_answer()
            self.question_index += 1
            self.display_question()

    def submit_exam(self):
        """Submit exam and calculate results"""
        if messagebox.askyesno("Confirm", "Are you sure you want to submit the exam?"):
            self.save_answer()  # Save current answer

            # Calculate score
            correct_answers = 0
            total_questions = len(self.current_questions)

            for question in self.current_questions:
                question_id = question[0]
                correct_answer = question[6]
                user_answer = self.user_answers.get(question_id, '')

                if user_answer == correct_answer:
                    correct_answers += 1

            percentage = (correct_answers / total_questions) * 100

            # Get passing marks
            self.cursor.execute("SELECT passing_marks FROM exams WHERE id=?", (self.current_exam_id,))
            passing_marks = self.cursor.fetchone()[0]

            status = "PASS" if percentage >= passing_marks else "FAIL"

            # Save result
            end_time = datetime.now()
            answers_json = json.dumps(self.user_answers)

            self.cursor.execute('''
                INSERT INTO exam_results (exam_id, student_id, score, total_questions, 
                                        percentage, status, answers, start_time, end_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.current_exam_id, self.current_user, correct_answers, total_questions,
                  percentage, status, answers_json, self.exam_start_time, end_time))
            self.conn.commit()

            # Show result
            result_msg = f"""
Exam Completed!

Score: {correct_answers}/{total_questions}
Percentage: {percentage:.1f}%
Status: {status}
"""
            messagebox.showinfo("Exam Result", result_msg)

            # Close exam window
            self.exam_window.destroy()

    def create_results_view(self, parent):
        """Create results viewing interface"""
        tk.Label(parent, text="Exam Results", font=('Arial', 16, 'bold')).pack(pady=10)

        # Results list
        if self.user_role in ['admin', 'teacher']:
            columns = ('ID', 'Exam', 'Student', 'Score', 'Total', 'Percentage', 'Status', 'Date')
        else:
            columns = ('ID', 'Exam', 'Score', 'Total', 'Percentage', 'Status', 'Date')

        self.results_tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)

        for col in columns:
            self.results_tree.heading(col, text=col)
            if col in ['Exam', 'Student']:
                self.results_tree.column(col, width=150)
            else:
                self.results_tree.column(col, width=100)

        self.results_tree.pack(fill='both', expand=True, padx=20, pady=10)

        # Buttons
        btn_frame = tk.Frame(parent)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Refresh", command=self.refresh_results).pack(side='left', padx=5)

        if self.user_role in ['admin', 'teacher']:
            tk.Button(btn_frame, text="Export Results", command=self.export_results).pack(side='left', padx=5)

        self.refresh_results()

    def refresh_results(self):
        """Refresh results list"""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        if self.user_role in ['admin', 'teacher']:
            query = '''
                SELECT r.id, e.title, u.full_name, r.score, r.total_questions, 
                       r.percentage, r.status, r.end_time
                FROM exam_results r
                JOIN exams e ON r.exam_id = e.id
                JOIN users u ON r.student_id = u.id
                ORDER BY r.end_time DESC
            '''
            if self.user_role == 'teacher':
                query = '''
                    SELECT r.id, e.title, u.full_name, r.score, r.total_questions, 
                           r.percentage, r.status, r.end_time
                    FROM exam_results r
                    JOIN exams e ON r.exam_id = e.id
                    JOIN users u ON r.student_id = u.id
                    WHERE e.created_by = ?
                    ORDER BY r.end_time DESC
                '''
                self.cursor.execute(query, (self.current_user,))
            else:
                self.cursor.execute(query)
        else:
            query = '''
                SELECT r.id, e.title, r.score, r.total_questions, 
                       r.percentage, r.status, r.end_time
                FROM exam_results r
                JOIN exams e ON r.exam_id = e.id
                WHERE r.student_id = ?
                ORDER BY r.end_time DESC
            '''
            self.cursor.execute(query, (self.current_user,))

        for result in self.cursor.fetchall():
            result_list = list(result)
            # Format percentage
            result_list[-3] = f"{result_list[-3]:.1f}%"
            # Format date
            if result_list[-1]:
                result_list[-1] = result_list[-1][:16]  # Show date and time without seconds
            self.results_tree.insert('', 'end', values=result_list)

    def create_student_results(self, parent):
        """Create student's personal results view"""
        self.create_results_view(parent)

    def export_results(self):
        """Export results to CSV file"""
        try:
            import csv
            from tkinter import filedialog

            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )

            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)

                    # Write headers
                    headers = ['Exam', 'Student', 'Score', 'Total Questions', 'Percentage', 'Status', 'Date']
                    writer.writerow(headers)

                    # Write data
                    for child in self.results_tree.get_children():
                        values = self.results_tree.item(child)['values']
                        writer.writerow(values[1:])  # Skip ID column

                messagebox.showinfo("Success", f"Results exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export results: {str(e)}")

    def logout(self):
        """Logout current user"""
        self.current_user = None
        self.user_role = None
        self.create_login_interface()


# Main application
if __name__ == "__main__":
    root = tk.Tk()
    app = ExamManagementSystem(root)
    root.mainloop()
