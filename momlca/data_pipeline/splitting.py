import logging
from typing import List, Tuple, Union
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

logger = logging.getLogger(__name__)

class ScaffoldSplitter:
    """Splits molecules based on their Bemis-Murcko scaffolds."""

    def __init__(self, smiles_column: str = "smiles"):
        self.smiles_column = smiles_column

    def split(
        self, 
        df: pd.DataFrame, 
        fractions: Tuple[float, float, float] = (0.8, 0.1, 0.1),
        seed: int = 42
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Split DataFrame into train, val, and test sets by scaffold."""
        assert sum(fractions) == 1.0, "Fractions must sum to 1.0"
        
        # 1. Generate scaffolds
        scaffolds = {}
        for i, smiles in enumerate(df[self.smiles_column]):
            scaffold = self._generate_scaffold(smiles)
            if scaffold not in scaffolds:
                scaffolds[scaffold] = []
            scaffolds[scaffold].append(i)
            
        # 2. Sort scaffolds by size (largest first) to ensure consistent distribution
        # but then shuffle for randomness within size classes
        scaffold_sets = list(scaffolds.values())
        rng = np.random.default_rng(seed)
        rng.shuffle(scaffold_sets)
        
        # 3. Distribute scaffolds to sets
        n_total = len(df)
        n_train = int(n_total * fractions[0])
        n_val = int(n_total * fractions[1])
        
        train_inds, val_inds, test_inds = [], [], []
        
        for scaffold_set in scaffold_sets:
            if len(train_inds) + len(scaffold_set) <= n_train:
                train_inds.extend(scaffold_set)
            elif len(val_inds) + len(scaffold_set) <= n_val + n_train - len(train_inds): # Adjustment for leftover
                val_inds.extend(scaffold_set)
            else:
                test_inds.extend(scaffold_set)
        
        # 4. Handle remaining molecules (if any due to large scaffolds)
        # This is a simple implementation, more complex ones balance better.
        
        return df.iloc[train_inds], df.iloc[val_inds], df.iloc[test_inds]

    def _generate_scaffold(self, smiles: str) -> str:
        """Generate Bemis-Murcko scaffold for a SMILES string."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return ""
        try:
            return MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=True)
        except Exception:
            return ""
