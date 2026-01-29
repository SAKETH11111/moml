import pandas as pd
from typing import Any, Dict, List, Optional
from .base import DataSource

class CSVSource(DataSource):
    """Data source for loading from CSV files."""

    def __init__(
        self,
        name: str,
        path: str,
        smiles_column: str = "smiles",
        target_columns: Optional[List[str]] = None,
        sep: str = ",",
        **kwargs
    ):
        super().__init__(name, kwargs)
        self.path = path
        self.smiles_column = smiles_column
        self.target_columns = target_columns or []
        self.sep = sep

    def load(self) -> pd.DataFrame:
        """Load CSV into DataFrame."""
        df = pd.read_csv(self.path, sep=self.sep)
        
        required_cols = [self.smiles_column] + self.target_columns
        for col in required_cols:
            if col not in df.columns:
                raise ValueError(f"Column '{col}' not found in CSV at {self.path}")
                
        return df
