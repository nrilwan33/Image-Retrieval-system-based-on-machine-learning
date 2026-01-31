import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'images')
INDEX_PATH = os.path.join(BASE_DIR, 'data', 'index.faiss')
MAPPING_PATH = os.path.join(BASE_DIR, 'data', 'mapping.pkl')

# Create data directories if missing
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)
