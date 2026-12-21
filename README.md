# 🔥 Global Hotspot Monitoring — #30DayMapChallenge (Day 4: Clusters)

An interactive WebGIS dashboard visualizing near real-time global active fire hotspots using satellite detections from **NASA FIRMS (VIIRS S-NPP C2 NRT)**. Built for **#30DayMapChallenge — Day 4: Clusters**.

🌐 **Live Demo:** [https://anddewii.github.io/global-hotspot/](https://anddewii.github.io/global-hotspot/)

---

## ✨ Key Features

- **Dynamic Fire Clustering:** Groups tens of thousands of active fire points into color-coded spatial clusters (yellow → orange → deep red) based on density and Fire Radiative Power (FRP).
- **Multi-Basemap Switcher:** Seamlessly switch between **ESRI Dark Gray Canvas**, **ESRI World Satellite Imagery**, and **OpenStreetMap** without API key restrictions.
- **Spatial Filtering (Continent & Country):** Filter hotspots by continent or specific country with smooth map `flyTo` transitions and a one-click **Reset to Global Extent** button.
- **Interactive Top 10 & Low 10 Chart:** Toggle between the highest and lowest hotspot-detecting countries. Clicking any bar automatically filters and zooms the map to that country.
- **Automated Data Pipeline:** Python ETL script (`process_data.py`) fetches the latest 24-hour global NASA FIRMS CSV feed, resolves exact country names offline via `reverse_geocode`, and outputs optimized GeoJSON and JSON summaries.

---

## 🛠️ Tech Stack

- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Mapping:** [Leaflet.js](https://leafletjs.com/) & [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster)
- **Data Visualization:** [Chart.js](https://www.chartjs.org/)
- **Data Processing (ETL):** Python, `pandas`, `reverse_geocode`
- **Deployment & Automation:** GitHub Pages & GitHub Actions

---

## 📂 Project Structure

```text
global-hotspot/
├── .github/
│   └── workflows/
│       └── update_data.yml     # Automated NASA FIRMS data sync (GitHub Actions)
├── data/
│   ├── firms_sample.csv        # Raw 24h global active fire CSV from NASA FIRMS
│   ├── hotspots.geojson        # Processed hotspot points for Leaflet
│   └── country_summary.json    # Aggregated continent/country stats & Top/Low 10
├── index.html                  # Main WebGIS frontend application


🛰️ Data Source
NASA FIRMS (Fire Information for Resource Management System): Active Fire Data — VIIRS S-NPP C2 Global 24h
├── process_data.py             # Python script to download & process FIRMS data
├── requirements.txt            # Python dependencies
└── README.md
