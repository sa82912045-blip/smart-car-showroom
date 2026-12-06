

import os
import joblib
import pandas as pd
from database.db_postgres import save_selling_request

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


# Load trained ML model
MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "ml_model"
    / "car_price_model.pkl"
)

trained_model = joblib.load(MODEL_PATH)


# ML price prediction function
def estimate_car_price(
    make: str,
    model_name: str,
    year: int,
    mileage_km: int,
    fuel: str,
    transmission: str
) -> dict:
    make = make.strip().title()
    fuel = fuel.strip().title()
    transmission = transmission.strip().title()
    print(
        "INPUT RECEIVED:",
        make,
        model_name,
        year,
        mileage_km,
        fuel,
        transmission
    )

    car = pd.DataFrame([{
        "Make": make,
        "Model": model_name,
        "Year": year,
        "KM's driven": mileage_km,
        "Fuel": fuel,
        "Transmission": transmission
    }])

    predicted_price = trained_model.predict(car)[0]

    print("ML PREDICTION:", predicted_price)

    return {
        "predicted_price_pkr": round(float(predicted_price)),
        "predicted_price_lakh": round(
            float(predicted_price) / 100000, 2
        )
    }

# Submit customer selling request
# Submit customer selling request
def submit_selling_request(
    customer_name: str,
    phone: str,
    make: str,
    model_name: str,
    year: int,
    mileage_km: int,
    fuel: str,
    transmission: str
) -> dict:

    # Get price from trained ML model
    price_result = estimate_car_price(
        make,
        model_name,
        year,
        mileage_km,
        fuel,
        transmission
    )

    # Save customer request in database
    save_selling_request(
        customer_name,
        phone,
        make,
        model_name,
        year,
        mileage_km,
        fuel,
        transmission,
        price_result["predicted_price_lakh"]
    )

    return {
        "status": "submitted",
        "estimated_price_lakh": price_result["predicted_price_lakh"],
        "message": "Selling request saved successfully."
    }
    # Get price from trained ML model
    price_result = estimate_car_price(
        make,
        model_name,
        year,
        mileage_km,
        fuel,
        transmission
    )

    # Save customer request in database
    save_selling_request(
        make,
        model_name,
        year,
        mileage_km,
        fuel,
        transmission,
        price_result["predicted_price_lakh"]
    )

    return {
        "status": "submitted",
        "estimated_price_lakh": price_result["predicted_price_lakh"],
        "message": "Selling request saved successfully."
    }



# Create Gemini Selling Agent
def create_selling_chat():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found.")

    client = genai.Client(api_key=api_key)

    chat = client.chats.create(
        model="gemini-3.5-flash-lite",

        config=types.GenerateContentConfig(

            system_instruction="""
            You are an AI Car Selling Assistant
            for a car showroom in Pakistan.

            Your job is to help customers estimate
            the selling price of their cars and
            submit selling requests.

            Collect these six details:
            1. Car make
            2. Car model
            3. Manufacturing year
            4. Mileage in kilometers
            5. Fuel type
            6. Transmission type

            If any detail is missing, ask the customer
            for that detail.

            PRICE ESTIMATION:

            Once all six details are available,
            call the estimate_car_price tool.

            Use the exact predicted_price_lakh returned
            by the tool. Never change, calculate,
            round differently, or invent the price.

            Always explain that this is an ML-based
            estimated price, not a guaranteed selling price.

            SELLING REQUEST SUBMISSION:

            After providing the price estimate, ask
            the customer whether they want to submit
            a selling request to the showroom.

            Do not submit any request without
            explicit customer confirmation.

            If the customer agrees, call the
            submit_selling_request tool with all
            six car details.

            If the customer declines, do not save
            any request.

            After successful submission, tell the
            customer that their selling request
            has been saved and is Pending admin review.

            Never claim a request was submitted
            unless the tool confirms success.

            Respond in simple language.
            """,

            tools=[
                estimate_car_price,
                submit_selling_request
            ],

            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=False
                )
            )
        )
    )

    return client, chat


# Send customer message
def ask_selling_agent(chat, user_message):

    response = chat.send_message(user_message)

    print("DEBUG HISTORY:", chat.get_history())

    return response.text

