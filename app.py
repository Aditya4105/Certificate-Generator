import sqlite3
import uuid
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

DATABASE = 'database.sqlite'

def init_db():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS certificates (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                event TEXT NOT NULL,
                date TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Try to add company column if it doesn't exist (for existing databases)
        try:
            cursor.execute('ALTER TABLE certificates ADD COLUMN company TEXT DEFAULT "Unknown"')
        except sqlite3.OperationalError:
            pass # Column already exists
            
        conn.commit()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/api/certificates', methods=['POST'])
def create_certificate():
    data = request.json
    name = data.get('name')
    role = data.get('role')
    event = data.get('event')
    date = data.get('date')
    company = data.get('company')

    if not all([name, role, event, date, company]):
        return jsonify({'error': 'All fields are required'}), 400

    cert_id = str(uuid.uuid4())
    
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO certificates (id, name, role, event, date, company) VALUES (?, ?, ?, ?, ?, ?)',
            (cert_id, name, role, event, date, company)
        )
        conn.commit()

    return jsonify({'id': cert_id, 'message': 'Certificate generated successfully'}), 201

@app.route('/api/certificates', methods=['GET'])
def get_certificates():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, role, event, date, company, created_at FROM certificates ORDER BY created_at DESC')
        rows = cursor.fetchall()
        
        certificates = []
        for row in rows:
            certificates.append({
                'id': row[0],
                'name': row[1],
                'role': row[2],
                'event': row[3],
                'date': row[4],
                'company': row[5],
                'created_at': row[6]
            })
            
    return jsonify(certificates)

@app.route('/api/certificates/<cert_id>', methods=['GET'])
def get_certificate(cert_id):
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, role, event, date, company, created_at FROM certificates WHERE id = ?', (cert_id,))
        row = cursor.fetchone()
        
        if row:
            certificate = {
                'id': row[0],
                'name': row[1],
                'role': row[2],
                'event': row[3],
                'date': row[4],
                'company': row[5],
                'created_at': row[6]
            }
            return jsonify(certificate)
        else:
            return jsonify({'error': 'Certificate not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
