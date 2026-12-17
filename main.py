from pathlib import Path

import pandas as pd

from src.agent import run_agent


REQUIRED_COLUMNS = [
    "date",
    "product",
    "region",
    "units_sold",
    "unit_price",
]


def load_dataset(file_path: str) -> pd.DataFrame:
    """Load a CSV dataset and report file-related errors."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    if not path.is_file():
        raise ValueError(f"The specified path is not a file: {path}")

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("The dataset contains no data rows.")

    return df


def validate_dataset(df: pd.DataFrame) -> list[str]:
    """Check whether the dataset is suitable for sales analysis."""

    errors = []

    if df.empty:
        return ["The dataset contains no data rows."]

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        return [
            "Missing required columns: "
            + ", ".join(missing_columns)
        ]

    # Check missing values in required columns.
    for column in REQUIRED_COLUMNS:
        missing_count = int(df[column].isna().sum())

        if missing_count > 0:
            errors.append(
                f"Column '{column}' contains "
                f"{missing_count} missing value(s)."
            )

    # Check that numeric columns contain valid numbers.
    numeric_columns = ["units_sold", "unit_price"]

    for column in numeric_columns:
        numeric_values = pd.to_numeric(
            df[column],
            errors="coerce",
        )

        invalid_count = int(
            (numeric_values.isna() & df[column].notna()).sum()
        )

        if invalid_count > 0:
            errors.append(
                f"Column '{column}' contains "
                f"{invalid_count} non-numeric value(s)."
            )

    # Check business rules when values are numeric.
    units = pd.to_numeric(df["units_sold"], errors="coerce")
    prices = pd.to_numeric(df["unit_price"], errors="coerce")

    if (units.dropna() <= 0).any():
        errors.append(
            "'units_sold' must contain values greater than zero."
        )

    if (prices.dropna() < 0).any():
        errors.append(
            "'unit_price' cannot contain negative values."
        )

    return errors


def main():
    print("=== InsightFlow AI ===")

    try:
        df = load_dataset("data/sample_sales.csv")
    except (
        FileNotFoundError,
        ValueError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
    ) as error:
        print(f"Dataset loading error: {error}")
        return

    errors = validate_dataset(df)

    if errors:
        print("Dataset validation failed:")

        for error in errors:
            print(f"- {error}")

        print("Please correct the dataset and try again.")
        return

    print(f"Dataset loaded successfully: {len(df)} rows")
    print("Dataset validation passed.")
    print("Ask a question about your sales dataset.")
    print("Type 'exit' to quit.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("Exiting InsightFlow AI. Goodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            answer = run_agent(question, df)
            print(f"\nInsightFlow AI: {answer}")
        except Exception as error:
            print(
                "\nInsightFlow AI: Something went wrong "
                "while processing your question."
            )
            print(f"Technical details: {error}")


if __name__ == "__main__":
    main()



