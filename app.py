from flask import Flask, render_template, request, redirect, session
import mysql.connector
from flask_mail import Mail, Message

# Create Flask app FIRST
app = Flask(__name__)
app.secret_key = "employee123"

# Mail Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'komalisrirachabattuni@gmail.com'

# Use Gmail App Password, NOT your normal Gmail password
app.config['MAIL_PASSWORD'] = 'yiqm ruhw tcgs zygq'

mail = Mail(app)

# Database Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Komali@2004",
    database="employee_db"
)
cursor = db.cursor(buffered=True)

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

        cursor = db.cursor(buffered=True)

        cursor.execute(
            "INSERT INTO admin(username,email,password) VALUES(%s,%s,%s)",
            (username, email, password)
        )

        db.commit()

        return redirect('/login')

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cursor = db.cursor(buffered=True)

        cursor.execute(
            "SELECT * FROM admin WHERE email=%s AND password=%s",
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

    cursor = db.cursor(buffered=True)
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

        cursor = db.cursor(buffered=True)

        cursor.execute(
            """
            INSERT INTO employee
            (name,email,department,salary)
            VALUES(%s,%s,%s,%s)
            """,
            (name, email, department, salary)
        )

        db.commit()

        return redirect('/view_employee')

    return render_template('add_employee.html')


# View Employees
@app.route('/view_employee')
def view_employee():

    if 'admin' not in session:
        return redirect('/login')

    search = request.args.get('search', '')

    cur = db.cursor(buffered=True)

    if search:
        cur.execute("""
            SELECT * FROM employee
            WHERE name LIKE %s
            OR email LIKE %s
            OR department LIKE %s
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

    cursor = db.cursor(buffered=True)

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        salary = request.form['salary']

        cursor.execute(
            """
            UPDATE employee
            SET name=%s,email=%s,department=%s,salary=%s
            WHERE id=%s
            """,
            (name, email, department, salary, id)
        )

        db.commit()

        return redirect('/view_employee')

    cursor.execute(
        "SELECT * FROM employee WHERE id=%s",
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

    cursor = db.cursor(buffered=True)

    cursor.execute(
        "DELETE FROM employee WHERE id=%s",
        (id,)
    )

    db.commit()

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

        cursor = db.cursor(buffered=True)
        cursor.execute(
            "UPDATE admin SET password=%s WHERE email=%s",
            (new_password, email)
        )

        db.commit()

        return redirect('/login')

    return render_template(
        'reset_password.html',
        email=email
    )





    
@app.route('/send_reset_link', methods=['POST'])
def send_reset_link():

    email = request.form['email']

    cursor = db.cursor(buffered=True)

    cursor.execute(
        "SELECT * FROM admin WHERE email=%s",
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

