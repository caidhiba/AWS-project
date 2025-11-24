
# scripts/1_collect_raw_data.py
import requests
import pandas as pd
import os
from datetime import datetime
import json

print("🚀 DÉBUT COLLECTE DONNÉES BRUTES")

# ---------------------------------------------------------
# CONFIGURATION CHEMINS
# ---------------------------------------------------------
PROJECT_ROOT = "C:/Users/admin/air-quality-platform"
RAW_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "countries")

# Créer dossier RAW
os.makedirs(RAW_PATH, exist_ok=True)

# ---------------------------------------------------------
# COLLECTE DONNÉES BRUTES (RAW)
# ---------------------------------------------------------
print("🌍 Collecte des données depuis l'API RestCountries...")

url = "https://restcountries.com/v3.1/all"
params = {"fields": "name,capital,latlng,region,subregion,population"}
headers = {"User-Agent": "Mozilla/5.0"}

response = requests.get(url, headers=headers, params=params)
if response.status_code != 200:
    raise Exception(f"Erreur API: {response.status_code} - {response.text}")

data = response.json()

countries = []
for country in data:
    name = country.get("name", {}).get("common")
    capital_list = country.get("capital", [])
    capital = capital_list[0] if capital_list else None
    latlng = country.get("latlng", [None, None])
    region = country.get("region")
    subregion = country.get("subregion")
    population = country.get("population", 0)

    countries.append({
        "country": name,
        "capital": capital,
        "latitude": latlng[0],
        "longitude": latlng[1],
        "region": region,
        "subregion": subregion,
        "population": population
    })

df_raw = pd.DataFrame(countries)

# Filtrer seulement les pays avec une capitale
df_raw = df_raw[df_raw['capital'].notna() & df_raw['latitude'].notna() & df_raw['longitude'].notna()]

print(f"✅ {len(df_raw)} pays avec capitales trouvés")

# ---------------------------------------------------------
# SAUVEGARDE COUCHE RAW
# ---------------------------------------------------------
raw_file = "countries_raw_data.csv"
raw_full_path = os.path.join(RAW_PATH, raw_file)

df_raw.to_csv(raw_full_path, index=False)

# Métadonnées
metadata = {
    "couche": "RAW",
    "source": "restcountries.com",
    "date_collecte": datetime.now().isoformat(),
    "nombre_pays": len(df_raw),
    "description": "Données brutes directement de l'API"
}

metadata_file = "countries_raw_metadata.json"
metadata_path = os.path.join(RAW_PATH, metadata_file)

with open(metadata_path, 'w', encoding='utf-8') as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)

print("📥 COUCHE RAW TERMINÉE")
print(f"   • Fichier données: {raw_file}")
print(f"   • Métadonnées: {metadata_file}")
print(f"   • Emplacement: {RAW_PATH}")

# Aperçu des données
print("\n📊 APERÇU DONNÉES RAW:")
print(df_raw.head(10))