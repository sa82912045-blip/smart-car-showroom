
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from ml_model.predict_price import predict_car_price
from database.db_postgres import get_connection

load_dotenv()


# Search cars from PostgreSQL database
def search_cars(
    max_budget: float,
    make: str = "",
    city: str = ""
):
    """Search all matching cars and return the 12 cheapest results."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            query = """
                SELECT *
                FROM cars
                WHERE price_lakh <= %s
            """

            parameters = [max_budget]

            if make:
                query += " AND make ILIKE %s"
                parameters.append(f"%{make}%")

            if city:
                query += " AND city ILIKE %s"
                parameters.append(f"%{city}%")

            query += """
                ORDER BY price_lakh ASC
                LIMIT 12
            """

            cursor.execute(query, parameters)
            return cursor.fetchall()


# Create AI buying chat session
def create_buying_chat():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found in .env file.")

    client = genai.Client(api_key=api_key)

    chat = client.chats.create(
        model="gemini-3.5-flash-lite",

        config=types.GenerateContentConfig(

            system_instruction="""
            You are an AI Car Buying Assistant
            for a car showroom in Pakistan.

            You have two tools:

            1. search_cars:
               Search actual available cars in the showroom database
               using budget, brand and city.

            2. predict_car_price:
               Predict an estimated car price using the trained
               Machine Learning model.

            Your responsibilities:

            - Understand customer car requirements.
            - Identify budget, car brand and city.
            - Use search_cars for actual showroom inventory.
            - Use predict_car_price for estimated car prices.
            - Never invent car listings or prices.
            - Clearly distinguish predicted prices from actual
              showroom listing prices.
            - If no matching cars are found, inform the customer.
            - Explain results in simple language.

            Budget is in Pakistani lakh.
            Predicted prices are in PKR and lakh.

            For car price prediction, collect:
            make, model_name, year, km_driven, fuel,
            and transmission.

            Do not use a predicted price as proof that a car
            is available in the showroom.

            Respond in simple language.
            """,

            tools=[
                search_cars,
                predict_car_price
            ],

            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=False
                )
            )
        )
    )

    return client, chat


# Send customer message to AI
def ask_buying_agent(chat, user_message):

    response = chat.send_message(user_message)

    return response.text
