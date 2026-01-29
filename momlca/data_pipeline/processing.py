import logging
from typing import Optional
from rdkit import Chem
from rdkit.Chem import AllChem
from rdkit.Chem.MolStandardize import rdMolStandardize

logger = logging.getLogger(__name__)

class MolStandardizer:
    """Standardizes molecules using RDKit."""

    def __init__(
        self,
        remove_salts: bool = True,
        neutralize: bool = True,
        canonicalize_tautomers: bool = False,
        sanitize: bool = True
    ):
        self.remove_salts = remove_salts
        self.neutralize = neutralize
        self.canonicalize_tautomers = canonicalize_tautomers
        self.sanitize = sanitize
        
        if self.remove_salts:
            self.salt_remover = rdMolStandardize.FragmentRemover()
        if self.neutralize:
            self.uncharger = rdMolStandardize.Uncharger()
        if self.canonicalize_tautomers:
            self.tautomer_enumerator = rdMolStandardize.TautomerEnumerator()

    def standardize(self, mol: Chem.Mol) -> Optional[Chem.Mol]:
        """Apply standardization steps to a molecule."""
        if mol is None:
            return None

        try:
            # Copy molecule
            curr_mol = Chem.Mol(mol)

            if self.sanitize:
                Chem.SanitizeMol(curr_mol)

            if self.remove_salts:
                curr_mol = self.salt_remover.Remove(curr_mol)

            if self.neutralize:
                curr_mol = self.uncharger.uncharge(curr_mol)

            if self.canonicalize_tautomers:
                curr_mol = self.tautomer_enumerator.Canonicalize(curr_mol)

            if self.sanitize:
                Chem.SanitizeMol(curr_mol)

            return curr_mol
        except Exception as e:
            logger.warning(f"Failed to standardize molecule: {e}")
            return None

    def standardize_smiles(self, smiles: str) -> Optional[str]:
        """Standardize a SMILES string."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        
        std_mol = self.standardize(mol)
        if std_mol is None:
            return None
            
        return Chem.MolToSmiles(std_mol, isomericSmiles=True, canonical=True)
