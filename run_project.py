"""Train, compare, evaluate, and save the agricultural text classifier."""

from agricultural_classifier import train_and_evaluate


if __name__ == "__main__":
    comparison, selected_model = train_and_evaluate()
    print("Selected using a validation split:", selected_model)
    print("\nHeld-out test metrics (reported for comparison, not model selection):")
    print(comparison.to_string(index=False))
    print("\nSaved model: models/agricultural_model.pkl")
    print("Saved plots and reports: results/")
