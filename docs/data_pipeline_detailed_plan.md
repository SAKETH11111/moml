# Detailed Plan: MoML-CA Data Backbone (Phase 1)

## 1. Overview
The Data Backbone is the foundational layer of MoML-CA, responsible for transforming raw chemical data into a format suitable for machine learning. The goal is to provide a reproducible, extensible, and high-performance pipeline that can handle diverse molecular datasets.

## 2. Core Architecture: The "Plug-and-Play" Pipeline
The pipeline is designed as a sequence of modular components, coordinated by a `PipelineManager`.

### 2.1. Component Flow
1. **Ingestion**: Reading data from various sources (CSV, SDF, Databases).
2. **Standardization**: Applying chemical rules to ensure consistent representations.
3. **Filtering & Quality Control**: Removing invalid or undesirable entries based on property filters or quality gates.
4. **Featurization**: Converting molecules into tensors (Graphs, Fingerprints, Descriptors).
5. **Splitting**: Dividing the data into Train, Validation, and Test sets using chemically-aware strategies.
6. **Storage/Caching**: Efficiently persisting processed data for fast subsequent loads.

---

## 3. Module Breakdown

### 3.1. Ingestion (`momlca.data_pipeline.ingestion`)
- **Abstract base class `DataSource`**: Defines the interface for loading data.
- **`LocalFileSource`**: Supports `.csv`, `.tsv`, `.sdf`, `.json`, `.parquet`.
- **`RemoteSource`**: (Future) Integration with S3 or cloud buckets.
- **Functionality**:
    - Automatic detection of SMILES columns.
    - Handling of multi-target datasets.
    - Metadata extraction (e.g., dataset description, license).

### 3.2. Processing & Standardization (`momlca.data_pipeline.processing`)
- **`MolStandardizer`**:
    - Sanitization (RDKit `SanitizeMol`).
    - Desalting (removing small fragments).
    - Neutralization (adjusting charges).
    - Tautomer canonicalization.
    - Stereochemistry handling (keep, remove, or normalize).
- **`DataQualityGate`**:
    - Validates SMILES validity.
    - Checks for duplicate molecules (using InChIKey).
    - Outlier detection for numerical targets.
    - Generates a JSON summary of data health.

### 3.3. Featurization (`momlca.featurizers`)
- **`BaseFeaturizer`**: Standard interface with `featurize(mol)` and `featurize_many(mols)`.
- **`GraphFeaturizer`**:
    - **Node Features** (One-hot or Scaled):
        - Atomic Number (or Symbol).
        - Degree (number of neighbors).
        - Formal Charge.
        - Number of Radical Electrons.
        - Hybridization (SP, SP2, SP3, SP3D, SP3D2).
        - Is Aromatic.
        - Is In Ring.
        - Total Num Hs.
        - Chirality (R/S/None).
    - **Edge Features**:
        - Bond Type (Single, Double, Triple, Aromatic).
        - Is Conjugated.
        - Is In Ring.
        - Stereo (None, E, Z, etc.).
    - **Output**: PyTorch Geometric `Data` objects containing `x`, `edge_index`, `edge_attr`, and `y`.
- **`FingerprintFeaturizer`**:
    - Supports Morgan (ECFP), MACCS, RDKit, and Avalon fingerprints.
    - Configurable radius and bit-length.
- **`DescriptorFeaturizer`**:
    - 2D/3D descriptors from RDKit.

### 3.4. Splitting Strategies (`momlca.data_pipeline.splitting`)
- **`RandomSplitter`**: Baseline stochastic split.
- **`ScaffoldSplitter`**:
    - Uses RDKit `MurckoScaffold`.
    - Ensures that molecules in the test set have different core scaffolds from the training set.
    - Essential for evaluating model generalization to new chemical space.
- **`StratifiedSplitter`**: For classification, ensures balanced label distribution.
- **`TemporalSplitter`**: Splits by time if timestamps (e.g., publication year or assay date) are available.

### 3.5. Persistence & Caching (`momlca.data_pipeline.storage`)
- **`DataCache`**:
    - Keyed by a hash of the (source_data + config_params).
    - Stores serialized tensors (e.g., `.pt` for PyTorch) or LMDB for high-speed I/O during training.
- **Lazy Loading**: Support for `torch.utils.data.Dataset` that reads from disk on-the-fly to handle datasets larger than RAM.

---

## 4. Implementation Roadmap (Phase 1)

### Step 1: Base Interfaces & Ingestion
- [ ] Define `DataSource` and `BaseFeaturizer` abstract classes.
- [ ] Implement `CSVSource` and basic molecule loading.
- [ ] Create Hydra config schemas for data sources.

### Step 2: Standardization & Cleaning
- [ ] Implement `MolStandardizer` using RDKit best practices.
- [ ] Add basic filtering (e.g., remove molecules with MW > 1000).

### Step 3: Graph Featurization
- [ ] Implement `GraphFeaturizer` for PyTorch Geometric compatibility.
- [ ] Add unit tests with diverse molecules (metals, charged species, rings).

### Step 4: Splitting & Caching
- [ ] Implement `ScaffoldSplitter`.
- [ ] Create a simple disk-based caching mechanism.

### Step 5: Integration
- [ ] Create `PipelineManager` to tie it all together.
- [ ] Add a CLI command `momlca-data process --config my_data.yaml`.

---

## 5. Automation & Simulation Synergy
- **Feedback Loop**: As simulation results (Phase 3) are generated, they will be ingested back through this pipeline to augment training data.
- **Active Learning**: The data pipeline will support "unlabeled" ingestion for inference in automation loops (Phase 4).
