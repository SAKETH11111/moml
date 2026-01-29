import logging
from typing import Any, Dict, List, Optional
import pandas as pd
from rdkit import Chem
from .ingestion import CSVSource
from .processing import MolStandardizer
from .splitting import ScaffoldSplitter
from ..featurizers.base import BaseFeaturizer

logger = logging.getLogger(__name__)

class PipelineManager:
    """Orchestrates the data pipeline from raw data to featurized sets."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.standardizer = MolStandardizer(**config.get("processing", {}))
        self.splitter = ScaffoldSplitter(smiles_column=config.get("smiles_column", "smiles"))

    def run(self, source: CSVSource, featurizer: Optional[BaseFeaturizer] = None):
        """Execute the pipeline."""
        # 1. Load
        logger.info(f"Loading data from {source.name}...")
        df = source.load()
        logger.info(f"Loaded {len(df)} rows.")

        # 2. Standardize
        smiles_col = source.smiles_column
        logger.info("Standardizing molecules...")
        df["std_smiles"] = df[smiles_col].apply(self.standardizer.standardize_smiles)
        df = df.dropna(subset=["std_smiles"]).reset_index(drop=True)
        logger.info(f"Standardization complete. {len(df)} molecules remain.")

        # 3. Split
        logger.info("Splitting data...")
        train_df, val_df, test_df = self.splitter.split(df)
        logger.info(f"Split sizes: Train={len(train_df)}, Val={len(val_df)}, Test={len(test_df)}")

        # 4. Featurize (Optional)
        results = {
            "train": train_df,
            "val": val_df,
            "test": test_df
        }

        if featurizer:
            logger.info(f"Featurizing with {featurizer}...")
            for key in ["train", "val", "test"]:
                mols = [Chem.MolFromSmiles(s) for s in results[key]["std_smiles"]]
                results[f"{key}_features"] = featurizer.featurize_many(mols)

        return results
