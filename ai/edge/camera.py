# edge/camera.py
import cv2
import requests
import time
import os
from datetime import datetime

class CameraEdge:
    def __init__(self, api_url="http://localhost:5000"):
        self.api_url = api_url
        self.camera = cv2.VideoCapture(0)
        
        if not self.camera.isOpened():
            raise Exception("❌ Impossible d'ouvrir la caméra")
        
        # Crée le dossier captures
        os.makedirs('captures', exist_ok=True)
        
        # Charge le modèle de détection de visage (inclus dans OpenCV)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        self.last_event_time = 0
        self.event_cooldown = 2  # Secondes entre chaque événement
        self.frame_count = 0
        
        print("✅ Caméra Edge initialisée")
        print(f"📡 API: {self.api_url}")
    
    def send_event(self, event_type, description):
        """Envoie un événement à l'API"""
        current_time = time.time()
        
        # Anti-spam
        if current_time - self.last_event_time < self.event_cooldown:
            return
        
        data = {
            'type': event_type,
            'description': description
        }
        
        try:
            response = requests.post(f"{self.api_url}/api/evenement", 
                                   json=data, 
                                   timeout=1)
            if response.status_code == 200:
                print(f"✅ Événement: {description}")
                self.last_event_time = current_time
        except:
            print("⚠️ API non disponible")
    
    def send_esp32_command(self, command):
        """Envoie une commande à l'ESP32"""
        try:
            requests.post(f"{self.api_url}/api/esp32/commande",
                         json={"commande": command},
                         timeout=1)
            print(f"🔵 Commande ESP32: {command}")
        except:
            pass
    
    def run(self):
        print("🎥 Surveillance démarrée - Appuie sur 'q' pour quitter")
        
        while True:
            ret, frame = self.camera.read()
            if not ret:
                break
            
            self.frame_count += 1
            
            # Détection des visages
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5,
                minSize=(80, 80)  # Taille minimum pour éviter les faux positifs
            )
            
            # Si des visages sont détectés
            if len(faces) > 0:
                # Dessine les rectangles
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
                    cv2.putText(frame, "Visage", (x, y-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Envoie l'événement
                self.send_event("VISAGE_DETECTE", f"{len(faces)} visage(s)")
                
                # Simule commande ESP32
                self.send_esp32_command("OUVRIR_PORTE")
                
                # Affiche le compteur sur l'image
                cv2.putText(frame, f"Visages: {len(faces)}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            # Ajoute timestamp sur l'image
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cv2.putText(frame, timestamp, (10, frame.shape[0] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Affiche le flux
            cv2.imshow('PFE - Surveillance Industrielle', frame)
            
            # Quitter avec 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        self.cleanup()
    
    def cleanup(self):
        self.camera.release()
        cv2.destroyAllWindows()
        print("👋 Arrêt du système")

if __name__ == "__main__":
    try:
        edge = CameraEdge()
        edge.run()
    except KeyboardInterrupt:
        print("\n👋 Arrêt demandé")
    except Exception as e:
        print(f"❌ Erreur: {e}")