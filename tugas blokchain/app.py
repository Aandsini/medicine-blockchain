from flask import *
from flask_mysqldb import MySQL
from blockchain import Block
import qrcode

app = Flask(__name__)

app.secret_key = "medicine"

app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = ""
app.config["MYSQL_DB"] = "medicine_blockchain"

mysql = MySQL(app)

from datetime import datetime

@app.route('/verify_qr/<batch>')
def verify_qr(batch):

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM medicines WHERE batch_number=%s",
        (batch,)
    )

    medicine = cur.fetchone()

    if not medicine:
        return "Medicine Not Found"

    expiry_date = medicine[6]

    if expiry_date < datetime.now().date():
        status = "EXPIRED"
    else:
        status = "VALID"

    return render_template(
        'medicine_detail.html',
        medicine=medicine,
        status=status
    )

# HALAMAN LOGIN
@app.route('/')
def home():
    return render_template('login.html')


# HALAMAN REGISTER
@app.route('/register')
def register():
    return render_template('register.html')


# PROSES REGISTER
@app.route('/register_process', methods=['POST'])
def register_process():

    name = request.form['name']
    email = request.form['email']
    password = request.form['password']
    role = "user"

    cur = mysql.connection.cursor()

    cur.execute(
        "INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,%s)",
        (name, email, password, role)
    )

    mysql.connection.commit()

    return redirect('/')


# PROSES LOGIN
@app.route('/login', methods=['POST'])
def login():

    email = request.form['email']
    password = request.form['password']

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM users WHERE email=%s",
        (email,)
    )

    user = cur.fetchone()

    if user:

        if user[3] == password:

            session['user_id'] = user[0]
            session['role'] = user[4]

            if user[4] == 'user':
                return redirect('/user')

            elif user[4] == 'doctor':
                return redirect('/doctor')

            elif user[4] == 'pharmacy':
                return redirect('/pharmacy')

    return "Email atau Password Salah"


# DASHBOARD USER
@app.route('/user')
def user():

    user_id = session['user_id']

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM users WHERE id=%s",
        (user_id,)
    )

    user_data = cur.fetchone()

    cur.execute(
        """
        SELECT *
        FROM prescriptions
        WHERE user_id=%s
        ORDER BY id DESC
        """,
        (user_id,)
    )

    prescriptions = cur.fetchall()

    return render_template(
        'user_dashboard.html',
        prescriptions=prescriptions,
        user_data=user_data
    )

# DASHBOARD PHARMACY
@app.route('/pharmacy')
def pharmacy():

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM medicines")

    medicines = cur.fetchall()

    return render_template(
        'pharmacy_dashboard.html',
        medicines=medicines
    )

# DASHBOARD DOCTOR
@app.route('/doctor')
def doctor():

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM medicines"
    )

    medicines = cur.fetchall()

    return render_template(
        'doctor_dashboard.html',
        medicines=medicines
    )

# ADD MEDICINE
@app.route('/add_medicine')
def add_medicine():
    return render_template('add_medicine.html')


# SAVE MEDICINE
@app.route('/save_medicine', methods=['POST'])
def save_medicine():

    name = request.form['name']
    batch = request.form['batch']
    manufacturer = request.form['manufacturer']
    dosage = request.form['dosage']
    stock = request.form['stock']
    exp = request.form['exp']
    alert = request.form['alert']

    cur = mysql.connection.cursor()

    cur.execute(
        """
        INSERT INTO medicines(
            medicine_name,
            batch_number,
            manufacturer,
            dosage,
            stock,
            expiry_date,
            alert
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            name,
            batch,
            manufacturer,
            dosage,
            stock,
            exp,
            alert
        )
    )

    mysql.connection.commit()

    medicine_id = cur.lastrowid
    print("QR CODE DIBUAT")

    img = qrcode.make(
        f"http://127.0.0.1:5000/verify_qr/{batch}"
    )

    img.save(
        f"static/qrcodes/{batch}.png"
    )

    cur.execute(
        "SELECT hash_value FROM blockchain ORDER BY id DESC LIMIT 1"
    )

    last_block = cur.fetchone()

    if last_block:
        previous_hash = last_block[0]
    else:
        previous_hash = "0"

    block = Block(
        medicine_id,
        medicine_id,
        name,
        batch,
        previous_hash
    )

    cur.execute(
        """
        INSERT INTO blockchain(
            medicine_id,
            hash_value,
            previous_hash,
            timestamp
        )
        VALUES(%s,%s,%s,NOW())
        """,
        (
            medicine_id,
            block.hash,
            previous_hash
        )
    )
    
    mysql.connection.commit()
    
    return render_template(
        "add_medicine.html",
        success=True,
        medicine={
            "name": name,
            "batch": batch,
            "manufacturer": manufacturer,
            "dosage": dosage,
            "stock": stock,
            "expiry": exp,
            "alert": alert
            },
            qr_image=f"qrcodes/{batch}.png"
            )
# ==================================
# FORM PRESCRIPTION DOCTOR
# ==================================
@app.route('/prescribe/<int:medicine_id>')
def prescribe(medicine_id):

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM medicines WHERE id=%s",
        (medicine_id,)
    )

    medicine = cur.fetchone()

    cur.execute(
        "SELECT * FROM users WHERE role='user'"
    )

    users = cur.fetchall()

    return render_template(
        'prescription_form.html',
        medicine=medicine,
        users=users
    )

# ==================================
# SAVE PRESCRIPTION
# ==================================

@app.route('/prescription/<int:id>')
def prescription_detail(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM prescriptions WHERE id=%s",
        (id,)
    )

    prescription = cur.fetchone()

    return render_template(
        'prescription_detail.html',
        prescription=prescription
    )

# ==================================
# EDIT MEDICINE
# ==================================
@app.route('/edit_medicine/<int:id>')
def edit_medicine(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM medicines WHERE id=%s",
        (id,)
    )

    medicine = cur.fetchone()

    return render_template(
        'edit_medicine.html',
        medicine=medicine
    )


# ==================================
# DELETE MEDICINE
# ==================================
@app.route('/delete_medicine/<int:id>')
def delete_medicine(id):

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM medicines WHERE id=%s",
        (id,)
    )

    medicine = cur.fetchone()

    if medicine:

        cur.execute(
            "SELECT hash_value FROM blockchain ORDER BY id DESC LIMIT 1"
        )

        last_block = cur.fetchone()

        if last_block:
            previous_hash = last_block[0]
        else:
            previous_hash = "0"

        block = Block(
            id,
            id,
            "DELETED",
            medicine[2],
            previous_hash
        )

        cur.execute(
            """
            INSERT INTO blockchain(
                medicine_id,
                hash_value,
                previous_hash,
                timestamp
            )
            VALUES(%s,%s,%s,NOW())
            """,
            (
                id,
                block.hash,
                previous_hash
            )
        )

        cur.execute(
            "DELETE FROM medicines WHERE id=%s",
            (id,)
        )

        mysql.connection.commit()

    return redirect('/pharmacy')

# ==================================
# UPDATE MEDICINE
# ==================================
@app.route('/update_medicine', methods=['POST'])
def update_medicine():

    id = request.form['id']
    name = request.form['name']
    batch = request.form['batch']
    manufacturer = request.form['manufacturer']
    dosage = request.form['dosage']
    stock = request.form['stock']
    exp = request.form['exp']
    alert = request.form['alert']

    cur = mysql.connection.cursor()

    cur.execute(
        """
        UPDATE medicines
        SET
            medicine_name=%s,
            batch_number=%s,
            manufacturer=%s,
            dosage=%s,
            stock=%s,
            expiry_date=%s,
            alert=%s
        WHERE id=%s
        """,
        (
            name,
            batch,
            manufacturer,
            dosage,
            stock,
            exp,
            alert,
            id
        )
    )

    mysql.connection.commit()

    cur.execute(
        "SELECT hash_value FROM blockchain ORDER BY id DESC LIMIT 1"
    )

    last_block = cur.fetchone()

    if last_block:
        previous_hash = last_block[0]
    else:
        previous_hash = "0"

    block = Block(
        int(id),
        int(id),
        name + "_UPDATED",
        batch,
        previous_hash
    )

    cur.execute(
        """
        INSERT INTO blockchain(
            medicine_id,
            hash_value,
            previous_hash,
            timestamp
        )
        VALUES(%s,%s,%s,NOW())
        """,
        (
            id,
            block.hash,
            previous_hash
        )
    )

    mysql.connection.commit()

    return redirect('/pharmacy')
@app.route('/blockchain_records')
def blockchain_records():

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM blockchain ORDER BY id DESC"
    )

    blocks = cur.fetchall()

    return render_template(
        'blockchain_records.html',
        blocks=blocks
    )

@app.route('/distribution')
def distribution():

    cur = mysql.connection.cursor()

    cur.execute("""
    SELECT
        distribution.id,
        medicines.medicine_name,
        distribution.location,
        distribution.status,
        distribution.updated_at
    FROM distribution
    JOIN medicines
    ON medicines.id = distribution.medicine_id
    """)

    data = cur.fetchall()

    return render_template(
        'distribution_dashboard.html',
        data=data
    )
@app.route('/update_distribution', methods=['POST'])
def update_distribution():

    medicine_id = request.form['medicine_id']
    location = request.form['location']
    status = request.form['status']

    cur = mysql.connection.cursor()

    cur.execute(
        """
        INSERT INTO distribution(
            medicine_id,
            location,
            status
        )
        VALUES(%s,%s,%s)
        """,
        (
            medicine_id,
            location,
            status
        )
    )

    mysql.connection.commit()

    return redirect('/distribution')

if __name__ == "__main__":
    app.run(debug=True)