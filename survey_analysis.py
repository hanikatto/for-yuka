from pathlib import Path
import pandas as pd
from scipy.stats import wilcoxon, ttest_rel


def main():
    input_file = "data.csv"
    output_file = "item_level_summary_results.csv"

    input_path = Path(input_file)
    if not input_path.exists():
        raise FileNotFoundError(
            f"Could not find '{input_file}' in the current folder."
        )

    df = pd.read_csv(input_path)

    required_cols = ["pre", "post", "diff"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    # Convert to numeric just in case
    df["pre"] = pd.to_numeric(df["pre"], errors="coerce")
    df["post"] = pd.to_numeric(df["post"], errors="coerce")
    df["diff"] = pd.to_numeric(df["diff"], errors="coerce")

    # Keep usable rows only
    df = df.dropna(subset=["pre", "post", "diff"]).copy()

    if len(df) == 0:
        raise ValueError("No usable rows found.")

    # Descriptive summaries
    n_items = len(df)
    mean_pre = df["pre"].mean()
    mean_post = df["post"].mean()
    mean_diff = df["diff"].mean()
    median_diff = df["diff"].median()

    # Wilcoxon signed-rank test on paired item means
    # This is exploratory only: the unit is ITEM, not PARTICIPANT
    try:
        w_stat, w_p = wilcoxon(df["pre"], df["post"], zero_method="wilcox", alternative="two-sided")
    except ValueError:
        w_stat, w_p = None, None

    # Paired t-test on paired item means
    t_stat, t_p = ttest_rel(df["post"], df["pre"])

    # Rank items by improvement
    df_ranked = df.sort_values(by="diff", ascending=False).copy()
    df_ranked["improved"] = df_ranked["diff"] > 0

    # Save ranked item table
    df_ranked.to_csv(output_file, index=False)

    print("\n===== ITEM-LEVEL EXPLORATORY ANALYSIS =====")
    print(f"Number of items: {n_items}")
    print(f"Average pre mean across items:  {mean_pre:.3f}")
    print(f"Average post mean across items: {mean_post:.3f}")
    print(f"Average item difference:        {mean_diff:.3f}")
    print(f"Median item difference:         {median_diff:.3f}")

    print("\nWilcoxon signed-rank test across item means (exploratory):")
    print(f"W = {w_stat}, p = {w_p}")

    print("\nPaired t-test across item means (exploratory):")
    print(f"t = {t_stat:.4f}, p = {t_p:.6f}")

    print(f"\nRanked item table saved to: {output_file}")

    print("\nTop 10 most improved items:")
    display_cols = [col for col in df_ranked.columns if col in ["no", "Survey Question Item (Abridged)", "pre", "post", "diff"]]
    print(df_ranked[display_cols].head(10).to_string(index=False))

    print("\nIMPORTANT:")
    print("This analysis treats survey ITEMS as the unit of analysis.")
    print("It does NOT test whether individual students significantly improved.")
    print("For a valid pre/post treatment-effect test, you need participant-level paired data.")


if __name__ == "__main__":
    main()