import ee
import geemap

# Initialise the Earth Engine API
ee.Initialize()
Map = geemap.Map()

# ── Area of Interest ─────────────────────────────────────────────────────────
kanpur = (ee.FeatureCollection('FAO/GAUL/2015/level2')
          .filter(ee.Filter.eq('ADM1_NAME', 'Uttar Pradesh'))
          .filter(ee.Filter.eq('ADM2_NAME', 'Kanpur Nagar')))
aoi = kanpur.geometry()
Map.centerObject(aoi, 11)

# ── MODIS MAIAC AOD (MCD19A2) ────────────────────────────────────────────────
aod_collection = (ee.ImageCollection('MODIS/061/MCD19A2_GRANULES')
                  .filterBounds(aoi)
                  .filterDate('2023-01-01', '2023-12-31')
                  .select('Optical_Depth_047'))

# Apply scale factor of 0.001
aod_scaled = aod_collection.map(
    lambda img: img.multiply(0.001).copyProperties(img, img.propertyNames())
)
aod_annual = aod_scaled.mean().clip(aoi).rename('AOD_047')

# ── Sentinel-5P TROPOMI NO2 (Offline Collection) ─────────────────────────────
no2_collection = (ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_NO2')
                  .filterBounds(aoi)
                  .filterDate('2023-01-01', '2023-12-31')
                  .select('NO2_column_number_density'))

# Convert mol/m² to µmol/m² for readability
no2_annual = no2_collection.mean().multiply(1e6).clip(aoi).rename('NO2_umol_m2')

# ── Seasonal AOD Statistics ───────────────────────────────────────────────────
seasons = {
    'Winter':       ('2023-01-01', '2023-03-01'),
    'Summer':       ('2023-03-01', '2023-07-01'),
    'Monsoon':      ('2023-07-01', '2023-10-01'),
    'Post_Monsoon': ('2023-10-01', '2023-12-31'),
}

for season, (start, end) in seasons.items():
    aod_season = aod_scaled.filterDate(start, end).mean().clip(aoi)
    mean_val = aod_season.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=aoi,
        scale=1000,
        maxPixels=1e13
    )
    print(f'{season} Mean AOD:', mean_val.getInfo())

# ── Annual AOD Statistics ─────────────────────────────────────────────────────
aod_stats = aod_annual.reduceRegion(
    reducer=ee.Reducer.mean().combine(ee.Reducer.max(), sharedInputs=True),
    geometry=aoi,
    scale=1000,
    maxPixels=1e13
)
print('Annual AOD Stats:', aod_stats.getInfo())

# ── Visualisation ─────────────────────────────────────────────────────────────
Map.addLayer(aod_annual, {
    'min': 0, 'max': 2.0,
    'palette': ['#00ff00', '#ffff00', '#ff8000', '#ff0000', '#800000']
}, 'Annual Mean AOD 2023')

Map.addLayer(no2_annual, {
    'min': 0, 'max': 150,
    'palette': ['#ffffff', '#ffffb2', '#fecc5c', '#fd8d3c', '#e31a1c']
}, 'Annual Mean NO2 (µmol/m²)')

Map.addLayer(kanpur.style(color='#000000', fillColor='00000000', width=1.5),
             {}, 'Kanpur Nagar Boundary')

# ── Export ────────────────────────────────────────────────────────────────────
geemap.ee_export_image_to_drive(
    aod_annual,
    description='Kanpur_AOD_Annual_2023',
    folder='GEE_Exports',
    scale=1000,
    region=aoi,
    maxPixels=1e13
)

geemap.ee_export_image_to_drive(
    no2_annual,
    description='Kanpur_NO2_Annual_2023',
    folder='GEE_Exports',
    scale=3500,
    region=aoi,
    maxPixels=1e13
)

# Display the interactive map
Map
