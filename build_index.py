import os
import glob
import numpy as np
from backend.feature_extractor import FeatureExtractor
from backend.faiss_index import FaissIndex
import config


def gather_image_paths(root):
    exts = ('*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG')
    files = []
    for e in exts:
        files.extend(glob.glob(os.path.join(root, '**', e), recursive=True))
    return sorted(files)


def main():
    paths = gather_image_paths(config.DATA_DIR)
    print(f'Found {len(paths)} images')
    fe = FeatureExtractor()
    feats = []
    for i, p in enumerate(paths):
        try:
            v = fe.extract_from_path(p)
            feats.append(v)
        except Exception as e:
            print('Failed:', p, e)
    feats = np.vstack(feats).astype('float32')
    print('Building FAISS index...')
    fi = FaissIndex(config.INDEX_PATH, config.MAPPING_PATH)
    fi.build(feats, paths)
    print('Index built and saved.')


if __name__ == '__main__':
    main()
