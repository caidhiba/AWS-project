# scripts/2_clean_and_process.py
import pandas as pd
import os
from datetime import datetime
import json

print("🚀 DÉBUT TRAITEMENT ET NETTOYAGE")

# ---------------------------------------------------------
# CONFIGURATION CHEMINS
# ---------------------------------------------------------
PROJECT_ROOT = "C:/Users/admin/air-quality-platform"

# Chemins d'entrée/sortie
RAW_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "countries", "countries_raw_data.csv")
PROCESSED_PATH = os.path.join(PROJECT_ROOT, "data", "processed", "cleaned", "countries")
ANALYTICS_PATH = os.path.join(PROJECT_ROOT, "data", "analytics", "reporting")

# Créer dossiers de sortie
os.makedirs(PROCESSED_PATH, exist_ok=True)
os.makedirs(ANALYTICS_PATH, exist_ok=True)

# ---------------------------------------------------------
# CHARGEMENT DONNÉES RAW
# ---------------------------------------------------------
print("📥 Chargement des données RAW...")
df_raw = pd.read_csv(RAW_PATH)
print(f"✅ {len(df_raw)} pays chargés depuis RAW")

# Aperçu des données brutes
print("\n📊 APERÇU DONNÉES RAW:")
print(df_raw.head(3))
print(f"Colonnes: {list(df_raw.columns)}")

# ---------------------------------------------------------
# NETTOYAGE - COUCHE PROCESSED
# ---------------------------------------------------------
print("\n🔄 DÉBUT NETTOYAGE - COUCHE PROCESSED")

# 1. Supprimer les doublons
df_processed = df_raw.copy()
initial_count = len(df_processed)

df_processed = df_processed.drop_duplicates()
after_dedup = len(df_processed)
print(f"   • Doublons supprimés: {initial_count - after_dedup}")

# 2. Filtrer les populations valides
df_processed = df_processed[df_processed['population'] > 0]
after_pop_filter = len(df_processed)
print(f"   • Populations nulles supprimées: {after_dedup - after_pop_filter}")

# 3. Valider les coordonnées géographiques
df_processed = df_processed[
    (df_processed['latitude'] >= -90) & (df_processed['latitude'] <= 90) &
    (df_processed['longitude'] >= -180) & (df_processed['longitude'] <= 180)
]
after_geo_filter = len(df_processed)
print(f"   • Coordonnées invalides supprimées: {after_pop_filter - after_geo_filter}")

# 4. Ajouter un identifiant unique
df_processed['country_id'] = range(1, len(df_processed) + 1)

# 5. Réorganiser les colonnes
df_processed = df_processed[[
    'country_id', 'country', 'capital', 'latitude', 'longitude', 
    'region', 'subregion', 'population'
]]

print(f"✅ Nettoyage terminé: {after_geo_filter} pays restants")
print("📊 APERÇU DONNÉES PROCESSED:")
print(df_processed.head(3))

# ---------------------------------------------------------
# SAUVEGARDE COUCHE PROCESSED (CSV au lieu de Parquet)
# ---------------------------------------------------------
processed_file = "countries_processed.csv"
processed_full_path = os.path.join(PROCESSED_PATH, processed_file)

df_processed.to_csv(processed_full_path, index=False)

# Métadonnées processed
processed_metadata = {
    "couche": "PROCESSED",
    "traitements_appliques": [
        "Suppression des doublons",
        "Filtrage population > 0",
        "Validation coordonnées géographiques",
        "Ajout identifiant unique",
        "Réorganisation colonnes"
    ],
    "statistiques_nettoyage": {
        "pays_initiaux": initial_count,
        "doublons_supprimes": initial_count - after_dedup,
        "populations_invalides": after_dedup - after_pop_filter,
        "coordonnees_invalides": after_pop_filter - after_geo_filter,
        "pays_finaux": after_geo_filter
    },
    "date_traitement": datetime.now().isoformat(),
    "format": "csv"
}

processed_metadata_file = "countries_processed_metadata.json"
processed_metadata_path = os.path.join(PROCESSED_PATH, processed_metadata_file)

with open(processed_metadata_path, 'w', encoding='utf-8') as f:
    json.dump(processed_metadata, f, indent=2, ensure_ascii=False)

print("📥 COUCHE PROCESSED TERMINÉE")
print(f"   • Fichier: {processed_file}")
print(f"   • Métadonnées: {processed_metadata_file}")

# ---------------------------------------------------------
# ENRICHISSEMENT - COUCHE ANALYTICS
# ---------------------------------------------------------
print("\n📊 DÉBUT ENRICHISSEMENT - COUCHE ANALYTICS")

df_analytics = df_processed.copy()

# 1. Catégorisation population
def categorize_population(pop):
    if pop > 50000000:
        return "Très grand pays"
    elif pop > 10000000:
        return "Grand pays"
    elif pop > 1000000:
        return "Moyen pays" 
    else:
        return "Petit pays"

df_analytics['population_category'] = df_analytics['population'].apply(categorize_population)

# 2. Indice de développement (simulé basé sur la population)
df_analytics['development_index'] = (df_analytics['population'] / 1000000).round(2)

# 3. Hémisphère
df_analytics['hemisphere'] = df_analytics['latitude'].apply(
    lambda x: 'Nord' if x >= 0 else 'Sud'
)

# 4. Informations de traitement
df_analytics['data_source'] = 'restcountries_v1'
df_analytics['processing_date'] = datetime.now().strftime("%Y-%m-%d")
df_analytics['data_quality_score'] = 0.95  # Score simulé

# 5. Continent simplifié
continent_mapping = {
    'Europe': 'Europe',
    'Asia': 'Asie', 
    'Africa': 'Afrique',
    'Americas': 'Amériques',
    'Oceania': 'Océanie'
}
df_analytics['continent'] = df_analytics['region'].map(continent_mapping)

print("✅ Enrichissement terminé")
print(f"   • Nouvelles colonnes: {list(df_analytics.columns)}")
print("📊 APERÇU DONNÉES ANALYTICS:")
print(df_analytics.head(3))

# ---------------------------------------------------------
# SAUVEGARDE COUCHE ANALYTICS (CSV au lieu de Parquet)
# ---------------------------------------------------------
analytics_file = "countries_analytics.csv"
analytics_full_path = os.path.join(ANALYTICS_PATH, analytics_file)

df_analytics.to_csv(analytics_full_path, index=False)

# Métadonnées analytics
analytics_metadata = {
    "couche": "ANALYTICS",
    "enrichissements_ajoutes": [
        "Catégorisation population",
        "Indice de développement",
        "Hémisphère",
        "Continent simplifié", 
        "Score qualité données",
        "Métadonnées traitement"
    ],
    "utilisation_prevue": [
        "Dashboards Kibana",
        "Analyse régionale qualité air",
        "Cartes heatmaps",
        "Alertes pollution",
        "Corrélations météo/pollution"
    ],
    "colonnes_analytics": list(df_analytics.columns),
    "date_creation": datetime.now().isoformat(),
    "format": "csv"
}

analytics_metadata_file = "countries_analytics_metadata.json"
analytics_metadata_path = os.path.join(ANALYTICS_PATH, analytics_metadata_file)

with open(analytics_metadata_path, 'w', encoding='utf-8') as f:
    json.dump(analytics_metadata, f, indent=2, ensure_ascii=False)

print("📥 COUCHE ANALYTICS TERMINÉE")
print(f"   • Fichier: {analytics_file}")
print(f"   • Métadonnées: {analytics_metadata_file}")

# ---------------------------------------------------------
# RAPPORT FINAL
# ---------------------------------------------------------
print("\n🎉 TRAITEMENT TERMINÉ - 3 COUCHES CRÉÉES")
print("=" * 50)
print("📁 STRUCTURE COMPLÈTE:")
print(f"   • RAW: {PROJECT_ROOT}/data/raw/countries/")
print(f"       └── countries_raw_data.csv")
print(f"   • PROCESSED: {PROJECT_ROOT}/data/processed/cleaned/countries/")
print(f"       └── countries_processed.csv") 
print(f"   • ANALYTICS: {PROJECT_ROOT}/data/analytics/reporting/")
print(f"       └── countries_analytics.csv")

print(f"\n📊 STATISTIQUES FINALES:")
print(f"   • Pays initiaux: {initial_count}")
print(f"   • Pays après nettoyage: {after_geo_filter}")
print(f"   • Taux de conservation: {(after_geo_filter/initial_count)*100:.1f}%")

print(f"\n🔍 ÉVOLUTION DES DONNÉES:")
print(f"   • Colonnes RAW: {len(df_raw.columns)} → {list(df_raw.columns)}")
print(f"   • Colonnes PROCESSED: {len(df_processed.columns)} → {list(df_processed.columns)}") 
print(f"   • Colonnes ANALYTICS: {len(df_analytics.columns)} → {list(df_analytics.columns)}")

print(f"\n🌍 RÉPARTITION GÉOGRAPHIQUE:")
for region, count in df_analytics['region'].value_counts().items():
    print(f"   • {region}: {count} pays")

print(f"\n📈 CATÉGORIES POPULATION:")  
for category, count in df_analytics['population_category'].value_counts().items():
    print(f"   • {category}: {count} pays")

print("\n✅ Toutes les couches sont maintenant créées!")
print("🚀 Prochaine étape: Intégration avec les données météo!")