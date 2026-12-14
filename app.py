"""Streamlit interface for agricultural text classification."""

import streamlit as st

from agricultural_classifier import MODEL_PATH, predict_text


st.set_page_config(
    page_title="Agricultural Text Classifier",
    page_icon="🌱",
    layout="centered",
)
st.title("Agricultural Text Classification")
st.markdown(
    "Classify agricultural questions and observations into **Crop Disease, "
    "Fertilizer, Crop Management, Weather, Soil, Irrigation,** or **Pest Management**. "
    "The model combines word-level TF-IDF, character-level TF-IDF, and text statistics."
)

user_text = st.text_area(
    "Enter an agricultural sentence",
    placeholder="Example: Yellow spots are spreading across the lower leaves of my tomato plants.",
    max_chars=5000,
    height=140,
)

if st.button("Predict category", type="primary"):
    if not user_text.strip():
        st.warning("Enter a sentence before requesting a prediction.")
    elif not MODEL_PATH.is_file():
        st.error("The trained model is missing. Run `python run_project.py` first.")
    else:
        try:
            category, confidence = predict_text(user_text)
        except (ValueError, FileNotFoundError) as error:
            st.error(str(error))
        else:
            st.success(f"Predicted category: **{category}**")
            st.metric("Model confidence", f"{confidence:.1%}")
            st.caption(
                "Confidence is the selected model's estimated probability, not a guarantee."
            )

st.caption("Educational demonstration; verify agronomic decisions with a qualified advisor.")
