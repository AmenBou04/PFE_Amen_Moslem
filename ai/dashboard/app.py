# dashboard/app.py
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time
from datetime import datetime

# Configuration de la page
st.set_page_config(
    page_title="PFE - Dashboard",
    page_icon="🏭",
    layout="wide"
)

API_URL = "http://localhost:5000"

# Titre
st.title("🏭 Plateforme d'Analyse Comportementale")
st.markdown("### PFE 2025-2026 - ISI")

# Sidebar
with st.sidebar:
    st.header("📡 Connexion")
    
    # Test de connexion à l'API
    try:
        r = requests.get(f"{API_URL}", timeout=2)
        if r.status_code == 200:
            st.success("✅ API connectée")
        else:
            st.warning("⚠️ API répond mais erreur")
    except:
        st.error("❌ API non accessible")
        st.info(f"Vérifie que l'API tourne sur {API_URL}")
    
    st.divider()
    
    st.header("🎮 Contrôle ESP32")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔓 Ouvrir porte"):
            try:
                requests.post(f"{API_URL}/api/esp32/commande", 
                            json={"commande": "OUVRIR_PORTE"})
                st.success("Commande envoyée")
            except:
                st.error("Erreur")
    with col2:
        if st.button("🔒 Fermer porte"):
            try:
                requests.post(f"{API_URL}/api/esp32/commande",
                            json={"commande": "FERMER_PORTE"})
                st.success("Commande envoyée")
            except:
                st.error("Erreur")
    
    st.divider()
    
    # Auto-refresh
    auto_refresh = st.checkbox("🔄 Rafraîchissement auto", True)
    refresh_rate = st.slider("Intervalle (secondes)", 1, 10, 3)
    
    st.caption(f"Dernière màj: {datetime.now().strftime('%H:%M:%S')}")

# Récupération des données
try:
    # Statistiques
    stats = requests.get(f"{API_URL}/api/statistiques", timeout=2).json()
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📊 Total événements", stats['total'])
    with col2:
        st.metric("📅 Aujourd'hui", stats['aujourd_hui'])
    with col3:
        st.metric("🎯 Détections", stats['total'])  # Simplifié
    with col4:
        # Simulation du taux de conformité
        conformite = min(100, 95 + stats['aujourd_hui'] // 10)
        st.metric("✅ Conformité", f"{conformite}%")
    
    # Graphique d'évolution
    events = requests.get(f"{API_URL}/api/evenements?limit=100", timeout=2).json()
    
    if events:
        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Graphique temporel
        st.subheader("📈 Évolution des détections")
        
        # Grouper par heure
        df['heure'] = df['timestamp'].dt.floor('H')
        hourly = df.groupby('heure').size().reset_index(name='count')
        
        if not hourly.empty:
            fig = px.line(hourly, x='heure', y='count', 
                         title="Détections par heure")
            st.plotly_chart(fig, use_container_width=True)
        
        # Derniers événements
        st.subheader("📋 Derniers événements")
        
        df_display = df[['timestamp', 'type', 'description']].head(20).copy()
        df_display['timestamp'] = df_display['timestamp'].dt.strftime('%H:%M:%S %d/%m/%Y')
        df_display.columns = ['Horodatage', 'Type', 'Description']
        
        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Horodatage": st.column_config.TextColumn("Horodatage", width=200),
                "Type": st.column_config.TextColumn("Type", width=150),
                "Description": st.column_config.TextColumn("Description", width=400)
            }
        )
        
        # Statistiques supplémentaires
        st.subheader("📊 Répartition")
        col1, col2 = st.columns(2)
        
        with col1:
            # Camembert des types
            type_counts = df['type'].value_counts().reset_index()
            type_counts.columns = ['Type', 'Nombre']
            if not type_counts.empty:
                fig = px.pie(type_counts, values='Nombre', names='Type')
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Bar chart des heures
            hour_counts = df['timestamp'].dt.hour.value_counts().sort_index()
            st.bar_chart(hour_counts)
            
    else:
        st.info("📭 Aucun événement pour le moment")
        
except Exception as e:
    st.error(f"Erreur de chargement: {e}")
    st.info("💡 Assure-toi que l'API Flask tourne sur http://localhost:5000")

# Rafraîchissement automatique
if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()

# Footer
st.divider()
st.caption("PFE 2025-2026 - AmenAllah Bouaizi & Moslem - Institut Supérieur d'Informatique (ISI)")