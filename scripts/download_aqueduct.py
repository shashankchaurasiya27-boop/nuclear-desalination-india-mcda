import os
import urllib.request
import zipfile

RAW_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

url = "https://wri-projects.s3.amazonaws.com/Aqueduct30/finalData/Y2019M07D12_Aqueduct30_V01.zip"
zip_path = os.path.join(RAW_DIR, "aqueduct.zip")
extract_path = os.path.join(RAW_DIR, "aqueduct")

print("Downloading WRI Aqueduct 3.0 Baseline Database (585 MB)...")
print("This may take a few minutes. Running in the background...")
try:
    urllib.request.urlretrieve(url, zip_path)
    print("Download complete. Extracting ZIP file...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
    print(f"Extracted successfully to: {extract_path}")
    os.remove(zip_path) # Clean up zip
except Exception as e:
    print(f"Error downloading Aqueduct data: {e}")
