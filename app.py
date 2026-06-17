from flask import Flask, render_template, request, redirect, session
import sqlite3
from flask_mail import Mail, Message

# Create Flask app FIRST
app = Flask(__name__)
app.secret_key = "employee123"

def get_db_connection():
    conn = sqlite3.connect("employee.db")
    conn.row_factory = sqlite3.Row
    return conn

# Mail Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'komalisrirachabattuni@gmail.com'

# Use Gmail App Password, NOT your normal Gmail password
app.config['MAIL_PASSWORD'] = 'yiqm ruhw tcgs zygq'

mail = Mail(app)

# Database Connection


# Home Page
@app.route('/')
def home():
    return render_template('login.html')


# Register
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO admin(username,email,password) VALUES(?,?,?)",
            (username, email, password)
        )

        conn.commit()

        return redirect('/login')

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        if user:
            session['admin'] = email
            return redirect('/dashboard')

        return "<h2>Invalid Email or Password</h2>"

    return render_template('login.html')


#Dashboard


@app.route('/dashboard')
def dashboard():

    if 'admin' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM employee")
    total = cursor.fetchone()[0]

    return render_template(
        'dashboard.html',
        total=total
    )


# Add Employee
@app.route('/add_employee', methods=['GET', 'POST'])
def add_employee():

    if 'admin' not in session:
        return redirect('/login')

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        salary = request.form['salary']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO employee
            (name,email,department,salary)
            VALUES(?,?,?,?)
            """,
            (name, email, department, salary)
        )

        conn.commit()

        return redirect('/view_employee')

    return render_template('add_employee.html')


# View Employees
@app.route('/view_employee')
def view_employee():

    if 'admin' not in session:
        return redirect('/login')

    search = request.args.get('search', '')

    conn = get_db_connection()
    cur = conn.cursor()

    if search:
        cur.execute("""
            SELECT * FROM employee
            WHERE name LIKE ?

            OR email LIKE ?
            OR department LIKE ?
        """, (f"%{search}%", f"%{search}%", f"%{search}%"))
    else:
        cur.execute("SELECT * FROM employee")

    employees = cur.fetchall()
    cur.close()

    return render_template('view_employee.html',employees=employees)

# Edit Employee
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    if 'admin' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        salary = request.form['salary']

        cursor.execute(
            """
            UPDATE employee
            SET name=?,email=?,department=?,salary=?
            WHERE id=?
            """,
            (name, email, department, salary, id)
        )

        conn.commit()

        return redirect('/view_employee')

    cursor.execute(
        "SELECT * FROM employee WHERE id=?",
        (id,)
    )

    employee = cursor.fetchone()

    return render_template(
        'edit_employee.html',
        employee=employee
    )

# Delete Employee
@app.route('/delete/<int:id>')
def delete(id):

    if 'admin' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employee WHERE id=?",
        (id,)
    )

    conn.commit()

    return redirect('/view_employee')


# Logout
@app.route('/logout')
def logout():

    session.pop('admin', None)

    return redirect('/login')
# about

@app.route('/about')
def About():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

#forgot password
@app.route('/forgot_password')
def forgot_password():
    return render_template('forgot_password.html')


@app.route('/reset_password/<email>', methods=['GET', 'POST'])
def reset_password(email):

    if request.method == 'POST':

        new_password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE admin SET password=? WHERE email=?",
            (new_password, email)
        )

        conn.commit()

        return redirect('/login')

    return render_template(
        'reset_password.html',
        email=email
    )





    
@app.route('/send_reset_link', methods=['POST'])
def send_reset_link():

    email = request.form['email']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM admin WHERE email=?",
        (email,)
    )

    user = cursor.fetchone()

    if user:

        reset_link = f"http://127.0.0.1:5000/reset_password/{email}"

        msg = Message(
            "Password Reset Request",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email]
        )

        msg.body = f"""
Hello,

Click the link below to reset your password:

{reset_link}

If you did not request this, ignore this email.
"""

        mail.send(msg)

        return "<h2>Reset link sent to your email.</h2>"

    return "<h2>Email not found.</h2>"




if __name__ == "__main__":
    app.run(debug=True)

