from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def main():
    input_file = "item_level_summary_results.csv"
    output_file = "survey_question_changes.png"

    input_path = Path(input_file)
    if not input_path.exists():
        raise FileNotFoundError(
            f"Could not find '{input_file}' in the current folder."
        )

    # Read data
    df = pd.read_csv(input_path)

    # Check required columns
    required_cols = ["no", "Survey Question Item (Abridged)", "pre", "post", "diff"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    # Sort by question number so items appear in original order
    df = df.sort_values("no").reset_index(drop=True)

    # Create shorter labels like "Q1: Easy to talk..."
    df["label"] = df["no"].astype(str).apply(lambda x: f"Q{x}") + ": " + df["Survey Question Item (Abridged)"]

    # Plot setup
    fig_height = max(8, len(df) * 0.45)
    fig, ax = plt.subplots(figsize=(12, fig_height))

    y_positions = range(len(df))

    # Draw line between pre and post for each question
    for i, row in df.iterrows():
        ax.plot(
            [row["pre"], row["post"]],
            [i, i],
            linewidth=2
        )

    # Plot pre and post points
    ax.scatter(df["pre"], y_positions, s=60, label="Pre")
    ax.scatter(df["post"], y_positions, s=60, label="Post")

    # Add labels and formatting
    ax.set_yticks(list(y_positions))
    ax.set_yticklabels(df["label"])
    ax.set_xlabel("Mean Score")
    ax.set_ylabel("Survey Question")
    ax.set_title("Pre- and Post-Treatment Mean Scores by Survey Question")
    ax.set_xlim(1, 5)  # Likert scale range
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.legend()

    # Invert y-axis so Q1 is at top
    ax.invert_yaxis()

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches="tight")
    plt.show()

    print(f"Graph saved to: {output_file}")


if __name__ == "__main__":
    main()