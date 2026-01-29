import pytest
from rdkit import Chem
from momlca.data_pipeline.processing import MolStandardizer

def test_mol_standardizer_basic():
    standardizer = MolStandardizer(remove_salts=True, neutralize=True)
    
    # Test with a salt: Sodium acetate
    smiles = "CC(=O)[O-].[Na+]"
    std_smiles = standardizer.standardize_smiles(smiles)
    assert std_smiles == "CC(=O)O"  # Should be neutralized and desalted

def test_mol_standardizer_invalid():
    standardizer = MolStandardizer()
    assert standardizer.standardize_smiles("invalid_smiles") is None
