# api/app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import datetime
import os

app = Flask(__name__)
CORS(app)  # Permet au dashboard d'accéder à l'API

# Crée le dossier database s'il n'existe pas
os.makedirs('database', exist_ok=True)
DB_PATH = 'database/surveillance.db'

def init_database():
    """Crée la base de données si elle n'existe pas"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Table des événements
    c.execute('''CREATE TABLE IF NOT EXISTS evenements
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  type TEXT NOT NULL,
                  description TEXT,
                  timestamp TEXT NOT NULL,
                  image_path TEXT)''')
    
    conn.commit()
    conn.close()
    print("✅ Base de données initialisée")

@app.route('/')
def home():
    return jsonify({
        "projet": "PFE - Analyse Comportementale",
        "status": "opérationnel",
        "endpoints": [
            "/api/evenement (POST)",
            "/api/evenements (GET)",
            "/api/statistiques (GET)",
            "/api/esp32/commande (POST)"
        ]
    })

@app.route('/api/evenement', methods=['POST'])
def ajouter_evenement():
    """Enregistre un nouvel événement"""
    data = request.json
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    timestamp = datetime.datetime.now().isoformat()
    
    c.execute('''INSERT INTO evenements 
                 (type, description, timestamp, image_path)
                 VALUES (?, ?, ?, ?)''',
              (data.get('type', 'inconnu'),
               data.get('description', ''),
               timestamp,
               data.get('image_path', '')))
    
    conn.commit()
    conn.close()
    
    print(f"📝 Événement: {data.get('type')} à {timestamp}")
    
    return jsonify({"status": "ok", "timestamp": timestamp})

@app.route('/api/evenements', methods=['GET'])
def get_evenements():
    """Récupère les derniers événements"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT * FROM evenements 
                 ORDER BY timestamp DESC LIMIT 100''')
    
    evenements = []
    for row in c.fetchall():
        evenements.append({
            'id': row[0],
            'type': row[1],
            'description': row[2],
            'timestamp': row[3],
            'image_path': row[4]
        })
    
    conn.close()
    return jsonify(evenements)

@app.route('/api/statistiques', methods=['GET'])
def get_statistiques():
    """Statistiques pour le dashboard"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Total des événements
    c.execute("SELECT COUNT(*) FROM evenements")
    total = c.fetchone()[0]
    
    # Événements aujourd'hui
    today = datetime.date.today().isoformat()
    c.execute("SELECT COUNT(*) FROM evenements WHERE timestamp LIKE ?", (f"{today}%",))
    aujourd_hui = c.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total': total,
        'aujourd_hui': aujourd_hui
    })

@app.route('/api/esp32/commande', methods=['POST'])
def commander_esp32():
    """Simule une commande pour l'ESP32"""
    data = request.json
    commande = data.get('commande', 'inconnue')
    print(f"🔵 ESP32 reçoit: {commande}")
    return jsonify({'status': 'ok', 'commande': commande})

if __name__ == '__main__':
    init_database()
    print("🚀 API démarrée sur http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)