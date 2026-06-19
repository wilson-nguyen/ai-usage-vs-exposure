"""Download the O*NET 30.3 Task Ratings file (Importance + Frequency scales) into
data/raw/. Run on your machine (it has internet; the sandbox doesn't):

    python scripts/download_onet.py
"""
import urllib.request, os, sys

URL = "https://www.onetcenter.org/dl_files/database/db_30_3_excel/Task%20Ratings.xlsx"
os.makedirs(os.path.join('data', 'raw'), exist_ok=True)
out = os.path.join('data', 'raw', 'Task Ratings.xlsx')

print("Downloading O*NET 30.3 Task Ratings ...")
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 (research use)'})
try:
    with urllib.request.urlopen(req, timeout=90) as r, open(out, 'wb') as f:
        f.write(r.read())
except Exception as e:
    print("Download failed:", e)
    print("Fallback — open this in a browser and save into data\\raw\\ :\n  " + URL)
    sys.exit(1)

size = os.path.getsize(out)
valid = open(out, 'rb').read(2) == b'PK'   # .xlsx is a zip; starts with 'PK'
print(f"saved {out}  ({size:,} bytes)  " +
      ("OK — valid .xlsx" if valid else "WARNING: not a valid .xlsx, check the URL/version"))
