# DDRI reproducible demand baseline

Independent experiment using a standard-library seasonal mean. Existing notebooks and source data are untouched. CSV schema: station_id, timestamp (local Seoul ISO-8601 without timezone offset), rentals (nonnegative integer). The sample is synthetic, not a Seoul Open Data measurement. The temporal 80/20 split groups all observations at the same timestamp, preventing future leakage. Fallback: station mean, then global mean. MAE and RMSE are computed on the held-out segment only.

```sh
cd portfolio_baseline
python -m unittest -v
python demand_baseline.py synthetic.csv --output report.json
```

Compare the baseline with existing trained models on an identical time split before claiming improvements. No live prediction, real-data performance, or API connection is asserted.
