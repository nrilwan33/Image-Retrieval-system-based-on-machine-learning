import os
import pickle
import numpy as np
import faiss


class FaissIndex:
    def __init__(self, index_path, mapping_path, auto_build=False):
        self.index_path = index_path
        self.mapping_path = mapping_path
        self.index = None
        self.mapping = []
        if os.path.exists(index_path) and os.path.exists(mapping_path):
            self.load()
        else:
            if auto_build:
                try:
                    # build index from images directory defined in config
                    import config
                    from .feature_extractor import FeatureExtractor
                    from glob import glob
                    exts = ('*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG')
                    files = []
                    for e in exts:
                        files.extend(glob(os.path.join(config.DATA_DIR, '**', e), recursive=True))
                    files = sorted(files)
                    if files:
                        fe = FeatureExtractor()
                        feats = []
                        for p in files:
                            try:
                                v = fe.extract_from_path(p)
                                feats.append(v)
                            except Exception:
                                # skip problematic images
                                continue
                        if feats:
                            import numpy as _np
                            feats = _np.vstack(feats).astype('float32')
                            self.build(feats, files)
                except Exception:
                    # don't crash on auto-build failures; leave index None
                    pass

    def build(self, features, image_paths):
        features = np.asarray(features).astype('float32')
        # ensure normalized
        faiss.normalize_L2(features)
        d = features.shape[1]
        self.index = faiss.IndexFlatIP(d)
        self.index.add(features)
        self.mapping = list(image_paths)
        self.save()

    def save(self):
        if self.index is not None:
            faiss.write_index(self.index, self.index_path)
        with open(self.mapping_path, 'wb') as f:
            pickle.dump(self.mapping, f)

    def load(self):
        self.index = faiss.read_index(self.index_path)
        with open(self.mapping_path, 'rb') as f:
            self.mapping = pickle.load(f)

    def search(self, vector, k=10):
        if self.index is None:
            raise RuntimeError('Index not built. Run build_index.py')
        v = np.asarray(vector).astype('float32')
        if v.ndim == 1:
            v = v.reshape(1, -1)
        faiss.normalize_L2(v)
        D, I = self.index.search(v, k)
        out = []
        for idx, score in zip(I[0], D[0]):
            if idx < 0:
                continue
            out.append((self.mapping[idx], float(score)))
        return out
