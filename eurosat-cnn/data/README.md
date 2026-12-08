# EuroSAT RGB

The notebook does not vendor the images. Put the Helber et al. EuroSAT RGB dump here:

```text
eurosat-cnn/data/eurosat/EuroSAT/
  train.csv
  validation.csv
  test.csv
  AnnualCrop/
  Forest/
  ...
```

Or point `EUROSAT_DIR` at that folder. Hugging Face: `hf://datasets/tanguyy/EuroSAT-RGB` (or the official zip from [the EuroSAT page](https://github.com/phelber/EuroSAT)).
