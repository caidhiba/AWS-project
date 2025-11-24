



# scripts/3_air_quality_analysis.py - VERSION FINALE CORRIGÉE
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime, timedelta
import random

print("🌍 ANALYSE QUALITÉ AIR PAR RÉGION")

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
PROJECT_ROOT = "C:/Users/admin/air-quality-platform"
COUNTRIES_PATH = os.path.join(PROJECT_ROOT, "data", "analytics", "reporting", "countries_analytics.csv")
ANALYSIS_OUTPUT = os.path.join(PROJECT_ROOT, "data", "analytics", "reporting")

# Créer dossier de sortie
os.makedirs(ANALYSIS_OUTPUT, exist_ok=True)

# ---------------------------------------------------------
# CHARGEMENT ET NETTOYAGE DONNÉES PAYS
# ---------------------------------------------------------
print("📥 Chargement des données pays...")
df_countries = pd.read_csv(COUNTRIES_PATH)

# Nettoyer les données manquantes
print("🔄 Nettoyage des données manquantes...")

# Remplir les continents manquants basés sur la région
region_to_continent = {
    'Europe': 'Europe',
    'Asia': 'Asie', 
    'Africa': 'Afrique',
    'Americas': 'Amériques',
    'Oceania': 'Océanie'
}

df_countries['continent'] = df_countries['continent'].fillna(
    df_countries['region'].map(region_to_continent)
)

# Supprimer les pays sans continent ni région
initial_count = len(df_countries)
df_countries = df_countries.dropna(subset=['continent'])
cleaned_count = len(df_countries)

print(f"✅ {cleaned_count} pays après nettoyage ({initial_count - cleaned_count} supprimés)")

# Aperçu des données
print("\n📊 RÉPARTITION PAR CONTINENT:")
continent_stats = df_countries['continent'].value_counts()
for continent, count in continent_stats.items():
    print(f"   • {continent}: {count} pays")

# ---------------------------------------------------------
# SIMULATION DONNÉES QUALITÉ AIR
# ---------------------------------------------------------
print("\n🌫️ Simulation des données qualité air...")

# Niveaux de pollution moyens par continent (en μg/m³ PM2.5)
pollution_levels = {
    'Asie': {'min': 25, 'max': 80},
    'Afrique': {'min': 15, 'max': 45},
    'Europe': {'min': 8, 'max': 25},
    'Amériques': {'min': 10, 'max': 35},
    'Océanie': {'min': 5, 'max': 15}
}

# Générer des données de pollution réalistes par pays
air_quality_data = []

for _, country in df_countries.iterrows():
    continent = country['continent']
    
    if continent not in pollution_levels:
        continue
    
    # Niveau de pollution basé sur le continent et la population
    base_pollution = random.uniform(
        pollution_levels[continent]['min'],
        pollution_levels[continent]['max']
    )
    
    # Ajustement basé sur la population
    population_factor = min(country['population'] / 100000000, 2.0)
    adjusted_pollution = base_pollution * (1 + population_factor * 0.3)
    
    # Générer des données pour les 30 derniers jours
    for days_ago in range(30):
        date = datetime.now() - timedelta(days=days_ago)
        
        # Variation quotidienne
        daily_variation = random.uniform(0.8, 1.2)
        daily_pollution = adjusted_pollution * daily_variation
        
        # Catégorie AQI
        if daily_pollution <= 12:
            aqi_category = "Bon"
            health_alert = False
        elif daily_pollution <= 35.4:
            aqi_category = "Modéré"
            health_alert = False
        elif daily_pollution <= 55.4:
            aqi_category = "Mauvais"
            health_alert = True
        else:
            aqi_category = "Très mauvais"
            health_alert = True
        
        air_quality_data.append({
            'country': country['country'],
            'capital': country['capital'],
            'continent': continent,
            'region': country['region'],
            'population_category': country['population_category'],
            'date': date.strftime('%Y-%m-%d'),
            'pm25': round(daily_pollution, 2),
            'pm10': round(daily_pollution * 1.5, 2),
            'aqi_category': aqi_category,
            'health_alert': health_alert,
            'latitude': country['latitude'],
            'longitude': country['longitude']
        })

df_air_quality = pd.DataFrame(air_quality_data)
print(f"✅ {len(df_air_quality)} enregistrements qualité air générés")

# ---------------------------------------------------------
# ANALYSES PRINCIPALES
# ---------------------------------------------------------

print("\n📈 ANALYSE 1 - POLLUTION PAR CONTINENT")
continent_analysis = df_air_quality.groupby('continent').agg({
    'pm25': ['mean', 'max', 'min'],
    'health_alert': 'mean',
    'country': 'nunique'
}).round(2)

continent_analysis.columns = ['pm25_moyen', 'pm25_max', 'pm25_min', 'taux_alertes', 'nb_pays']
continent_analysis['taux_alertes'] = (continent_analysis['taux_alertes'] * 100).round(1)

continent_sorted = continent_analysis.sort_values('pm25_moyen', ascending=False)
for continent, row in continent_sorted.iterrows():
    print(f"   • {continent}: {row['pm25_moyen']} μg/m³ PM2.5")

print("\n👥 ANALYSE 2 - IMPACT DE LA POPULATION")
population_analysis = df_air_quality.groupby('population_category').agg({
    'pm25': 'mean',
    'health_alert': 'mean',
    'country': 'nunique'
}).round(2)

population_analysis['taux_alertes'] = (population_analysis['health_alert'] * 100).round(1)

for category, row in population_analysis.iterrows():
    print(f"   • {category}: {row['pm25']} μg/m³ PM2.5")

print("\n🔥 TOP 10 PAYS LES PLUS POLLUÉS")
top_polluted = df_air_quality.groupby(['country', 'continent']).agg({
    'pm25': 'mean',
    'health_alert': 'mean'
}).round(2).nlargest(10, 'pm25')

for (country, continent), row in top_polluted.iterrows():
    print(f"   • {country} ({continent}): {row['pm25']} μg/m³")

# ---------------------------------------------------------
# SAUVEGARDE SIMPLIFIÉE
# ---------------------------------------------------------
print("\n💾 SAUVEGARDE DES RÉSULTATS...")

# 1. Données qualité air détaillées
df_air_quality.to_csv(os.path.join(ANALYSIS_OUTPUT, "air_quality_detailed.csv"), index=False)
print("✅ Données détaillées: air_quality_detailed.csv")

# 2. Résumé par continent
continent_analysis.reset_index().to_csv(os.path.join(ANALYSIS_OUTPUT, "pollution_by_continent.csv"), index=False)
print("✅ Analyse continents: pollution_by_continent.csv")

# 3. Résumé par population
population_analysis.reset_index().to_csv(os.path.join(ANALYSIS_OUTPUT, "pollution_by_population.csv"), index=False)
print("✅ Analyse population: pollution_by_population.csv")

# 4. Résumé simplifié par pays
country_summary = df_air_quality.groupby('country').agg({
    'pm25': 'mean',
    'continent': 'first',
    'population_category': 'first'
}).reset_index().round(2)

country_summary.to_csv(os.path.join(ANALYSIS_OUTPUT, "countries_pollution_summary.csv"), index=False)
print("✅ Résumé pays: countries_pollution_summary.csv")

# 5. Métadonnées
analysis_metadata = {
    "analyse": "Qualité air par région",
    "date_analyse": datetime.now().isoformat(),
    "nombre_pays": cleaned_count,
    "nombre_mesures": len(df_air_quality),
    "moyenne_mondiale": round(df_air_quality['pm25'].mean(), 2),
    "continent_plus_pollue": continent_sorted.index[0],
    "continent_moins_pollue": continent_sorted.index[-1]
}

with open(os.path.join(ANALYSIS_OUTPUT, "air_quality_analysis_metadata.json"), 'w', encoding='utf-8') as f:
    json.dump(analysis_metadata, f, indent=2, ensure_ascii=False)
print("✅ Métadonnées: air_quality_analysis_metadata.json")

# ---------------------------------------------------------
# RAPPORT FINAL
# ---------------------------------------------------------
print("\n🎉 ANALYSE TERMINÉE - RAPPORT FINAL")
print("=" * 50)
print("📊 RÉSULTATS CLÉS:")
print(f"   • Moyenne mondiale: {df_air_quality['pm25'].mean():.1f} μg/m³ PM2.5")
print(f"   • Continent le plus pollué: {continent_sorted.index[0]}")
print(f"   • Continent le moins pollué: {continent_sorted.index[-1]}")
print(f"   • Pays le plus pollué: {top_polluted.index[0][0]}")
print(f"   • Alertes santé: {(df_air_quality['health_alert'].mean() * 100):.1f}% des mesures")

print(f"\n📁 FICHIERS CRÉÉS:")
print("   • air_quality_detailed.csv")
print("   • pollution_by_continent.csv") 
print("   • pollution_by_population.csv")
print("   • countries_pollution_summary.csv")
print("   • air_quality_analysis_metadata.json")

print(f"\n🚀 PROCHAINES ÉTAPES:")
print("   • Intégration données météo réelles")
print("   • Connexion API qualité air (OpenAQ)")
print("   • Création dashboards interactifs")