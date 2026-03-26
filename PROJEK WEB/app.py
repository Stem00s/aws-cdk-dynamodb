from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from models import Matakuliah, User
from extension import db
import io
import base64
import matplotlib
import matplotlib.pyplot as plt

# Initialize Flask app
app = Flask(__name__)

matplotlib.use('Agg')

# Secret key for request.form management
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:12345@localhost/users_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the SQLAlchemy instance (Only this line is needed)
db.init_app(app)

# Create all database tables (this should happen after importing models)
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return redirect(url_for('login'))

# Sign-up route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        nama = request.form.get('nama')
        nim = request.form.get('nim')
        jurusan = request.form.get('jurusan')
        email = request.form.get('email')
        password = request.form.get('password')
        re_password = request.form.get('re_password')

        # Check if passwords match
        if password != re_password:
            return "Passwords do not match!", 400

        # Check if email already exists
        if User.query.filter_by(email=email).first():
            return "Email already registered!", 400

        # Save new user
        new_user = User(username=username, email=email, password=password, nama=nama, nim=nim, jurusan=jurusan)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template('SignUpUser.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Check user credentials
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
        else:
            return "Invalid email or password!", 401

    return render_template('SignInUser.html')

# Dashboard route
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if request.method == 'POST':
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if user:
        return render_template('dashboard.html', nama=user.nama, username=user.username, email=user.email, jurusan=user.jurusan, nim=user.nim)
    else:
        return "User not found!", 404

# KRS route
@app.route('/krs', methods=['GET', 'POST'])
def krs():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    if not user:
        return "User not found!", 404

    if request.method == 'POST':
        kode_matkul = request.form.get('kode_matkul')
        matkul = request.form.get('matkul')
        sks = request.form.get('sks', type=int)
        nilai = request.form.get('nilai', type=float)

        if not kode_matkul or not matkul or sks is None or nilai is None:
            return "Incomplete data", 400

        new_krs = Matakuliah(user_id=user.id, kode_matkul=kode_matkul, matkul=matkul, sks=sks, nilai=nilai)
        db.session.add(new_krs)
        db.session.commit()

        return redirect(url_for('krs'))

    list_matkul = Matakuliah.query.filter_by(user_id=user.id).all()
    return render_template('krs.html', list_matkul=list_matkul)

# Daftarnilai route
@app.route('/daftarnilai')
def daftar_nilai():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        return "User not found!", 404

    list_matkul = Matakuliah.query.filter_by(user_id=user.id).all()
    return render_template('daftarnilai.html', list_matkul=list_matkul)

# IPK route
@app.route('/ipk')
def ipk():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    if not user:
        return "User not found!", 404

    # Ambil daftar mata kuliah
    list_matkul = Matakuliah.query.filter_by(user_id=user.id).all()

    # Fungsi untuk mengonversi nilai numerik (1-100) ke bobot nilai (0-4)
    def konversi_nilai(nilai):
        if 85 <= nilai <= 100:
            return 4.0  # A
        elif 75 <= nilai < 85:
            return 3.0  # B
        elif 65 <= nilai < 75:
            return 2.0  # C
        elif 50 <= nilai < 65:
            return 1.0  # D
        else:
            return 0.0  # E

    # Hitung total SKS dan total bobot nilai
    total_sks = sum(matkul.sks for matkul in list_matkul)
    total_bobot = sum(matkul.sks * konversi_nilai(matkul.nilai) for matkul in list_matkul)

    # Hitung IPK
    ipk = total_bobot / total_sks if total_sks > 0 else 0

    # Render template IPK
    return render_template('ipk.html', ipk=ipk, total_sks=total_sks, list_matkul=list_matkul)


# Grafik route
@app.route('/grafik')
def graph():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    if not user:
        return "User not found", 404

    # Ambil semua matakuliah yang diambil oleh user
    list_matkul = Matakuliah.query.filter_by(user_id=user.id).all()

    # Ambil data mata kuliah dan nilai untuk grafik
    mata_kuliah = [matkul.matkul for matkul in list_matkul]
    nilai = [matkul.nilai for matkul in list_matkul]

     # Membuat grafik
    plt.figure(figsize=(10, 6))
    plt.plot(mata_kuliah, nilai, marker='o', linestyle='-', color='b', label='NILAI')
    plt.bar(mata_kuliah, nilai, color='skyblue', alpha=0.5, label='Bar NILAI')
    plt.title('Grafik Nilai Mahasiswa', fontsize=16)
    plt.xlabel('Matakuliah', fontsize=12)
    plt.ylabel('Nilai', fontsize=12)
    plt.xticks(rotation=90)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

        # Menyimpan grafik ke dalam buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    buf.close()

    print("Base64 Image Length:", len(image_base64))

        # Menyajikan halaman dengan grafik
    return render_template('grafik.html', graph_image=image_base64)

# Logout route
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)