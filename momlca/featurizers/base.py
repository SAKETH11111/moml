from abc import ABC, abstractmethod
from typing import Any, List, Union
import numpy as np
from rdkit import Chem

class BaseFeaturizer(ABC):
    """Abstract base class for all featurizers."""

    @abstractmethod
    def featurize(self, mol: Chem.Mol) -> Any:
        """Convert a single RDKit molecule into a feature representation."""
        pass

    def featurize_many(self, mols: List[Chem.Mol]) -> List[Any]:
        """Convert a list of RDKit molecules into feature representations."""
        return [self.featurize(mol) for mol in mols]

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"
