import os
import time
import requests
import re
import json
from urllib.parse import urlencode

CATEGORIES = [
    'Airplane', 'Car', 'Cat', 'Dog', 'Flower', 'Fruit', 'Motorbike', 'Person', 'Building', 'Bird'
]
IMAGES_PER_CAT = 50
ROOT = os.path.join(os.path.dirname(__file__), 'data', 'images')
os.makedirs(ROOT, exist_ok=True)


def download_image(url, path):
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        resp = requests.get(url, timeout=15, headers=headers, stream=True)
        if resp.status_code == 200:
            with open(path, 'wb') as f:
                for chunk in resp.iter_content(1024):
                    f.write(chunk)
            return True
    except Exception:
        return False
    return False


def main():
    # Use loremflickr to get category-based images without API keys. Fast and simple.
    for cat in CATEGORIES:
        tgt_dir = os.path.join(ROOT, cat)
        os.makedirs(tgt_dir, exist_ok=True)
        print(f'Downloading {IMAGES_PER_CAT} images for: {cat}')
        count = 0
        attempts = 0
        seen_urls = set()
        while count < IMAGES_PER_CAT and attempts < IMAGES_PER_CAT * 6:
            attempts += 1
            # size 640x480, add random param to avoid caching
            url = f'https://loremflickr.com/640/480/{cat.lower()}?lock={int(time.time()*1000)%100000 + attempts}'
            # loremflickr may redirect to actual image; download and verify
            ext = '.jpg'
            filename = f'{cat}_{count+1}{ext}'
            path = os.path.join(tgt_dir, filename)
            if url in seen_urls:
                continue
            ok = download_image(url, path)
            if ok:
                # verify image can be opened
                try:
                    from PIL import Image
                    img = Image.open(path)
                    img.verify()
                except Exception:
                    try:
                        os.remove(path)
                    except Exception:
                        pass
                    continue
                seen_urls.add(url)
                count += 1
                print(f'  [{count}] {url}')
            else:
                # small sleep on failure
                time.sleep(0.1)
        print(f'Finished {cat}: {count} images')


if __name__ == '__main__':
    main()
