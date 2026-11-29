FIGURES = [
    "figures/capacity_vs_cycle.png",
    "figures/two_discharges.png",
    "figures/capacity_check_B0005.png",
    "figures/eol.png",
    "figures/features.png",
    "figures/baseline_pred_vs_true.png",
    "figures/mae_vs_N.png",
    "figures/pred_vs_true_heldout.png",
    "figures/forest_importance.png",
]

rule all:
    input:
        "report/results_summary.md",
        "results/capacity_check_B0005.csv",
        FIGURES,

rule step1_metadata:
    input:
        "data/raw/metadata.csv",
        "source/load.py",
        "source/step1.py",
    output:
        "figures/capacity_vs_cycle.png",
    shell:
        "python source/step1.py"

rule step2_discharge_files:
    input:
        "data/sample/05122.csv",
        "data/sample/05734.csv",
        "source/step2.py",
    output:
        "figures/two_discharges.png",
    shell:
        "python source/step2.py"

rule step3_capacity_check:
    input:
        "data/raw/metadata.csv",
        "source/load.py",
        "source/capacity.py",
        "source/step3.py",
    output:
        "results/capacity_check_B0005.csv",
        "figures/capacity_check_B0005.png",
    shell:
        "python source/step3.py"

rule step4_end_of_life:
    input:
        "data/raw/metadata.csv",
        "source/load.py",
        "source/step4.py",
    output:
        "figures/eol.png",
    shell:
        "python source/step4.py"

rule step5_features:
    input:
        "data/raw/metadata.csv",
        "source/load.py",
        "source/features.py",
        "source/step5.py",
    output:
        "results/features.csv",
        "figures/features.png",
    shell:
        "python source/step5.py"

rule step6_dataset:
    input:
        "results/features.csv",
        "data/raw/metadata.csv",
        "source/load.py",
        "source/step4.py",
        "source/dataset.py",
    output:
        "results/dataset.csv",
    shell:
        "python source/dataset.py"

rule step7_baseline:
    input:
        "results/dataset.csv",
        "data/raw/metadata.csv",
        "source/load.py",
        "source/step4.py",
        "source/baseline.py",
        "source/step7.py",
    output:
        "results/baseline.csv",
        "figures/baseline_pred_vs_true.png",
    shell:
        "python source/step7.py"

rule step8_models:
    input:
        "results/dataset.csv",
        "results/baseline.csv",
        "source/step8.py",
    output:
        "results/loo_metrics.csv",
        "results/loo_predictions.csv",
    shell:
        "python source/step8.py"

rule step9_plots:
    input:
        "results/loo_predictions.csv",
        "results/dataset.csv",
        "source/step9.py",
    output:
        "figures/mae_vs_N.png",
        "figures/pred_vs_true_heldout.png",
        "figures/forest_importance.png",
    shell:
        "python source/step9.py"

rule report:
    input:
        "results/loo_metrics.csv",
        "results/dataset.csv",
        "source/report.py",
    output:
        "report/results_summary.md",
    shell:
        "python source/report.py"