from typing import Any, List, Optional
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, DataStructs
from .base import BaseFeaturizer

class MorganFingerprintFeaturizer(BaseFeaturizer):
    """Featurizes molecules using Morgan (ECFP) fingerprints."""

    def __init__(self, radius: int = 2, n_bits: int = 2048, use_features: bool = False):
        self.radius = radius
        self.n_bits = n_bits
        self.use_features = use_features

    def featurize(self, mol: Chem.Mol) -> np.ndarray:
        """Convert molecule to Morgan fingerprint."""
        fp = AllChem.GetMorganFingerprintAsBitVect(
            mol,
            radius=self.radius,
            nBits=self.n_bits,
            useFeatures=self.use_features
        )
        arr = np.zeros((self.n_bits,), dtype=np.int8)
        DataStructs.ConvertToNumpyArray(fp, arr)
        return arr
