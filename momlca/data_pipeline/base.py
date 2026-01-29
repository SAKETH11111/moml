from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
import pandas as pd
from rdkit import Chem

class DataSource(ABC):
    """Abstract base class for all data sources."""

    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}

    @abstractmethod
    def load(self) -> pd.DataFrame:
        """Load data into a pandas DataFrame."""
        pass

class MolProcessingError(Exception):
    """Custom exception for molecule processing failures."""
    pass
