
import hashlib
from io import BytesIO

import pandas as pd
import streamlit as st

from main import validate_dataset


def initialize_session_state():
    """Initialize shared application state."""

    defaults = {
        "messages": [],
        "dataset": None,
        "dataset_key": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_dataset_uploader():
    """Display the sidebar CSV uploader and validate uploaded data."""

    with st.sidebar:
        st.header("📁 Dataset")

        uploaded_file = st.sidebar.file_uploader(
            "Upload a CSV file",
            type=["csv"],
            key="dataset_uploader",
        )

        st.caption(
            "Required columns: date, product, region, "
            "units_sold, unit_price"
        )

    if uploaded_file is not None:

        try:
            # Read the uploaded file as bytes.
            file_bytes = uploaded_file.getvalue()

            # Generate a unique identifier using file content.
            file_hash = hashlib.sha256(file_bytes).hexdigest()

            dataset_key = (
                uploaded_file.name,
                uploaded_file.size,
                file_hash,
            )

            # Process only when a new dataset is uploaded.
            if dataset_key != st.session_state.dataset_key:

                df = pd.read_csv(BytesIO(file_bytes))

                if df.empty:
                    raise ValueError("The uploaded CSV is empty.")

                validation_errors = validate_dataset(df)

                if validation_errors:
                    raise ValueError(
                        "Dataset validation failed:\n- "
                        + "\n- ".join(validation_errors)
                    )

                # Save the dataset only after successful validation.
                st.session_state.dataset = df
                st.session_state.dataset_key = dataset_key

                # Reset conversation for the new dataset.
                st.session_state.messages = []

                st.sidebar.success(
                    f"Successfully loaded: {uploaded_file.name}"
                )

        except Exception as error:
            st.session_state.dataset = None
            st.session_state.dataset_key = None
            st.session_state.messages = []

            st.error(f"Could not load this dataset: {error}")

    return st.session_state.dataset
