# Data Science

Repository for my Data Science projects and notebooks about machine learning, deep learning and AI.

In each notebook and ran cell, there is a valid and evaluated description that validates and explains each data conclusion extracted from the given studied dataset.

| Path | Notebook | Data |
| --- | --- | --- |
| `taxis-trip-price-prediction.ipynb` | Taxi trip price regression | loaded from URL |
| `weather_type_prediction.ipynb` | Weather type classification | loaded from URL |
| `wine-mlp/` | Keras MLP, Wine (sklearn) | none (built-in) |
| `madrid-rent-tabular/` | CRISP-DM rent regression | `data/madrid_rents.csv` (not in git) |
| `madrid-rent-nlp/` | TF-IDF, Word2Vec+CNN, BETO | `data/madrid_listings.csv` |
| `eurosat-cnn/` | CNN vs ResNet50 on EuroSAT RGB | `data/eurosat/EuroSAT/` or `$EUROSAT_DIR` |

Project folders are self-contained: open the `.ipynb` with that folder as the working directory. Paths use `DATA_DIR` / `EUROSAT_DIR` or a local `data/` directory.

Rebuild the added project folders from the UNIR tree:

```bash
python3 scripts/build_fixture.py
```
