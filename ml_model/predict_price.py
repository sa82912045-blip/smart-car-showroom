
import joblib
import pandas as pd

# Load trained ML model
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "car_price_model.pkl"

model = joblib.load(MODEL_PATH)


def predict_car_price(
    make: str,
    model_name: str,
    year: int,
    km_driven: int,
    fuel: str,
    transmission: str
):
    """Predict car price in PKR and lakh."""

    car = pd.DataFrame([{
        "Make": make,
        "Model": model_name,
        "Year": year,
        "KM's driven": km_driven,
        "Fuel": fuel,
        "Transmission": transmission
    }])

    predicted_price = model.predict(car)[0]

    return {
        "predicted_price_pkr": round(float(predicted_price)),
        "predicted_price_lakh": round(float(predicted_price) / 100000, 2)
    }


# Test the prediction function
if __name__ == "__main__":
    result = predict_car_price(
        make="Toyota",
        model_name="Corolla GLI",
        year=2020,
        km_driven=50000,
        fuel="Petrol",
        transmission="Automatic"
    )

    print("Predicted Price:", result["predicted_price_pkr"], "PKR")
    print("Predicted Price:", result["predicted_price_lakh"], "Lakh")
