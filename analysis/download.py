"""Download the latest IPL data from Cricsheet."""
from pathlib import Path
from urllib.request import urlretrieve

URL = "https://cricsheet.org/downloads/ipl_male_csv2.zip"
TARGET = Path(__file__).resolve().parent.parent / "data" / "raw" / "ipl_male_csv2.zip"

if __name__ == "__main__":
    urlretrieve(URL, TARGET)
    print(f"Saved {TARGET}")
