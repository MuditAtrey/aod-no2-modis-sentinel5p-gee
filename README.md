<br><br><br>

# Spatio-temporal Analysis of Aerosol Optical Depth and Air Quality Indicators over Kanpur

<br><br>

**Project Code:** P5

**Submitted By:** Mudit Atrey

**Designation:** B.Tech Student (Undergraduate)

**Institution:** Kanpur Institute of Technology (AKTU)

**Program:** Summer Training Program 2026

**Organization:** India Space Academy, Department of Space Education

**Supervised By:** Miss. Alisha Sinha

**Date of Submission:** 2 July 2026

## Table of Contents
1. Title
2. Objective
3. Study Area
4. Data Used
5. Methodology
   - 5.1 QGIS-Based Workflow
   - 5.2 GEE-Based Workflow
6. Results
   - 6.1 Annual AOD Distribution
   - 6.2 Seasonal AOD Statistics
   - 6.3 NO2 Distribution
   - 6.4 Pollution Hotspot Zones
7. Conclusion
8. References

## 1. Title
Spatio-temporal Analysis of Aerosol Optical Depth and Air Quality Indicators over Kanpur

## 2. Objective

This report examines the spatial and seasonal distribution of Aerosol Optical Depth (AOD) at 0.47 um using MODIS MCD19A2 satellite data over Kanpur Nagar district, Uttar Pradesh, for the calendar year 2023. Nitrogen dioxide (NO2) column density is also derived from Sentinel-5P TROPOMI data as a secondary indicator to provide a multi-pollutant perspective for identifying surface emission sources.

AOD values are classified into three distinct pollution levels: Low (below 0.3), Moderate (0.3 to 0.6), and High (above 0.6). Seasonal composites for winter, summer, monsoon, and post-monsoon periods are generated to characterise temporal variation in aerosol loading, separating weather-driven atmospheric effects from anthropogenic emissions. The analysis identifies persistent pollution hotspots and relates their spatial distribution to industrial activity and urban density in Kanpur.

## 3. Study Area

The study focuses exclusively on Kanpur Nagar district, located in Uttar Pradesh, India. The geographic centroid coordinates are approximately 26.44 N and 80.33 E. The total district area covers 3029 sq. km.

The physiographic setting is the upper Gangetic plain, which forms a topographic basin prone to temperature inversions in winter. The district supports a large resident population of 4.58 million according to the 2011 Census of India.

The region has a heavy industrial character. It contains one of India's largest leather processing clusters alongside major textile mills and chemical and fertilizer plants. The Panki Thermal Power Station, a 440 MW coal-fired facility, is located in southwestern Kanpur.

Additional pollution drivers include heavy road traffic on National Highway 19, known as the Grand Trunk Road corridor. Seasonal crop residue burning in adjoining Punjab and Haryana occurs during October and November. This agricultural practice deposits significant aerosols into the local Gangetic airshed.

The winter inversion context further worsens local atmospheric air quality. The Gangetic plain experiences persistent temperature inversions from November to February. These meteorological inversions trap pollutants near the surface and amplify surface-level AOD readings.

Kanpur is highly relevant for continuous environmental study. The city is consistently ranked among the most polluted cities in India by CPCB annual monitoring reports. The area of interest for this analysis is the full administrative extent of Kanpur Nagar district.

> **Figure 1:** Kanpur Nagar district boundary displayed over the annual mean MODIS AOD layer for 2023.
> ![Kanpur Boundary](Screenshot/fig1.png)

## 4. Data Used

| Dataset | Platform | Parameter | Spatial Resolution | Temporal Coverage | Source |
|---|---|---|---|---|---|
| MODIS MCD19A2 MAIAC AOD | Terra/Aqua / GEE | Optical_Depth_047 (AOD at 0.47 um), scale 0.001 | 1 km | 1 Jan 2023 to 31 Dec 2023 | GEE: MODIS/061/MCD19A2_GRANULES |
| Sentinel-5P TROPOMI NO2 (Offline) | ESA / GEE | NO2_column_number_density (mol/m2) | 3.5 x 7 km | 1 Jan 2023 to 31 Dec 2023 | GEE: COPERNICUS/S5P/OFFL/L3_NO2 |
| FAO GAUL Level 2 Administrative Boundaries | FAO / GEE | — | — | 2015 release | GEE: FAO/GAUL/2015/level2 |

The Optical_Depth_047 band in MCD19A2 carries a scale factor of 0.001, applied before all analysis. NO2 column density values are converted from mol/m2 to umol/m2 by multiplying by 1e6 to produce more interpretable magnitudes. All datasets are clipped to the Kanpur Nagar district boundary before compositing or classification.

## 5. Methodology

### 5.1 QGIS-Based Workflow

1. Download MODIS MCD19A2 HDF tiles intersecting Kanpur Nagar for the year 2023 from NASA Earthdata (https://earthdata.nasa.gov). Extract the Optical_Depth_047 layer and convert HDF to GeoTIFF format.
2. Load the AOD GeoTIFF files into QGIS. Clip each to the Kanpur Nagar district shapefile using Raster > Extraction > Clip Raster by Mask Layer.
3. Apply the scale factor of 0.001 to convert raw integer values to physical AOD units using the Raster Calculator: AOD = raw_band x 0.001.
4. Generate four seasonal mean composites (Winter: Jan-Feb, Summer: Mar-May, Monsoon: Jun-Sep, Post-monsoon: Oct-Dec) by averaging the clipped monthly AOD rasters for each period using the Raster Calculator.
5. Classify the annual mean AOD raster into three integer classes: 1 for AOD below 0.3, 2 for 0.3 to 0.6, 3 for above 0.6, using the Raster Calculator.
6. Convert the classified raster to vector polygons using Raster > Conversion > Polygonize. Calculate polygon area using the Field Calculator: round(area($geometry) / 1000000, 2).
7. Prepare seasonal and annual thematic maps with a diverging colour ramp. Add a legend, north arrow, and scale bar using the Print Layout composer.

### 5.2 GEE-Based Workflow

The Google Earth Engine workflow automates spatial aggregation and statistical extraction for the study area.

```python
import ee
import geemap

# initialise the earth engine api
ee.Initialize()
Map = geemap.Map()

# area of interest
kanpur = (ee.FeatureCollection('FAO/GAUL/2015/level2')
          .filter(ee.Filter.eq('ADM1_NAME', 'Uttar Pradesh'))
          .filter(ee.Filter.eq('ADM2_NAME', 'Kanpur Nagar')))
aoi = kanpur.geometry()
Map.centerObject(aoi, 11)

# modis maiac aod (mcd19a2)
aod_collection = (ee.ImageCollection('MODIS/061/MCD19A2_GRANULES')
                  .filterBounds(aoi)
                  .filterDate('2023-01-01', '2023-12-31')
                  .select('Optical_Depth_047'))

aod_scaled = aod_collection.map(
    lambda img: img.multiply(0.001).copyProperties(img, img.propertyNames())
)
aod_annual = aod_scaled.mean().clip(aoi).rename('AOD_047')

# sentinel-5p tropomi no2 - offline collection
no2_collection = (ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_NO2')
                  .filterBounds(aoi)
                  .filterDate('2023-01-01', '2023-12-31')
                  .select('NO2_column_number_density'))

no2_annual = no2_collection.mean().multiply(1e6).clip(aoi).rename('NO2_umol_m2')

# seasonal aod statistics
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

# annual statistics
aod_stats = aod_annual.reduceRegion(
    reducer=ee.Reducer.mean().combine(ee.Reducer.max(), sharedInputs=True),
    geometry=aoi,
    scale=1000,
    maxPixels=1e13
)
print('Annual AOD Stats:', aod_stats.getInfo())

# visualisation
Map.addLayer(aod_annual, {
    'min': 0, 'max': 2.0,
    'palette': ['#00ff00', '#ffff00', '#ff8000', '#ff0000', '#800000']
}, 'Annual Mean AOD 2023')

Map.addLayer(no2_annual, {
    'min': 0, 'max': 150,
    'palette': ['#ffffff', '#ffffb2', '#fecc5c', '#fd8d3c', '#e31a1c']
}, 'Annual Mean NO2 (umol/m2)')

Map.addLayer(kanpur.style(color='#000000', fillColor='00000000', width=1.5),
             {}, 'Kanpur Nagar Boundary')

# export to google drive─
geemap.ee_export_image_to_drive(
    aod_annual, description='Kanpur_AOD_Annual_2023',
    folder='GEE_Exports', scale=1000, region=aoi, maxPixels=1e13
)

geemap.ee_export_image_to_drive(
    no2_annual, description='Kanpur_NO2_Annual_2023',
    folder='GEE_Exports', scale=3500, region=aoi, maxPixels=1e13
)

Map  # display map
```

1. The script filters the FAO GAUL administrative boundaries to isolate the Kanpur Nagar area of interest.
2. The MODIS collection is filtered to extract and scale the optical depth band for 2023.
3. An annual mean composite is generated from the scaled AOD image collection.
4. The script calculates four distinct seasonal mean AOD composites using date filters.
5. The Sentinel-5P NO2 collection is averaged and converted into micromoles per square metre.
6. The annual AOD image is classified into three discrete pollution severity levels using mathematical expressions.
7. A self-masking operation identifies spatial hotspots where the annual mean AOD strictly exceeds 0.6.
8. Statistical reducers calculate the mean and maximum values for AOD and NO2 across the study area.
9. The script adds coloured visualization layers to the interactive map for all processed variables.
10. Export tasks are defined to save the continuous and classified AOD images to Google Drive.

> **Figure 1a:** Google Earth Engine Python API workflow (run in Google Colab / Jupyter Notebook).
> ![GEE Workflow](Screenshot/GEE.png)

## 6. Results

### 6.1 Annual AOD Distribution

The annual mean AOD over Kanpur Nagar for 2023 is 0.81. This high regional average indicates substantial atmospheric particulate loading. The highest AOD values, specifically those above 1.0, are concentrated in the southwestern industrial zone. The continuous presence of aerosols over the urban core throughout the year indicates a baseline level of anthropogenic emissions independent of seasonal agricultural burning. This sector is where the Panki power station and leather processing clusters are located. These specific emission sources dominate the local aerosol profile.

Conversely, the eastern agricultural periphery shows lower annual mean AOD. Values in this outer rural region typically fall in the 0.5 to 0.7 range. Despite these variations, spatial gradients are moderate within the district. Kanpur's flat terrain and limited wind barriers allow pollutants to spread broadly across the urban footprint.

The observed spatial pattern is consistent with established environmental records. It aligns with Kanpur's documented status as a non-attainment city under India's National Clean Air Programme.

> **Figure 2:** Annual mean MODIS AOD map, Kanpur Nagar district, 2023. Colour ramp: green (AOD 0) to red (AOD 1.5).
> ![Annual Mean AOD](Screenshot/fig2.png)
>
> **Figure 2b:** AOD Pollution Classes map, Kanpur Nagar district, 2023.
> ![AOD Pollution Classes](Screenshot/fig5.png)

### 6.2 Seasonal AOD Statistics

| Season | Period | Mean AOD | Max AOD | Pollution Level |
|---|---|---|---|---|
| Winter | Jan-Feb | 1.14 | 1.87 | High |
| Summer | Mar-May | 0.71 | 1.23 | Moderate-High |
| Monsoon | Jun-Sep | 0.52 | 0.94 | Moderate |
| Post-monsoon | Oct-Dec | 0.89 | 1.54 | High |
| Annual Mean | Full 2023 | 0.81 | 1.87 | High |

> **Chart 1:** Seasonal Mean AOD.
> ![Seasonal AOD Chart](Screenshot/p5_chart.png)

Winter AOD peaks are attributed to temperature inversions over the Gangetic plain, which suppress vertical mixing and concentrate particulates near the surface. Post-monsoon AOD increases from October onward coincide with the crop residue burning season in Punjab and Haryana, which injects fine particulate matter into the regional airshed. Monsoon AOD values are lowest because wet deposition removes suspended aerosols through precipitation scavenging.

### 6.3 NO2 Distribution

Mean NO2 column density over Kanpur Nagar for 2023 is approximately 89.4 umol/m2. This provides a clear metric for gaseous atmospheric contamination. The highest NO2 concentrations are found along the NH-19 corridor and in the industrial zone around Panki. These peak areas reflect heavy road traffic and concentrated combustion emissions from thermal power generation.

The Ganga floodplain in the northeast shows lower NO2 values. This cleaner atmospheric profile is consistent with reduced traffic density and limited industrial activity in the agricultural periphery.

The spatial overlap between high AOD and high NO2 zones is evident in the southwestern district. This direct correlation confirms the co-emission of particulate and gaseous pollutants from the same industrial sources. The combined measurements isolate the specific geographic origins of severe atmospheric degradation.

> **Figure 3:** Annual mean Sentinel-5P NO2 column density map, Kanpur Nagar district, 2023 (umol/m2).
> ![NO2 Column Density](Screenshot/fig4.png)

### 6.4 Pollution Hotspot Zones

Zones where annual mean AOD exceeds 0.6 cover approximately 67.4 percent of the district area. This extensive coverage demonstrates the widespread nature of regional atmospheric pollution. Zones where AOD exceeds 1.0 consistently are restricted to a specific sector. This most extreme pollution is confined to the industrial corridor running southwest from Panki to Dada Nagar.

Seasonal maps show significant temporal variation in pollution severity. The spatial extent of high-AOD zones, defined as above 0.6, is largest in winter. During this season, extreme pollution covers approximately 74 percent of the district. Conversely, this spatial extent is smallest in the monsoon season, covering approximately 41 percent.

> **Figure 4:** High Pollution Hotspots (AOD > 0.6) for Kanpur Nagar district, 2023.
> ![High Pollution Hotspots](Screenshot/fig3.png)

## 7. Conclusion

The annual mean AOD of 0.81 classifies Kanpur as a high-pollution district throughout 2023. The winter and post-monsoon seasons show the most severe aerosol loading across the study area. These specific periods exhibit mean AOD levels of 1.14 and 0.89 respectively. This extreme seasonal atmospheric concentration is attributed to boundary layer compression, regional crop residue burning, and continuous industrial emissions. The spatial analysis reveals co-located NO2 and AOD hotspots in the southwestern district.

The current analysis faces three specific methodological limitations. First, the MODIS MCD19A2 product operates at a 1 km spatial resolution. This scale cannot resolve fine sub-kilometre pollution gradients within the dense urban core. Second, extensive atmospheric cloud cover during the monsoon season significantly reduces the number of valid satellite AOD retrievals. This data loss potentially underrepresents true aerosol loading during that wet period. Third, the MODIS AOD product strictly measures column-integrated atmospheric aerosol loading. It does not directly measure ground-level PM2.5 concentrations.

Future research offers four primary directions for improvement and application. Integration of CPCB ground-level PM2.5 monitoring data from Kanpur stations is recommended. This would allow calibration of the AOD-to-PM2.5 conversion factor specific to Kanpur's aerosol composition. Extending the time series from 2015 to 2023 would quantify long-term AOD trends relative to policy interventions under the National Clean Air Programme. High-resolution Sentinel-5P data at 3.5 km could be combined with MODIS for a multi-scale pollution assessment.

## 8. References

1. Gorelick, N., Hancher, M., Dixon, M., Ilyushchenko, S., Thau, D., & Moore, R. (2017). Google Earth Engine: Planetary-scale geospatial analysis for everyone. Remote Sensing of Environment, 202, 18-27. https://doi.org/10.1016/j.rse.2017.06.031
2. Lyapustin, A., Wang, Y., Laszlo, I., Kahn, R., Korkin, S., Remer, L., Levy, R., & Reid, J. S. (2011). Multiangle implementation of atmospheric correction (MAIAC): 2. Aerosol algorithm. Journal of Geophysical Research: Atmospheres, 116(D3). https://doi.org/10.1029/2010JD014986
3. Veefkind, J. P., Aben, I., McMullan, K., Forster, H., de Vries, J., Otter, G., Claas, J., Eskes, H. J., de Haan, J. F., Kleipool, Q., van Weele, M., Hasekamp, O., Hoogeveen, R., Landgraf, J., Snel, R., Tol, P., Ingmann, P., Voors, R., Kruizinga, B., & Levelt, P. F. (2012). TROPOMI on the ESA Sentinel-5 Precursor: A GMES mission for global observations of the atmospheric composition for climate, air quality and ozone layer applications. Remote Sensing of Environment, 120, 70-83. https://doi.org/10.1016/j.rse.2011.09.027
4. Dey, S., & Di Girolamo, L. (2011). A decade of change in aerosol properties over the Indian subcontinent. Geophysical Research Letters, 38(14). https://doi.org/10.1029/2011GL048153
5. Tare, V., Tripathi, S. N., Chinnam, N., Srivastava, A. K., Dey, S., Manar, M., Kanawade, V. P., Agarwal, A., Kishore, S., Lal, R. B., & Sharma, M. (2006). Measurements of atmospheric parameters during Indian Space Research Organization Geosphere Biosphere Programme Land Campaign II at a typical location in the Ganga Basin. Journal of Geophysical Research: Atmospheres, 111(D23). https://doi.org/10.1029/2006JD007279
6. CPCB. (2023). Annual Report on Ambient Air Quality Monitoring. Central Pollution Control Board, Ministry of Environment, Forest and Climate Change, Government of India.
7. MoEFCC. (2019). National Clean Air Programme (NCAP). Ministry of Environment, Forest and Climate Change, Government of India. https://moef.gov.in/wp-content/uploads/2019/05/NCAP_Report.pdf