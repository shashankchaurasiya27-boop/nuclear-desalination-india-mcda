import os
import urllib.request

# Define paths
RAW_DIR = os.path.join("data", "raw")
LANDCOVER_DIR = os.path.join(RAW_DIR, "landcover")
os.makedirs(LANDCOVER_DIR, exist_ok=True)

# Dataset URLs from EarthEnv Consensus Land Cover (with DISCover)
DATASETS = {
    "cropland": "https://data.earthenv.org/consensus_landcover/with_DISCover/consensus_full_class_7.tif",
    "barren": "https://data.earthenv.org/consensus_landcover/with_DISCover/consensus_full_class_11.tif"
}

def download_file(name, url):
    dest_path = os.path.join(LANDCOVER_DIR, f"{name}.tif")
    if os.path.exists(dest_path):
        print(f"File {name}.tif already exists at {dest_path}. Skipping download.")
        return
        
    print(f"\n--- Downloading {name} land cover layer from {url} ---")
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        )
        with urllib.request.urlopen(req) as response, open(dest_path, 'wb') as out_file:
            # Chunked download
            block_size = 1024 * 1024  # 1 MB
            downloaded = 0
            while True:
                buffer = response.read(block_size)
                if not buffer:
                    break
                out_file.write(buffer)
                downloaded += len(buffer)
                print(f"Downloaded {downloaded / (1024 * 1024):.1f} MB...", end="\r")
            print(f"\nSuccessfully downloaded {name}.tif ({downloaded / (1024 * 1024):.1f} MB)")
    except Exception as e:
        print(f"Error downloading {name}: {e}")

if __name__ == "__main__":
    for name, url in DATASETS.items():
        download_file(name, url)
    print("\nAll downloads completed!")
