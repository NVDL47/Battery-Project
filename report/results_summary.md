# Summary of results

Generated automatically from the files in `results/`.

## End of life and dataset size

| battery_id | EOL cycle | dataset rows |
|---|---|---|
| B0005 | 106 | 9 |
| B0006 | 61 | 5 |
| B0007 | 125 | 11 |
| B0018 | 77 | 6 |

## Test MAE per held-out battery (cycles)

| key | B0005 | B0006 | B0007 | B0018 | mean |
|---|---|---|---|---|---|
| baseline / capacity line | 46.2 | 51.7 | 48.0 | 44.3 | 47.6 |
| forest / signal | 5.7 | 30.1 | 12.8 | 12.7 | 15.3 |
| forest / signal_rel | 7.7 | 13.1 | 16.3 | 10.8 | 11.9 |
| forest / signal_rel+cap | 7.8 | 13.6 | 16.2 | 10.5 | 12.0 |
| ridge / signal | 7.7 | 26.9 | 12.9 | 14.9 | 15.6 |
| ridge / signal_rel | 7.0 | 13.2 | 11.3 | 11.1 | 10.6 |
| ridge / signal_rel+cap | 7.0 | 13.3 | 11.3 | 11.0 | 10.7 |

## Training and test scores, mean over held-out batteries (cycles)

| key | train_mae | test_mae | train_rmse | test_rmse |
|---|---|---|---|---|
| baseline / capacity line | nan | 47.6 | nan | 75.4 |
| forest / signal | 4.3 | 15.3 | 5.7 | 17.7 |
| forest / signal_rel | 4.1 | 11.9 | 5.3 | 13.8 |
| forest / signal_rel+cap | 4.1 | 12.0 | 5.2 | 13.9 |
| ridge / signal | 3.9 | 15.6 | 4.7 | 16.7 |
| ridge / signal_rel | 4.6 | 10.6 | 5.5 | 12.1 |
| ridge / signal_rel+cap | 4.6 | 10.7 | 5.5 | 12.1 |

## Figures

- `figures/capacity_vs_cycle.png`
- `figures/eol.png`
- `figures/features.png`
- `figures/baseline_pred_vs_true.png`
- `figures/mae_vs_N.png`
- `figures/pred_vs_true_heldout.png`
- `figures/forest_importance.png`
