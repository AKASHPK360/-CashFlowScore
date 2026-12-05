import sys
import pandas as pd
from services.predictor import predict_score


def main():

    if len(sys.argv) != 2:
        print("Usage: python offline/offline_score.py <excel_file>")
        return

    input_file = sys.argv[1]

    df = pd.read_excel(input_file, engine="openpyxl")

    # Remove label column if present
    if "score_label" in df.columns:
        df = df.drop(columns=["score_label"])

    scores = []
    decisions = []

    for _, row in df.iterrows():

        score, probability = predict_score(row.to_dict())

        scores.append(score)

        if score >= 70:
            decisions.append("Approved")
        else:
            decisions.append("Rejected")

    df["Score"] = scores
    df["Decision"] = decisions

    output_file = "offline/scored_output.xlsx"

    df.to_excel(output_file, index=False, engine="openpyxl")

    print(f"✅ Offline scoring complete!")
    print(f"📄 Output saved to: {output_file}")


if __name__ == "__main__":
    main()