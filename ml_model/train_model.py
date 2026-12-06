
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Load cleaned dataset
df = pd.read_csv("ml_model/cleaned_cars.csv")

# Select input features
X = df[
    ["Make", "Model", "Year", "KM's driven", "Fuel", "Transmission"]
]

# Select target variable
y = df["Price"]

# Separate categorical and numerical features
categorical_features = [
    "Make", "Model", "Fuel", "Transmission"
]

numerical_features = [
    "Year", "KM's driven"
]

# Convert text categories into numerical representation
preprocessor = ColumnTransformer(
    transformers=[
        ("categorical", OneHotEncoder(handle_unknown="ignore"),
         categorical_features),
        ("numerical", "passthrough", numerical_features)
    ]
)

# Create Random Forest model
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            min_samples_leaf=2,
            n_jobs=-1
        ))
    ]
)

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)

# Train the model
print("Training started...")
model.fit(X_train, y_train)

# Predict prices for test data
predictions = model.predict(X_test)

# Evaluate model
mae = mean_absolute_error(y_test, predictions)
rmse = mean_squared_error(y_test, predictions) ** 0.5
r2 = r2_score(y_test, predictions)

print("\nModel Evaluation")
print("------------------------")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("MAE:", round(mae), "PKR")
print("MAE in lakh:", round(mae / 100000, 2))
print("RMSE:", round(rmse), "PKR")
print("R2 Score:", round(r2, 4))

# Save trained model
joblib.dump(model, "ml_model/car_price_model.pkl")

print("\nModel saved successfully!")
