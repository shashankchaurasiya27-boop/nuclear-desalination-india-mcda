import os
import urllib.request

RAW_DIR = os.path.join("data", "raw", "population")
os.makedirs(RAW_DIR, exist_ok=True)

url = "https://data.worldpop.org/GIS/Population_Density/Global_2000_2020_1km/2020/IND/ind_pd_2020_1km.tif"
dest_path = os.path.join(RAW_DIR, "ind_pd_2020_1km.tif")

print(f"Downloading WorldPop India Population Density (2020 1km)...")
print(f"Source: {url}")
try:
    urllib.request.urlretrieve(url, dest_path)
    print(f"Successfully downloaded to: {dest_path}")
except Exception as e:
    print(f"Error downloading population data: {e}")
