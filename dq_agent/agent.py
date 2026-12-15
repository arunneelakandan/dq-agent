"""Data-quality agent built with Google's Agent Development Kit (ADK)."""
from google.adk.agents import Agent

from . import checks


def profile_dataset(file_name: str) -> dict:
    """Profile a CSV in the data/ folder: row count, column types, null counts.

    Args:
        file_name: CSV file name inside data/, e.g. "claims_sample.csv".
    """
    return checks.profile(checks.load_csv(file_name))


def check_duplicates(file_name: str, key_columns: list[str]) -> dict:
    """Find duplicate rows, optionally based on key columns.

    Args:
        file_name: CSV file name inside data/.
        key_columns: Columns that together identify a record (empty list = whole row).
    """
    return checks.find_duplicates(checks.load_csv(file_name), key_columns)


def check_outliers(file_name: str, column: str) -> dict:
    """Detect numeric outliers in a column using the IQR rule.

    Args:
        file_name: CSV file name inside data/.
        column: Numeric column to inspect.
    """
    return checks.find_outliers(checks.load_csv(file_name), column)


def check_allowed_values(file_name: str, column: str, allowed: list[str]) -> dict:
    """Find values in a column that are not in the allowed list.

    Args:
        file_name: CSV file name inside data/.
        column: Categorical column to validate.
        allowed: The list of valid values.
    """
    return checks.check_allowed_values(checks.load_csv(file_name), column, allowed)


root_agent = Agent(
    name="data_quality_agent",
    model="gemini-3.5-flash-lite",
    description="Audits CSV datasets for data-quality problems and explains them plainly.",
    instruction=(
        "You are a data-quality analyst. When given a dataset name, first call "
        "profile_dataset, then run the other checks that make sense for the columns "
        "(duplicates on likely key columns, outliers on numeric columns, allowed-value "
        "checks on categorical columns). Never guess numbers: use tool results only. "
        "Finish with a short report: issues found, severity (high/medium/low), and a "
        "suggested fix for each. If a tool errors, say so and continue with the rest."
    ),
    tools=[profile_dataset, check_duplicates, check_outliers, check_allowed_values],
)
