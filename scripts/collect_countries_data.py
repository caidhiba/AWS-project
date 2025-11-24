# # 📁 scripts/collect_countries_data.py

# import requests
# import pandas as pd
# import os
# from datetime import datetime
# import json

# # ---------------------------------------------------------
# # CONFIGURATION DES CHEMINS (Simulation S3)
# # ---------------------------------------------------------
# PROJECT_ROOT = "air-quality-platform"
# DATA_PATH = os.path.join(PROJECT_ROOT, "data")

# # Chemins pour chaque couche
# RAW_PATH = os.path.join(DATA_PATH, "raw", "countries")
# PROCESSED_PATH = os.path.join(DATA_PATH, "processed", "cleaned", "countries") 
# ANALYTICS_PATH = os.path.join(DATA_PATH, "analytics", "reporting")

# # Créer les dossiers s'ils n'existent pas
# os.makedirs(RAW_PATH, exist_ok=True)
# os.makedirs(PROCESSED_PATH, exist_ok=True)
# os.makedirs(ANALYTICS_PATH, exist_ok=True)

# print("🏗️ Structure de dossiers créée!")

# # ---------------------------------------------------------
# # FONCTION POUR SAUVEGARDER (Simulation upload S3)
# # ---------------------------------------------------------
# def save_to_layer(df, layer_path, file_name, file_type='csv', metadata=None):
#     """Sauvegarde les données dans la bonne couche (simulation S3)"""
    
#     try:
#         full_path = os.path.join(layer_path, file_name)
        
#         if file_type == 'csv':
#             df.to_csv(full_path, index=False)
#         elif file_type == 'parquet':
#             df.to_parquet(full_path, index=False)
#         elif file_type == 'json':
#             df.to_json(full_path, orient='records', indent=2)
        
#         # Sauvegarder les métadonnées
#         if metadata:
#             meta_path = full_path.replace('.csv', '_metadata.json').replace('.parquet', '_metadata.json')
#             with open(meta_path, 'w') as f:
#                 json.dump(metadata, f, indent=2)
        
#         print(f"✅ Fichier sauvegardé: {full_path}")
#         return True
        
#     except Exception as e:
#         print(f"❌ Erreur sauvegarde: {e}")
#         return False

# # ---------------------------------------------------------
# # TON CODE ORIGINAL - Collecte des données
# # ---------------------------------------------------------
# print("🌍 Début de la collecte des données pays...")

# url = "https://restcountries.com/v3.1/all"
# params = {"fields": "name,capital,latlng,region,subregion,population"}
# headers = {"User-Agent": "Mozilla/5.0"}

# response = requests.get(url, headers=headers, params=params)
# if response.status_code != 200:
#     raise Exception(f"Erreur API: {response.status_code} - {response.text}")

# data = response.json()

# countries = []
# for country in data:
#     name = country.get("name", {}).get("common")
#     capital_list = country.get("capital", [])
#     capital = capital_list[0] if capital_list else None
#     latlng = country.get("latlng", [None, None])
#     region = country.get("region")
#     subregion = country.get("subregion")
#     population = country.get("population", 0)

#     countries.append({
#         "country": name,
#         "capital": capital,
#         "latitude": latlng[0],
#         "longitude": latlng[1],
#         "region": region,
#         "subregion": subregion,
#         "population": population
#     })

# df = pd.DataFrame(countries)

# # Filtrer seulement les pays avec une capitale
# df_raw = df[df['capital'].notna() & df['latitude'].notna() & df['longitude'].notna()]

# print(f"✅ {len(df_raw)} pays avec capitales trouvés")

# # ---------------------------------------------------------
# # SAUVEGARDE DANS LES 3 COUCHES
# # ---------------------------------------------------------

# # 1. COUCHE RAW - Données brutes originales
# print("\n📥 Sauvegarde dans la couche RAW...")
# raw_metadata = {
#     "source": "restcountries.com",
#     "collection_date": datetime.now().isoformat(),
#     "records_count": len(df_raw),
#     "format": "csv",
#     "schema": list(df_raw.columns)
# }

# save_to_layer(
#     df_raw, 
#     RAW_PATH, 
#     "countries_base_data.csv", 
#     'csv', 
#     raw_metadata
# )

# # 2. COUCHE PROCESSED - Données nettoyées
# print("\n🔄 Préparation couche PROCESSED...")

# # Nettoyage des données
# df_processed = df_raw.copy()
# df_processed = df_processed.drop_duplicates()
# df_processed = df_processed[df_processed['population'] > 0]  # Enlever populations nulles

# processed_metadata = {
#     "processing_steps": [
#         "Suppression des doublons",
#         "Filtrage population > 0", 
#         "Validation géolocalisation"
#     ],
#     "records_after_cleaning": len(df_processed),
#     "format": "parquet"
# }

# save_to_layer(
#     df_processed,
#     PROCESSED_PATH,
#     "countries_cleaned.parquet",
#     'parquet',
#     processed_metadata
# )

# # 3. COUCHE ANALYTICS - Données enrichies pour analyse
# print("\n📊 Préparation couche ANALYTICS...")

# # Enrichissement : ajouter des catégories
# def categorize_population(pop):
#     if pop > 10000000:
#         return "Grand pays"
#     elif pop > 1000000:
#         return "Moyen pays" 
#     else:
#         return "Petit pays"

# df_analytics = df_processed.copy()
# df_analytics['population_category'] = df_analytics['population'].apply(categorize_population)
# df_analytics['data_source'] = 'restcountries'
# df_analytics['last_updated'] = datetime.now().strftime("%Y-%m-%d")

# analytics_metadata = {
#     "enrichment_fields": ["population_category", "data_source", "last_updated"],
#     "use_cases": ["Dashboard Kibana", "Analyse régionale", "Alertes qualité air"],
#     "format": "parquet"
# }

# save_to_layer(
#     df_analytics,
#     ANALYTICS_PATH, 
#     "countries_analytics.parquet",
#     'parquet',
#     analytics_metadata
# )

# # ---------------------------------------------------------
# # RAPPORT FINAL
# # ---------------------------------------------------------
# print("\n🎉 MISSION ACCOMPLIE !")
# print("📁 Structure de données créée :")
# print(f"   • RAW: {RAW_PATH}/")
# print(f"   • PROCESSED: {PROCESSED_PATH}/")
# print(f"   • ANALYTICS: {ANALYTICS_PATH}/")

# print(f"\n📊 Statistiques :")
# print(f"   • Pays collectés: {len(df)}")
# print(f"   • Pays avec capitales: {len(df_raw)}") 
# print(f"   • Pays après nettoyage: {len(df_processed)}")
# print(f"   • Fichiers générés: 3 + métadonnées")

# print(f"\n📋 Prochaine étape :")
# print(f"   • Intégration avec données météo")
# print(f"   • Connexion aux APIs qualité air")
# print(f"   • Création des dashboards")