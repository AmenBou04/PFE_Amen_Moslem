# download_model.py
import urllib.request
import os

# Crée le dossier models s'il n'existe pas
os.makedirs('models', exist_ok=True)

# URL du modèle
url = "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml"
output_path = "models/haarcascade_frontalface_default.xml"

print("📥 Téléchargement du modèle de détection de visage...")
urllib.request.urlretrieve(url, output_path)
print("✅ Modèle téléchargé avec succès !")