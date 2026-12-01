import os
import urllib.request
import zipfile

# Directory to save raw data
RAW_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# Datasets to download from Natural Earth (1:10m high resolution)
DATASETS = {
    "coastline": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_coastline.zip",
    "rivers": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_rivers_lake_centerlines.zip",
    "lakes": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_lakes.zip",
    "ports": "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_ports.zip"
}

def download_and_extract(name, url):
    zip_path = os.path.join(RAW_DIR, f"{name}.zip")
    extract_path = os.path.join(RAW_DIR, name)
    
    print(f"\n--- Downloading {name} from {url} ---")
    try:
        # Download the file
        urllib.request.urlretrieve(url, zip_path)
        print(f"Successfully downloaded {name}.zip")
        
        # Extract the ZIP
        print(f"Extracting {name}.zip...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        print(f"Successfully extracted to: {extract_path}")
        
        # Clean up zip file to save space
        os.remove(zip_path)
        
    except Exception as e:
        print(f"Error processing {name}: {e}")

if __name__ == "__main__":
    for name, url in DATASETS.items():
        download_and_extract(name, url)
    print("\nAll downloads and extractions completed!")
