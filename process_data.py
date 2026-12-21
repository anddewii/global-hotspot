import os
import urllib.request
import json
import pandas as pd
import reverse_geocode

def run_pipeline():
    output_dir = "data"
    os.makedirs(output_dir, exist_ok=True)
    
    csv_path = os.path.join(output_dir, "firms_sample.csv")
    geojson_path = os.path.join(output_dir, "hotspots.geojson")
    summary_path = os.path.join(output_dir, "country_summary.json")

    # 1. DOWNLOAD GLOBAL FIRMS DATA
    firms_url = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2_Global_24h.csv"
    print("[1/3] Downloading latest global FIRMS data...")
    
    req = urllib.request.Request(
        firms_url, 
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    )

    try:
        with urllib.request.urlopen(req) as response:
            df = pd.read_csv(response)
        df.to_csv(csv_path, index=False)
        print(f"      Downloaded {len(df):,} hotspots.")
    except Exception as e:
        print(f"Download failed: {e}")
        return

    # 2. ACCURATE OFFLINE REVERSE GEOCODING FOR ALL COUNTRIES
    print("[2/3] Resolving exact countries using reverse_geocode...")
    df = df.dropna(subset=['latitude', 'longitude'])

    # Map country codes to Continents
    continent_map = {
        'ID': 'Asia', 'MY': 'Asia', 'TH': 'Asia', 'VN': 'Asia', 'IN': 'Asia', 'CN': 'Asia', 'MM': 'Asia', 'PH': 'Asia', 'PK': 'Asia', 'KH': 'Asia', 'LA': 'Asia', 'JP': 'Asia',
        'BR': 'South America', 'AR': 'South America', 'BO': 'South America', 'PY': 'South America', 'CO': 'South America', 'PE': 'South America', 'VE': 'South America', 'CL': 'South America',
        'CD': 'Africa', 'AO': 'Africa', 'MZ': 'Africa', 'ZM': 'Africa', 'ZW': 'Africa', 'TZ': 'Africa', 'NG': 'Africa', 'MG': 'Africa', 'ZA': 'Africa', 'KE': 'Africa', 'CG': 'Africa',
        'US': 'North America', 'CA': 'North America', 'MX': 'North America', 'GT': 'North America', 'HN': 'North America',
        'AU': 'Oceania', 'NZ': 'Oceania', 'PG': 'Oceania',
        'RU': 'Europe', 'UA': 'Europe', 'ES': 'Europe', 'PT': 'Europe', 'IT': 'Europe', 'GR': 'Europe', 'FR': 'Europe', 'DE': 'Europe'
    }

    # Batch geocode coordinates
    coords = list(zip(df['latitude'], df['longitude']))
    locations = reverse_geocode.search(coords)

    countries = []
    continents = []
    for loc in locations:
        c_name = loc.get('country', 'Unknown')
        c_code = loc.get('country_code', '')
        cont = continent_map.get(c_code, 'Other')
        countries.append(c_name)
        continents.append(cont)

    df['country'] = countries
    df['continent'] = continents

    # Filter out Unknown / Ocean points if any
    df = df[df['country'] != 'Unknown']

    # Compute Country Centers dynamically from average coordinates
    country_stats = df.groupby('country').agg({
        'latitude': 'mean',
        'longitude': 'mean',
        'confidence': 'count'
    }).rename(columns={'confidence': 'count'})

    country_centers = {
        name: [round(row['latitude'], 4), round(row['longitude'], 4), 5]
        for name, row in country_stats.iterrows()
    }

    continent_centers = {
        "Asia": [20.0, 90.0, 3],
        "Africa": [2.0, 22.0, 3],
        "South America": [-15.0, -60.0, 3],
        "North America": [45.0, -100.0, 3],
        "Oceania": [-25.0, 135.0, 4],
        "Europe": [54.0, 30.0, 3],
        "Other": [15.0, 10.0, 2]
    }

    # Continent Counts
    continent_counts = df['continent'].value_counts().to_dict()

    # Ranking: Top 10 and Low 10
    country_counts_series = df['country'].value_counts()
    top_10 = country_counts_series.head(10).reset_index()
    top_10.columns = ['country', 'count']

    # Low 10 (excluding 0 count)
    low_10 = country_counts_series.tail(10).reset_index()
    low_10.columns = ['country', 'count']

    # Countries list per continent
    country_by_continent = {}
    for continent in df['continent'].unique():
        c_list = sorted(df[df['continent'] == continent]['country'].unique().tolist())
        country_by_continent[continent] = c_list

    summary_data = {
        "continents": continent_counts,
        "continent_centers": continent_centers,
        "country_centers": country_centers,
        "country_by_continent": country_by_continent,
        "top_10": {
            "countries": top_10['country'].tolist(),
            "counts": top_10['count'].tolist()
        },
        "low_10": {
            "countries": low_10['country'].tolist(),
            "counts": low_10['count'].tolist()
        }
    }

    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, indent=2)

    # 3. EXPORT GEOJSON
    print("[3/3] Generating GeoJSON points...")
    sample_df = df if len(df) <= 40000 else df.sample(n=40000, random_state=42)

    features = []
    for _, row in sample_df.iterrows():
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(row['longitude']), float(row['latitude'])]
            },
            "properties": {
                "country": row['country'],
                "continent": row['continent'],
                "frp": float(row.get('frp', 0.0)),
                "date": str(row.get('acq_date', ''))
            }
        })

    geojson_data = {
        "type": "FeatureCollection",
        "features": features
    }

    with open(geojson_path, 'w', encoding='utf-8') as f:
        json.dump(geojson_data, f)

    print("\n✓ Processing completed! All real country names are properly mapped.")

if __name__ == "__main__":
    run_pipeline()