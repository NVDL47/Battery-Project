# Battery aging: how early can we see the end coming?

Remaining-useful-life (RUL) prediction for four NASA Li-ion cells (B0005, B0006, B0007, B0018).

**Research question.** How many early discharge cycles does a model need to predict when a battery reaches 80% of its initial capacity, and does it beat a simple extrapolation of the capacity curve, when tested on a battery it has never seen?

## Reproduce

```bash
conda env create -n cspc -f environment.yml
conda activate cspc
snakemake --cores 1                      # rebuilds results/, figures/ and report/ from data/raw/
pytest                                   # unit tests
```

The raw data of the four batteries is included in `data/raw/` (see `data/README.md` for the source), so a fresh clone reproduces everything: cloning, deleting `results/`, `figures/` and `report/`, and running `snakemake --cores 1` rebuilds all tables and figures with identical numbers. Three small files are in `data/sample/` for the tests.

## Repository layout

| Path | Content |
|---|---|
| `source/` | one script per stage: `step1.py`, `step2.py`, `step3.py`, `step4.py`, `step5.py`, `dataset.py`, `step7.py`, `step8.py`, `step9.py`, `report.py`, plus modules `load.py`, `capacity.py`, `features.py`, `baseline.py` |
| `tests/` | pytest tests for the capacity integration |
| `Snakefile` | one rule per stage, rule `all` lists the final report and figures |
| `results/` | intermediate tables (`features.csv`, `dataset.csv`, `baseline.csv`, `loo_*.csv`) |
| `figures/` | all figures shown below |
| `report/` | auto-generated results summary |

---

## Step 1. The metadata

Events per battery and type:

| battery | charge | discharge | impedance |
|---|---|---|---|
| B0005 | 170 | 168 | 278 |
| B0006 | 170 | 168 | 278 |
| B0007 | 170 | 168 | 278 |
| B0018 | 134 | 132 | 53 |

Missing capacity values in the four batteries: **0**.

![capacity vs cycle](figures/capacity_vs_cycle.png)

The curves fall roughly linearly but they are not smooth. B0005, B0006 and B0007 show small upward jumps at nearly the same discharge numbers: about 20, 31, 48, 90, 120 and 151, plus a small one at 167 in B0005 and B0007 (about +0.02 Ah). The jump at 90 is the largest (B0007 rises from about 1.59 to 1.69 Ah, B0006 from about 1.44 to 1.59 Ah). B0018 has its own bumps at different places (about 25, 40, 46, 56, 106 and 121). Because three batteries jump together, the cause is something shared by the test sessions rather than something inside one cell. I checked it against the `start_time` values in B0005's metadata, measuring the gap between the start times of consecutive discharges. The six longest pauses are exactly before discharges 20 (310 h), 48 (73 h), 31 (37 h), 90 (34 h), 120 (21 h) and 167 (20 h), and every one of them is followed by a capacity jump. The jump at 151 follows a shorter pause (8 h). B0005, B0006 and B0007 have identical timestamps (the maximum difference in discharge start time over all 168 discharges is 0 s; they ran on the same schedule, 2 April to 27 May 2008), which is why they jump together. B0018 ran on a separate schedule (7 July to 20 August 2008), which is why its bumps are elsewhere, and they also follow its longest rests: its six longest pauses are before discharges 46 (245 h), 106 (82 h), 40 (43 h), 121 (43 h), 25 (34 h) and 56 (32 h), exactly its six bump positions. During a long rest the cell relaxes and part of the lost capacity becomes available again. The jump at 48 also coincides with a spike in mean temperature in Step 5.

**Why: cutoffs differ (2.7, 2.5, 2.2, 2.5 V).** The capacity a cell delivers depends on the voltage at which the discharge stops: a lower cutoff lets the cell deliver more charge. With four different cutoffs, absolute capacities (Ah) are not measured on the same scale, so a fixed threshold such as 1.4 Ah would mean different amounts of aging for different batteries (B0007 never even reaches it). A threshold at 80% of each battery's own starting capacity removes the cutoff and the cell-to-cell offsets, so every battery is judged by the same fraction of capacity lost.

## Step 2. Two discharge files

| | 05122 (early) | 05734 (late) |
|---|---|---|
| Rows | 197 | 300 |
| Median time step | 18.69 s | 9.38 s |
| Discharge duration (current < -0.5 A) | 3311 s | 2364 s |

`Current_load` is -1.998 in 05122 and +1.998 in 05734, while `Current_measured` is about -2.01 A in both.

![two discharges](figures/two_discharges.png)

When the current drops to zero at the end of the discharge, the voltage (which had fallen to about 2.6 V) jumps back within one sampling step to about 3.0 V (the first sample after the end reads 2.998 V in 05122, 20 s later, and 3.027 V in 05734, 10 s later) and then keeps rising slowly (to about 3.3 V in 05122 and 3.6 V in 05734 by the end of the record). The fast jump is the internal-resistance voltage drop disappearing as soon as no current flows. The slow rise is relaxation: concentration gradients inside the cell even out. The temperature also peaks at the end of the discharge and then falls.

**Why.** The two cycles have different sampling rates (median step 18.69 s vs 9.38 s) and different lengths, so row 100 is a different physical moment in each (t = 1834 s vs 938 s) and a different state of discharge. A comparison "at row 100" would mix aging with sampling. Features must be tied to physical quantities instead: time since the discharge started, or a voltage level. I use `Current_measured`, because `Current_load` is the setpoint and its sign convention differs between files (-1.998 vs +1.998), while the measured current is consistent (about -2.01 A) and is what physically flows through the cell.

## Step 3. Capacity by integration

Integrated against metadata capacity, all 168 discharges of B0005:

| | value |
|---|---|
| mean relative error | -0.208 % |
| maximum absolute relative error | 0.297 % |

Unit test tolerance: relative 0.5 % (observed maximum 0.297 %). Checked on 05122 (0.29 %) and 05734 (0.21 %), plus a constant 2 A for 1800 s giving exactly 1.0 Ah, and an unevenly sampled version of it.

![integrated vs metadata capacity](figures/capacity_check_B0005.png)

**Why.** A tolerance is needed because the integral is a discretised sum over noisy samples, the `i < -0.5` mask cuts off the start and end of the discharge, and the metadata value was computed by a different procedure, so exact equality cannot be expected. The tolerance is relative because capacity falls with aging and differs between batteries: a fixed tolerance in Ah would be too loose for small capacities and too tight for large ones. The time array must be passed to the integral because the samples are not evenly spaced (the step differs between files and can vary within a file), so a fixed step would give samples the wrong weight; the unevenly sampled unit test checks this. The mean error is negative because of how the mask treats the ramp intervals. In 05122 the current goes from about 0 to -2 A between two samples 19 s apart, and the mask drops that whole interval (and the matching one at the end): the intervals between the first and last discharge samples and their neighbours are left out. Integrating with those edge intervals included gives 1.8620 Ah, against 1.8512 Ah with the mask and 1.8565 Ah in the metadata. So the masked integral is 0.29 % too low, the edge-included one is 0.30 % too high, and the metadata sits about halfway. In 05734 the values are 1.3222 Ah (mask), 1.3278 Ah (edge included) and 1.3251 Ah (metadata). The sign therefore comes from how the ramp intervals are treated, not from noise, and it is also why the points in the plot lie just below the line y = x.

## Step 4. End of life and the RUL target

c0 is the mean of the first 3 discharges. EOL is the first discharge starting **two consecutive** discharges below 0.8 c0.

| battery | c0 (Ah) | 80% line (Ah) | EOL cycle | crosses 1.4 Ah? |
|---|---|---|---|---|
| B0005 | 1.846 | 1.477 | 106 | yes |
| B0006 | 2.025 | 1.620 | 61 | yes |
| B0007 | 1.884 | 1.507 | 125 | no (minimum 1.4005 Ah) |
| B0018 | 1.846 | 1.477 | 77 | yes |

All four cross their own 80% line; B0007 never reaches the absolute 1.4 Ah.

![EOL](figures/eol.png)

**Guard.** For B0005 the first single dip below the line is cycle 102 (1.475 Ah), but cycles 103 and 104 go back above it (1.486, 1.496 Ah); with the two-in-a-row guard EOL is 106. The other three batteries give the same EOL with or without the guard. The capacity curves contain recovery bumps (Step 1), so a single point below the line can be a transient rather than real end of life. Requiring two consecutive discharges is the smallest guard that handles the B0005 case, and it changes nothing for the other three batteries. A longer guard would be more robust to noise but would delay the EOL, and with four batteries I cannot test which length is better.

**Why RUL?** Capacity tells how much the battery has lost so far, but not how long it will keep working, and absolute capacities are not comparable between batteries (Step 1). RUL is measured in cycles, is on the same scale for every battery, and is the quantity a maintenance decision actually needs: how many cycles are left before the battery should be replaced.

## Step 5. Features from one cycle

Features per discharge (times counted from the first sample with current < -0.5 A; voltage median-filtered with `medfilt`, window 5): discharge duration, time to 3.5 V (interpolated), mean temperature during discharge, voltage at 600 s. Plus the latest `Re` and `Rct`, carried forward. The first 19 discharges of B0005, B0006 and B0007 have no earlier impedance measurement (57 NaNs in total), which is why the first observation point is N = 20.

![features](figures/features.png)

`duration`, `t_3v5` and `v_at_600s` decline steadily with aging and follow the capacity curve, including its bumps (the jump at discharge 90 shows in all three). Their levels still differ between batteries: for example `t_3v5` of B0006 falls to about 600 s while the others stay above 950 s, which is why the relative versions in Step 8 help. `Re` and `Rct` rise with aging in B0005, B0006 and B0007, but at battery-specific levels and in steps rather than smoothly (the `Re` of B0005 jumps at discharge 79, that of B0007 at 31 and 139); B0018 is almost flat and starts higher. `temp_mean` is noisy and battery-dependent: B0018 sits 1 to 2 °C below the others, and the other three share a spike near discharge 48. I expect `temp_mean` to be the least useful feature and `Re` and `Rct` to be unreliable across batteries without normalisation.

**Why.** The features are defined at a physical time since the start of the discharge or at a voltage level, and the time to 3.5 V is interpolated, so they do not depend on how many samples were recorded: a denser sampling only changes how finely the same curve is observed. One small caveat is that the median filter window is counted in samples (5), so it covers a longer time span in a file with a larger time step.

## Step 6. Dataset without leaking the future

One row per (battery, N) for N = 20, 30, 40, ... up to just below the battery's own EOL.

| battery | rows |
|---|---|
| B0005 | 9 |
| B0006 | 5 |
| B0007 | 11 |
| B0018 | 6 |

**Which cycles a row may use.** A row at observation point N may only use information that exists at the end of discharge N: discharges 1 to N, and impedance measurements taken before discharge N. Signal features are the mean of the last 3 discharges up to N, and `*_rel` versions are divided by the mean of the battery's first 3 discharges (always available, since N >= 20). `Re` and `Rct` are the latest measured before discharge N. `cap_last3` and `cap_rel` use the capacities of discharges N-2 to N. The EOL cycle is used only to build the label (RUL = EOL - N) and never as a feature.

**Why.** At prediction time, cycle N + 5 has not happened yet. A feature computed from it gives the model a view of the future that a real deployment would never have, so the score would improve without the model having learned anything useful, and it would not describe real performance.

## Step 7. Baseline: extrapolate the capacity curve

A straight line is fitted to the last 10 capacities; the baseline predicts the cycle where it reaches 0.8 c0, minus N, not below 0. If the fitted slope is flat or positive, the line never reaches the threshold, and the prediction is set to a cap of 200 cycles (all predictions are clipped to [0, 200]). This affects **5 of 31 rows**.

*Why the plot shows 7 points at 200 and not 5.* The 5 rows are the ones with a flat or positive fitted slope (B0005 at N = 20 and 50, B0006 at N = 50, B0007 at N = 90, B0018 at N = 50), where the cap is set by rule. Two more predictions end up at 200 for a different reason: B0007 at N = 20 and N = 50 have slightly negative slopes (-0.00042 and -0.00069 Ah per cycle), so the line does reach the threshold, but more than 200 cycles ahead, and the final clip to [0, 200] cuts them to 200. In total 7 of the 31 predictions equal the cap (`results/baseline.csv`).

| held-out battery | mean absolute error | median absolute error |
|---|---|---|
| B0005 | 46.2 | 15.2 |
| B0006 | 51.7 | 14.7 |
| B0007 | 48.0 | 25.4 |
| B0018 | 44.3 | 15.1 |

![baseline](figures/baseline_pred_vs_true.png)

The capped points form a horizontal row at 200, far above the diagonal, for true RULs between 11 and 105 cycles (2 points for B0005, 1 for B0006, 3 for B0007, 1 for B0018). Some uncapped predictions are also far off, for example about 100 for a true RUL of about 16 in B0005. The failures have the same cause: a recovery bump inside the last 10 capacities flattens the fitted line, so it either never reaches the threshold or reaches it far too late. This is why the baseline error spikes at N = 50 (the window covers the bumps at 46 to 48, and all four batteries are capped) and at N = 90 (the bump at 90) in Step 9. For B0007 the extrapolation is also simply very long: at N = 20 and N = 50 the fitted slope is only slightly negative, so the crossing lies beyond 200 cycles. Without a bump the baseline is reasonable but tends to underpredict, as in B0007, where several points lie well below the diagonal. The medians (15 to 25 cycles) are much lower than the means (44 to 52), so a few badly wrong predictions dominate.

**Why.** The baseline sets the bar that a model must clear: a machine-learning model is only worth its complexity if it does better than something this simple. If the model were not better, the extra features would carry no information beyond the capacity curve, or four batteries would be too few to learn it. The large errors also show up more in RMSE than in MAE: the baseline's test RMSE is 75.4 cycles against a test MAE of 47.6, while ridge with `signal_rel` has 12.1 against 10.6 (`report/results_summary.md`), so the baseline's failures are concentrated in a few badly wrong predictions.

## Step 8. Models and leave-one-battery-out evaluation

Ridge (`alpha = 1.0`) and a random forest (300 trees, `min_samples_leaf = 2`, `random_state = 0`), each in a pipeline with a `StandardScaler`, trained on three batteries and tested on the fourth. Hyperparameters were fixed, not tuned, because with four batteries tuning on the held-out battery would leak the test set.

Feature sets: `signal` (4 signal features, `Re`, `Rct`, `N`), `signal_rel` (the same, signal features divided by each battery's first-3-cycle value), `signal_rel+cap` (plus `cap_rel`).

Test MAE per held-out battery (cycles):

| model | features | B0005 | B0006 | B0007 | B0018 | mean |
|---|---|---|---|---|---|---|
| baseline | capacity line | 46.2 | 51.7 | 48.0 | 44.3 | 47.6 |
| forest | signal | 5.7 | 30.1 | 12.8 | 12.7 | 15.3 |
| forest | signal_rel | 7.7 | 13.1 | 16.3 | 10.8 | 11.9 |
| forest | signal_rel+cap | 7.8 | 13.6 | 16.2 | 10.5 | 12.0 |
| ridge | signal | 7.7 | 26.9 | 12.9 | 14.9 | 15.6 |
| ridge | signal_rel | 7.0 | 13.2 | 11.3 | 11.1 | 10.6 |
| ridge | signal_rel+cap | 7.0 | 13.3 | 11.3 | 11.0 | 10.7 |

Training and test MAE, mean over held-out batteries:

| model | features | train MAE | test MAE |
|---|---|---|---|
| forest | signal | 4.3 | 15.3 |
| forest | signal_rel | 4.1 | 11.9 |
| forest | signal_rel+cap | 4.1 | 12.0 |
| ridge | signal | 3.9 | 15.6 |
| ridge | signal_rel | 4.6 | 10.6 |
| ridge | signal_rel+cap | 4.6 | 10.7 |

(Both mean columns are computed from unrounded per-battery values, so a mean computed by hand from the rounded numbers in a row can differ by 0.1.) The full table with RMSE is in `report/results_summary.md` and `results/loo_metrics.csv`.

**Choice about capacity as a feature.** My primary feature set is `signal_rel`, with ridge as the best model (mean test MAE 10.6) and the forest reported next to it (11.9). Dividing the signal features by each battery's own first-3-cycle value removes battery-specific offsets, and it lowers the test error for both models (ridge 15.6 to 10.6, forest 15.3 to 11.9), mostly through B0006, which drops from 26.9 to 13.2 (ridge) and from 30.1 to 13.1 (forest). Adding `cap_rel` changes nothing (ridge 10.6 vs 10.7, forest 11.9 vs 12.0), because the signal features already contain the capacity: `duration` times the current is essentially the capacity (05122: 3311 s at 2.01 A = 1.851 Ah), so `signal` is not independent of capacity. Three feature sets were compared on the same four test batteries, so the best score is slightly optimistic.

**Why.**
1. Rows from the same battery are strongly correlated (neighbouring N look alike). A random split would put neighbouring rows of one battery in both train and test, and the model would be tested on batteries it has effectively already seen. Splitting by battery matches the real task: predicting for a battery never seen before.
2. The scaler must be fitted on the training batteries only, inside each fold. Fitting it on all data would let the mean and variance of the test battery influence the training, which is a small leak.
3. Overfitting shows as a training error far below the test error. Here every model fits the training batteries much better than the held-out one: ridge `signal` 3.9 train vs 15.6 test, forest `signal` 4.3 vs 15.3. With `signal_rel` the gap narrows because the test error falls (ridge 4.6 vs 10.6, forest 4.1 vs 11.9), not because the training error rises, so relative features generalise better across batteries, but a gap of a factor 2 to 3 remains. The RMSE shows the same pattern (ridge 5.5 train vs 12.1 test).

## Step 9. How early is early enough?

Criterion: mean MAE (over the batteries available at each N) stays below 10 % of the typical lifetime. Typical lifetime = mean EOL = 92.2 cycles, so the limit is 9.2 cycles.

Mean MAE per N, primary feature set `signal_rel`:

| N | baseline | forest | ridge | batteries present |
|---|---|---|---|---|
| 20 | 68.5 | 17.4 | 13.8 | 4 |
| 30 | 19.0 | 14.1 | 12.7 | 4 |
| 40 | 23.2 | 12.4 | 10.7 | 4 |
| 50 | 157.8 | 12.5 | 12.5 | 4 |
| 60 | 12.3 | 12.5 | 9.9 | 4 |
| 70 | 14.5 | 12.5 | 10.7 | 3 |
| 80 | 14.3 | 10.8 | 5.2 | 2 |
| 90 | 123.9 | 10.4 | 8.7 | 2 |
| 100 | 10.6 | 6.5 | 5.4 | 2 |
| 110 | 2.1 | 1.3 | 7.6 | 1 |
| 120 | 2.1 | 8.1 | 3.1 | 1 |

Smallest N after which the mean MAE stays below 9.2: ridge 80, forest 100, baseline 110. These late N values rest on only two batteries (B0005, B0007) or one (B0007), where the remaining life is short anyway. Over N <= 60, where all four batteries are present, mean MAE is 11.9 (ridge), 13.8 (forest) and 56.2 (baseline, inflated by the capped rows), so **no method meets the criterion on all four batteries**.

![MAE vs N](figures/mae_vs_N.png)

![predicted vs true, held-out B0006](figures/pred_vs_true_heldout.png)

![forest importances](figures/forest_importance.png)

**Answer in one sentence.** With only the first 20 discharges, ridge predicts the RUL of an unseen battery with a mean error of 13.8 cycles (forest 17.4, baseline 68.5) and with 60 discharges 9.9 cycles (forest 12.5, baseline 12.3), but over N <= 60 no method reaches the 9.2-cycle criterion on all four batteries, and ridge stays below it only from N = 80, which rests on two batteries.

In the MAE-vs-N plot, ridge stays between about 10 and 14 cycles up to N = 70 and falls below the 9.2 line only from N = 80. The individual batteries differ a lot at the same N (at N = 20 the ridge error ranges from under 1 cycle for B0005 to about 23 for B0018), which is another reason four batteries cannot support a precise claim. The baseline curve is dominated by the spikes at N = 50 and N = 90 (Step 7).

In the predicted-vs-true plot for the held-out B0006, both models lie above the diagonal at all five observation points, i.e. they overpredict, by roughly 8 to 25 cycles (values read off the plot). B0006 has the shortest life (EOL 61, against 77, 106 and 125) and ages fastest: its `t_3v5` and `v_at_600s` fall further than in any other battery. A model trained on the other three batteries, whose lifetimes are all longer, tends to predict lifetimes closer to what it saw in training, and with only three training batteries it cannot extrapolate to a faster-aging cell. This is a plausible explanation that I have not tested.

In the importance plot, impedance has the highest summed importance (0.447), but that is the sum of two columns (`Re` and `Rct`). The three voltage and duration features together add up to about 0.52 (`duration` 0.22, `t_3v5` 0.17, `v_at_600s` 0.13), and because they are strongly correlated the forest splits the importance between them somewhat arbitrarily, so no single one of them should be read as "the" predictor. `temp_mean` (about 0.02) and `N` (about 0.01) contribute almost nothing. `Re` and `Rct` are not normalised per battery, so part of their importance may be battery identity rather than aging.

**Why.** The error shrinks as N grows because more of the aging signal is visible, and because less life is left: when the true RUL is small, even a poor prediction cannot be far off. This is why the numbers near the end of life can look good for a trivial reason (the baseline reaches 2.1 at N = 110 only because the remaining RUL of B0007 is about 15 cycles), and why the late-N means, which rest on one or two long-lived batteries, should not be over-read. Four batteries can support a proof of concept: early features carry information about RUL beyond what the capacity curve gives, and ridge on relative features beats the baseline on every held-out battery. They cannot support reliable error estimates, confidence intervals, hyperparameter tuning, or claims about batteries with other cutoffs, temperatures or loads.

## Step 10. Pipeline

Snakemake with one rule per stage; every script is listed as an input of its rule, so editing a script reruns that rule and everything downstream. The numbered raw CSV files are not listed individually, so the pipeline assumes the raw data does not change.

| Experiment | What Snakemake did |
|---|---|
| (a) delete `results/`, run | It found the files in `results/` missing and reran the rules that produce them, and because those outputs were then newer than the files built from them, it also reran everything downstream (figures, report, `all`). |
| (b) run again | "Nothing to be done (all requested files are present and up to date)". All outputs exist and are newer than all their inputs (data and scripts), so there is nothing to recompute. |
| (c) change only wording in `report.py` | only `report` and `all` reran (reason: updated input `source/report.py`) |
| (d) threshold 0.8 -> 0.75 | `step4_end_of_life`, `step6_dataset`, `step7_baseline`, `step8_models`, `step9_plots`, `report`, `all` reran; `step1`, `step2`, `step3`, `step5` did not |

Experiment (d) is what I want from a pipeline: only the stages that depend on the threshold, and the stages downstream of them, are recomputed. This saves time, and it guarantees that every table and figure matches the new setting, without me having to remember which steps to rerun by hand (and risk a README that mixes numbers from two thresholds).

**Sensitivity to the EOL threshold** (a by-product of experiment (d)):

| | threshold 0.80 | threshold 0.75 |
|---|---|---|
| EOL cycles (B0005, B0006, B0007, B0018) | 106, 61, 125, 77 | 128, 73, 162, 102 |
| dataset rows | 31 | 41 |
| typical lifetime / criterion | 92.2 / 9.2 | 116.2 / 11.6 |
| ridge test MAE (`signal_rel`) | 10.6 | 18.2 |
| forest test MAE (`signal_rel`) | 12.0 | 21.9 |

The target changes with the threshold, so these MAE values are not strictly comparable. All final results in this README use 0.8.

## Limitations

There are only four batteries, all tested at one temperature and load, and with different discharge cutoffs, so the results show feasibility, not a validated predictor. Rows at neighbouring N from the same battery are strongly correlated, so the 31 rows are not 31 independent samples. The means at late N rest on one or two batteries. The baseline's mean error depends on the cap: 7 of its 31 predictions sit at 200, so a different cap would change its numbers. The 0.75 result (ridge MAE 18.2 vs 10.6) shows that the answer depends on how end of life is defined. The first 19 discharges have no impedance measurement, so the earliest observation point is N = 20. The hyperparameters were not tuned (deliberately, to avoid leaking the test battery), so the models may be somewhat better or worse than shown, and three feature sets were compared on the same test batteries, so the best score is slightly optimistic.

## Data and references

- NASA Li-ion battery aging data (Saha and Goebel, 2007). The CSV conversion used here is the Kaggle one: https://www.kaggle.com/datasets/patrickfleith/nasa-battery-dataset/data
- Related work: Severson et al., "Data-driven prediction of battery cycle life before capacity degradation", Nature Energy, 2019.
