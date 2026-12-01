import os
import urllib.request
import zipfile

RAW_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

url = "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_roads.zip"
zip_path = os.path.join(RAW_DIR, "roads.zip")
extract_path = os.path.join(RAW_DIR, "roads")

print("Downloading Natural Earth 10m Roads Network (8.6 MB)...")
try:
    urllib.request.urlretrieve(url, zip_path)
    print("Successfully downloaded. Extracting...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
    print(f"Extracted to: {extract_path}")
    os.remove(zip_path) # Clean up zip file
except Exception as e:
    print(f"Error downloading roads data: {e}")
