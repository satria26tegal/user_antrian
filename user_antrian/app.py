from flask import Flask, jsonify, request, session, render_template_string
from flask_cors import CORS
import mysql.connector
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret-key-anda'
CORS(app, origins=["*"], supports_credentials=True)

# Fungsi koneksi ke database
def get_db():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='antrian_db'
    )

# Data user dummy
USERS = {
    'user1': 'password1',
    'user2': 'password2',
    'user3': 'password3',
    'admin': 'admin123',
}

# Middleware login_required
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Sistem Antrian</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #2f3640; min-height: 100vh; }
            .container { max-width: 800px; margin: 30px auto; padding: 30px; background: #ffffff; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); text-align: center; }
            h1 { color: #2f3640; margin-bottom: 30px; font-size: 2.5em; font-weight: 300; }
            h2 { color: #34495e; margin-bottom: 20px; font-size: 1.5em; font-weight: 400; }
            .current-section { margin-bottom: 40px; padding: 30px; background: #f8f9fa; border-radius: 10px; border: 2px solid #e9ecef; }
            .current { font-size: 80px; font-weight: bold; color: #e74c3c; margin: 20px 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.1); transition: all 0.3s ease; }
            .queue-section { padding: 20px; background: #f8f9fa; border-radius: 10px; border: 2px solid #e9ecef; }
            .list { text-align: left; list-style: none; padding: 0; margin: 20px 0; max-height: 300px; overflow-y: auto; }
            .list li { padding: 15px 20px; margin: 5px 0; background: #ffffff; border-radius: 8px; border-left: 4px solid #3498db; box-shadow: 0 2px 4px rgba(0,0,0,0.1); font-size: 16px; font-weight: 500; transition: all 0.3s ease; }
            .list li:hover { transform: translateX(5px); box-shadow: 0 4px 8px rgba(0,0,0,0.15); }
            .list li.empty { text-align: center; color: #7f8c8d; font-style: italic; border-left-color: #bdc3c7; }
            .list li.error { color: #e74c3c; border-left-color: #e74c3c; background: #fdf2f2; }
            .queue-item { display: flex; justify-content: space-between; align-items: center; }
            .queue-info { flex: 1; }
            .queue-number { font-size: 18px; font-weight: bold; color: #2c3e50; }
            .queue-details { font-size: 14px; color: #7f8c8d; margin-top: 5px; }
            .queue-status { background: #3498db; color: white; padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: 500; }
            .queue-status.menunggu { background: #f39c12; }
            .queue-status.dipanggil { background: #e74c3c; }
            .queue-status.diproses { background: #3498db; }
            .queue-status.selesai { background: #27ae60; }
            .btn { padding: 12px 24px; border: none; border-radius: 8px; font-size: 16px; font-weight: 500; cursor: pointer; transition: all 0.3s ease; margin: 10px 5px; text-transform: uppercase; letter-spacing: 0.5px; }
            .btn-primary { background: #3498db; color: white; }
            .btn-primary:hover { background: #2980b9; transform: translateY(-2px); box-shadow: 0 4px 8px rgba(52, 152, 219, 0.3); }
            .btn-secondary { background: #2ecc71; color: white; }
            .btn-secondary:hover { background: #27ae60; transform: translateY(-2px); box-shadow: 0 4px 8px rgba(46, 204, 113, 0.3); }
            .btn-logout { background: #e74c3c; color: white; }
            .btn-logout:hover { background: #c0392b; }
            .login-form { max-width: 350px; margin: 40px auto; background: #f8f9fa; border-radius: 10px; border: 2px solid #e9ecef; padding: 30px; }
            .login-form input { width: 100%; padding: 12px; margin: 10px 0; border-radius: 6px; border: 1px solid #ccc; font-size: 16px; }
            .login-form label { display: block; text-align: left; margin-bottom: 5px; color: #34495e; }
            .error-message { color: #e74c3c; margin-bottom: 10px; }
            @media (max-width: 768px) { .container { margin: 15px; padding: 20px; } h1 { font-size: 2em; } .current { font-size: 60px; } .btn { width: 100%; margin: 5px 0; } .list li { padding: 12px 15px; font-size: 14px; } }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Sistem Antrian</h1>
            <div id="login-section" style="display:none;">
                <form class="login-form" id="form-login">
                    <h2>Login User</h2>
                    <div class="error-message" id="login-error" style="display:none;"></div>
                    <label for="username">Username</label>
                    <input type="text" id="username" name="username" required autocomplete="username">
                    <label for="password">Password</label>
                    <input type="password" id="password" name="password" required autocomplete="current-password">
                    <button type="submit" class="btn btn-primary">Login</button>
                </form>
            </div>
            <div id="main-section" style="display:none;">
                <div style="text-align:center; margin-bottom:20px;">
                    <span id="user-info" style="font-size: 18px; font-weight: bold; color: #2c3e50;"></span>
                </div>
                <div style="display: flex; justify-content: flex-start; margin-bottom: 20px;">
                    <button id="logout-btn" class="btn btn-logout">Logout</button>
                </div>
                <div class="current-section">
                    <h2>Nomor Antrian Saat Ini</h2>
                    <div id="current-number" class="current">Loading...</div>
                </div>
                <div style="text-align: center; margin: 20px 0;">
                    <button id="add-queue-btn" class="btn btn-secondary">Tambah Antrian Baru</button>
                </div>
                <div class="queue-section">
                    <h2>Daftar Antrian Berikutnya</h2>
                    <ul id="antrian-list" class="list">Loading...</ul>
                </div>
            </div>
        </div>
        <script>
        let intervalId = null;
        function showLogin() {
            document.getElementById('login-section').style.display = '';
            document.getElementById('main-section').style.display = 'none';
            if (intervalId) clearInterval(intervalId);
        }
        function showMain(user) {
            document.getElementById('login-section').style.display = 'none';
            document.getElementById('main-section').style.display = '';
            document.getElementById('user-info').innerText = 'Login sebagai: ' + user;
            fetchAntrian();
            intervalId = setInterval(fetchAntrian, 3000);
        }
        function fetchAntrian() {
            fetch('/api/queue', {credentials: 'include'})
                .then(res => {
                    if (res.status === 401) throw new Error('Unauthorized');
                    return res.json();
                })
                .then(data => {
                    document.getElementById('current-number').innerText = data.current || "Belum Ada";
                    const listContainer = document.getElementById('antrian-list');
                    listContainer.innerHTML = "";
                    if (data.queue.length === 0) {
                        listContainer.innerHTML = "<li class='empty'>Tidak ada antrian</li>";
                    } else {
                        data.queue.forEach((item) => {
                            const li = document.createElement('li');
                            li.innerHTML = `
                                <div class="queue-item">
                                    <div class="queue-info">
                                        <div class="queue-number">Nomor ${item.nomor}</div>
                                        <div class="queue-details">
                                            <strong>Nama:</strong> ${item.nama}<br>
                                            <strong>Waktu:</strong> ${item.waktu}
                                        </div>
                                    </div>
                                    <span class="queue-status ${item.status.toLowerCase()}">${item.status}</span>
                                </div>
                            `;
                            listContainer.appendChild(li);
                        });
                    }
                })
                .catch(err => {
                    document.getElementById('current-number').innerText = "Error";
                    document.getElementById('antrian-list').innerHTML = "<li class='error'>Gagal mengambil data</li>";
                });
        }
        function addToQueue() {
            fetch('/api/queue/add', {method: 'POST', credentials: 'include', headers: {'Content-Type': 'application/json'}})
                .then(res => res.json())
                .then(data => {
                    if (data.success) fetchAntrian();
                });
        }
        function logout() {
            fetch('/api/logout', {method: 'POST', credentials: 'include'})
                .then(res => res.json())
                .then(data => {
                    showLogin();
                });
        }
        document.addEventListener('DOMContentLoaded', function() {
            // Cek status login
            fetch('/api/check_login', {credentials: 'include'})
                .then(res => res.json())
                .then(data => {
                    if (data.logged_in) {
                        showMain(data.user);
                    } else {
                        showLogin();
                    }
                });
            // Login form
            document.getElementById('form-login').addEventListener('submit', function(e) {
                e.preventDefault();
                const username = document.getElementById('username').value;
                const password = document.getElementById('password').value;
                fetch('/api/login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    credentials: 'include',
                    body: JSON.stringify({username, password})
                })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        document.getElementById('login-error').style.display = 'none';
                        showMain(data.user);
                    } else {
                        document.getElementById('login-error').innerText = data.message;
                        document.getElementById('login-error').style.display = '';
                    }
                })
                .catch(() => {
                    document.getElementById('login-error').innerText = 'Gagal login';
                    document.getElementById('login-error').style.display = '';
                });
            });
            // Logout
            document.getElementById('logout-btn').addEventListener('click', function() {
                logout();
            });
            // Tombol antrian
            document.getElementById('add-queue-btn').addEventListener('click', addToQueue);
        });
        </script>
    </body>
    </html>
    ''')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if username in USERS and USERS[username] == password:
        session['user'] = username
        return jsonify({'success': True, 'message': 'Login berhasil', 'user': username})
    return jsonify({'success': False, 'message': 'Username atau password salah'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user', None)
    return jsonify({'success': True, 'message': 'Logout berhasil'})

@app.route('/api/check_login', methods=['GET'])
def check_login():
    if 'user' in session:
        return jsonify({'logged_in': True, 'user': session['user']})
    return jsonify({'logged_in': False})

# Endpoint: Ambil daftar antrian
@app.route('/api/queue', methods=['GET'])
@login_required
def get_queue():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM antrian WHERE status='Menunggu' ORDER BY nomor ASC")
        queue = cursor.fetchall()
        cursor.execute("SELECT * FROM antrian WHERE status='Dipanggil' ORDER BY nomor ASC LIMIT 1")
        current = cursor.fetchone()
        cursor.close()
        db.close()
        return jsonify({
            "current": current['nomor'] if current else None,
            "queue": queue  # Mengembalikan semua data, bukan hanya nomor
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Endpoint: Tambah antrian
@app.route('/api/queue/add', methods=['POST'])
@login_required
def add_to_queue():
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT MAX(nomor) FROM antrian")
        max_nomor = cursor.fetchone()[0] or 0
        new_nomor = max_nomor + 1
        nama = session.get('user', 'User')
        waktu = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("INSERT INTO antrian (nama, waktu, status, nomor) VALUES (%s, %s, %s, %s)",
                       (nama, waktu, 'Menunggu', new_nomor))
        db.commit()
        cursor.close()
        db.close()
        return jsonify({'success': True, 'message': f'Nomor {new_nomor} ditambahkan ke antrian'})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)