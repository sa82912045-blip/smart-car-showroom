
import streamlit as st

from agents.buying_agent import (
    create_buying_chat,
    ask_buying_agent
)
from agents.selling_agent import (
    estimate_car_price,
    submit_selling_request
)

from database.db import (
    create_database,
    get_all_cars,
    add_car,
    update_car,
    delete_car,
    get_all_selling_requests,
    update_selling_request_status
)


# Initialize database
create_database()

st.set_page_config(
    page_title="Smart Car Showroom",
    page_icon="🚗",
    layout="wide"
)



# -------------------------
# WEBSITE NAVIGATION
# -------------------------


# -------------------------
# WEBSITE DESIGN AND THEME
# -------------------------

st.markdown("""
<style>

/* =====================================
   SMART CARS - DESIGN SYSTEM
===================================== */

:root {
    --primary: #163653;
    --primary-dark: #102A43;
    --accent: #0D9488;
    --accent-hover: #0F766E;
    --background: #F4F7FA;
    --surface: #FFFFFF;
    --text: #263445;
    --muted: #64748B;
    --border: #DFE7EF;
    --radius: 14px;
}

/* Main application */

.stApp {
    background: var(--background) !important;
    color: var(--text) !important;
    font-family: Arial, sans-serif !important;
}

.block-container {
    max-width: 1250px !important;
    padding: 1.5rem 2rem 3rem !important;
}

/* Consistent typography */

h1 {
    font-size: 32px !important;
    line-height: 1.25 !important;
    color: var(--primary-dark) !important;
}

h2 {
    font-size: 26px !important;
    line-height: 1.3 !important;
    color: var(--primary-dark) !important;
}

h3 {
    font-size: 21px !important;
    line-height: 1.35 !important;
    color: var(--primary) !important;
}

h4, h5, h6 {
    font-size: 18px !important;
    color: var(--primary) !important;
}

p, li, label, .stMarkdown {
    font-size: 15px;
    line-height: 1.65;
    color: var(--text);
}

small, .stCaption {
    font-size: 13px !important;
    color: var(--muted) !important;
}

/* Brand */

.nav-brand {
    font-size: 28px !important;
    font-weight: 800 !important;
    letter-spacing: 1px;
    color: var(--primary) !important;
}

.brand-accent {
    color: var(--accent) !important;
}

/* Navigation */

.stRadio [role="radiogroup"] {
    background: var(--surface);
    padding: 10px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    gap: 8px;
}

.stRadio [role="radiogroup"] label {
    color: var(--primary) !important;
    font-size: 14px !important;
    font-weight: 600;
}

/* Hero section */

.hero {
    background: linear-gradient(120deg, #102A43, #245779);
    padding: 55px 45px;
    border-radius: 18px;
    margin: 22px 0 32px;
    box-shadow: 0 8px 25px rgba(16, 42, 67, 0.12);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 40px !important;
    font-weight: 800 !important;
}

.hero p {
    color: #E2EAF2 !important;
    font-size: 17px !important;
}

.hero-tag {
    color: #75D8D0 !important;
    font-size: 12px !important;
    font-weight: 700;
    letter-spacing: 2px;
}

/* Service cards */

.feature-card {
    background: var(--surface);
    padding: 24px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    min-height: 165px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    transition: 0.2s ease;
}

.feature-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 9px 22px rgba(15, 23, 42, 0.09);
}

.feature-card h3 {
    font-size: 21px !important;
    color: var(--primary) !important;
}

.feature-card p {
    font-size: 14px !important;
    color: var(--muted) !important;
}

/* Standard cards and containers */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface);
    border: 1px solid var(--border) !important;
    border-radius: var(--radius);
}

/* Input fields */

.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
[data-baseweb="select"] > div {
    min-height: 42px;
    background: #FFFFFF !important;
    color: var(--text) !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
    font-size: 14px !important;
}

input::placeholder,
textarea::placeholder {
    color: #94A3B8 !important;
}

/* Form layout */

div[data-testid="stForm"] {
    background: var(--surface);
    padding: 24px;
    border: 1px solid var(--border);
    border-radius: var(--radius);
}

/* Buttons */

.stButton button,
.stFormSubmitButton button {
    min-height: 42px;
    padding: 8px 18px;
    background: var(--accent) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--accent) !important;
    border-radius: 8px !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    transition: 0.2s ease;
}

.stButton button p,
.stFormSubmitButton button p {
    color: #FFFFFF !important;
    font-size: 14px !important;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: var(--accent-hover) !important;
    border-color: var(--accent-hover) !important;
}

/* Metrics */

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: var(--muted) !important;
    font-size: 13px !important;
}

[data-testid="stMetricValue"] {
    color: var(--accent) !important;
    font-size: 28px !important;
}

/* AI Assistant chat */

[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    margin-bottom: 12px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] strong {
    color: var(--text) !important;
    font-size: 15px !important;
    line-height: 1.65 !important;
}

[data-testid="stChatInput"] {
    background: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 12px !important;
}

[data-testid="stChatInput"] textarea {
    color: var(--text) !important;
    background: #FFFFFF !important;
    font-size: 15px !important;
}

/* Data tables */

[data-testid="stDataFrame"] {
    background: #FFFFFF !important;
    border: 1px solid var(--border);
    border-radius: 10px;
}

/* Alerts */

[data-testid="stAlert"] {
    border-radius: 10px;
    font-size: 14px;
}

/* Dividers */

hr {
    border-color: var(--border) !important;
}

/* Responsive spacing */

@media (max-width: 768px) {
    .block-container {
        padding: 1rem !important;
    }

    .hero {
        padding: 30px 22px;
    }

    .hero h1 {
        font-size: 30px !important;
    }
}

</style>
""", unsafe_allow_html=True)

# -------------------------
# WEBSITE BRANDING
# -------------------------

st.markdown("""
<div class="nav-brand">
    SMART<span class="brand-accent">CARS</span>
    <span style="
        font-size: 13px;
        color: #64748B;
        font-weight: 400;
        letter-spacing: 0;
        margin-left: 10px;
    ">
        YOUR SMART CAR MARKETPLACE
    </span>
</div>
""", unsafe_allow_html=True)


# -------------------------
# WEBSITE NAVIGATION
# -------------------------

selected_page = st.radio(
    "Website Navigation",
    [
        "Home",
        "Buy Cars",
        "Sell Your Car",
        "AI Assistant",
        "Admin Dashboard"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()



# -------------------------
# HOME PAGE
# -------------------------

if selected_page == "Home":

    # Get live inventory from database
    home_cars = get_all_cars()

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">YOUR SMART CAR MARKETPLACE</div>
        <h1>Find the Car That<br>Fits Your Life.</h1>
        <p>
            Discover available cars, get machine-learning
            price estimates and make smarter car-buying decisions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Inventory overview
    st.markdown("## Showroom Overview")

    total_cars = len(home_cars)
    total_cities = len(set(
        car["city"] for car in home_cars if car.get("city")
    ))
    total_brands = len(set(
        car["make"] for car in home_cars if car.get("make")
    ))

    m1, m2, m3 = st.columns(3)

    with m1:
        st.metric("Available Cars", total_cars)

    with m2:
        st.metric("Cities Covered", total_cities)

    with m3:
        st.metric("Car Brands", total_brands)

    st.divider()

    # Featured cars
    st.markdown("## Featured Cars")
    st.caption("Explore vehicles currently available in our showroom.")

    if home_cars:

        featured_cars = home_cars[:3]

        columns = st.columns(3)

        for col, car in zip(columns, featured_cars):

            with col:

                with st.container(border=True):

                    st.markdown("**SMART CARS LISTING**")

                    st.subheader(
                        f"{car['make']} {car['model']}"
                    )

                    st.write(f"Model Year: {car['year']}")
                    st.write(
                        f"Mileage: {car['mileage_km']:,} KM"
                    )
                    st.write(f"Location: {car['city']}")
                    st.write(f"Condition: {car['condition']}")

                    st.markdown(
                        f"### Rs. {car['price_lakh']} Lakh"
                    )

    else:
        st.info("No cars are currently listed in the showroom.")

    st.divider()

    # Services
    st.markdown("## Everything You Need in One Place")
    st.caption(
        "Explore the services available through Smart Cars."
    )

    service1, service2 = st.columns(2)

    with service1:

        with st.container(border=True):
            st.subheader("Buy a Car")
            st.write(
                "Browse showroom inventory and find vehicles "
                "that match your budget and preferences."
            )

    with service2:

        with st.container(border=True):
            st.subheader("Sell Your Car")
            st.write(
                "Enter your vehicle details and get an "
                "estimated price from our machine-learning model."
            )

    service3, service4 = st.columns(2)

    with service3:

        with st.container(border=True):
            st.subheader("Car Inspection")
            st.write(
                "Explore the car inspection service and "
                "vehicle review options."
            )

    with service4:

        with st.container(border=True):
            st.subheader("Maintenance")
            st.write(
                "Explore vehicle maintenance and support services."
            )

    st.divider()

    # Machine Learning highlight
    st.markdown("""
    <div class="feature-card">
        <h3>Machine Learning Price Estimation</h3>
        <p>
            Smart Cars uses a trained machine-learning model
            to estimate vehicle prices from car details such as
            brand, model, year, mileage, fuel and transmission.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # AI assistant highlight
    st.markdown("""
    <div class="hero">
        <div class="hero-tag">AI-POWERED CAR BUYING</div>
        <h1>Need Help Finding a Car?</h1>
        <p>
            Tell our AI Buying Assistant your budget,
            preferred brand and city. It can search the
            available showroom inventory for matching cars.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "### Smart Cars brings car inventory, ML price estimation "
        "and AI-assisted searching together in one platform."
    )

# -------------------------
# BUY CARS PAGE
# -------------------------

elif selected_page == "Buy Cars":

    st.title("Available Cars")
    st.caption("Explore cars currently listed in our showroom.")

    available_cars = get_all_cars()

    if available_cars:

        for start in range(0, len(available_cars), 3):

            car_batch = available_cars[start:start + 3]
            columns = st.columns(3)

            for col, car in zip(columns, car_batch):

                with col:
                    with st.container(border=True):

                        st.subheader(
                            f"{car['make']} {car['model']}"
                        )

                        st.write(f"Year: {car['year']}")
                        st.write(
                            f"Mileage: {car['mileage_km']:,} KM"
                        )
                        st.write(f"City: {car['city']}")
                        st.write(f"Condition: {car['condition']}")

                        st.markdown(
                            f"### Rs. {car['price_lakh']} Lakh"
                        )

    else:
        st.info("No cars are currently available.")


# Home aur Buy Cars pages par neeche ka code run na karein.
if selected_page in ["Home", "Buy Cars"]:
    st.stop()


# -------------------------
# SELL YOUR CAR PAGE
# -------------------------

if selected_page == "Sell Your Car":

    st.title("Sell Your Car")

    st.write(
        "Enter your car details to get an ML-based "
        "estimated selling price."
    )

    with st.form("selling_estimate_form"):

        col1, col2 = st.columns(2)

        with col1:

            make = st.text_input(
                "Car Brand",
                placeholder="Toyota"
            )

            model_name = st.text_input(
                "Car Model",
                placeholder="Corolla"
            )

            year = st.number_input(
                "Manufacturing Year",
                min_value=1989,
                max_value=2024,
                value=2020
            )

        with col2:

            mileage_km = st.number_input(
                "Mileage (KM)",
                min_value=0,
                max_value=600000,
                value=50000
            )

            fuel = st.selectbox(
                "Fuel Type",
                ["Petrol", "Diesel", "Hybrid", "Electric"]
            )

            transmission = st.selectbox(
                "Transmission",
                ["Manual", "Automatic"]
            )

        estimate_clicked = st.form_submit_button(
            "Estimate My Car Price"
        )

        if estimate_clicked:

            if make.strip() and model_name.strip():

                car_details = {
                    "make": make.strip(),
                    "model_name": model_name.strip(),
                    "year": int(year),
                    "mileage_km": int(mileage_km),
                    "fuel": fuel,
                    "transmission": transmission
                }

                try:

                    price_result = estimate_car_price(
                        **car_details
                    )

                    st.session_state.selling_estimate = {
                        "details": car_details,
                        "price": price_result
                    }

                except Exception as e:
                    st.error(f"Price estimation failed: {e}")

            else:
                st.error("Please enter the car brand and model.")

    # Show ML estimate
    if "selling_estimate" in st.session_state:

        estimate_data = st.session_state.selling_estimate

        car_details = estimate_data["details"]
        price_result = estimate_data["price"]

        st.divider()

        st.subheader("Your Estimated Car Price")

        st.metric(
            "Estimated Price",
            f"Rs. {price_result['predicted_price_pkr']:,}"
        )

        st.success(
            f"Approximately {price_result['predicted_price_lakh']} lakh"
        )

        st.warning(
            "This is an ML-based estimate from historical car listings. "
            "The actual selling price may differ."
        )

        st.write(
            f"Car: {car_details['make']} "
            f"{car_details['model_name']}"
        )

        st.write(
            f"Year: {car_details['year']} | "
            f"Mileage: {car_details['mileage_km']:,} KM"
        )

        st.write(
            f"Fuel: {car_details['fuel']} | "
            f"Transmission: {car_details['transmission']}"
        )

        st.write(
            "Would you like to submit this car for showroom review?"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Confirm & Submit Request"):

                try:

                    result = submit_selling_request(
                        **car_details
                    )

                    if result["status"] == "submitted":

                        st.success(
                            "Your selling request has been submitted! "
                            "It is Pending admin review."
                        )

                        del st.session_state.selling_estimate

                except Exception as e:
                    st.error(f"Submission failed: {e}")

        with col2:

            if st.button("Cancel Estimate"):

                del st.session_state.selling_estimate
                st.rerun()


# -------------------------
# AI BUYING ASSISTANT
# -------------------------

if selected_page == "AI Assistant":

    st.title("AI Car Buying Assistant")

    st.write(
        "Tell the assistant your budget, preferred car brand "
        "and city. It will search the showroom inventory."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "buying_chat" not in st.session_state:

        try:
            client, chat = create_buying_chat()

            st.session_state.buying_client = client
            st.session_state.buying_chat = chat

        except Exception as e:
            st.error(f"AI connection failed: {e}")
            st.stop()

    if st.button("New Chat"):

        st.session_state.messages = []

        client, chat = create_buying_chat()

        st.session_state.buying_client = client
        st.session_state.buying_chat = chat

        st.rerun()

    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    prompt = st.chat_input("Ask about cars...")

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Searching cars..."):

                try:

                    answer = ask_buying_agent(
                        st.session_state.buying_chat,
                        prompt
                    )

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:
                    st.error(f"Error: {e}")


# -------------------------
# ADMIN DASHBOARD
# -------------------------

if selected_page == "Admin Dashboard":

    st.title("Admin Dashboard")

    cars = get_all_cars()

    # Inventory statistics
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Cars", len(cars))

    with col2:

        total_value = sum(
            car["price_lakh"] for car in cars
        )

        st.metric(
            "Total Inventory Value",
            f"{total_value:.2f} lakh"
        )

    st.divider()

    # Add new car
    st.subheader("Add New Car")

    with st.form("add_car_form"):

        col1, col2 = st.columns(2)

        with col1:

            make = st.text_input("Car Brand")
            model = st.text_input("Car Model")

            year = st.number_input(
                "Manufacturing Year",
                min_value=1980,
                max_value=2026,
                value=2022
            )

            price = st.number_input(
                "Price (Lakh)",
                min_value=0.1,
                value=30.0
            )

        with col2:

            mileage = st.number_input(
                "Mileage (KM)",
                min_value=0,
                value=30000
            )

            city = st.text_input("City")

            condition = st.selectbox(
                "Condition",
                ["New", "Used"]
            )

        submitted = st.form_submit_button("Add Car")

        if submitted:

            if make.strip() and model.strip() and city.strip():

                add_car(
                    make.strip(),
                    model.strip(),
                    int(year),
                    price,
                    int(mileage),
                    city.strip(),
                    condition
                )

                st.success("Car added successfully!")
                st.rerun()

            else:
                st.error("Please fill in all text fields.")

    st.divider()

    # Show inventory
    st.subheader("Car Inventory")

    cars = get_all_cars()

    if cars:

        st.dataframe(
            cars,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Edit or delete existing car
        st.subheader("Manage Existing Cars")

        selected_id = st.selectbox(
            "Select Car",
            [car["id"] for car in cars],
            format_func=lambda car_id: next(
                f"{car['make']} {car['model']} - ID {car['id']}"
                for car in cars
                if car["id"] == car_id
            )
        )

        selected_car = next(
            car for car in cars
            if car["id"] == selected_id
        )

        st.write("Edit selected car details:")

        with st.form("edit_car_form"):

            col1, col2 = st.columns(2)

            with col1:

                edit_make = st.text_input(
                    "Brand",
                    value=selected_car["make"]
                )

                edit_model = st.text_input(
                    "Model",
                    value=selected_car["model"]
                )

                edit_year = st.number_input(
                    "Year",
                    min_value=1980,
                    max_value=2026,
                    value=selected_car["year"]
                )

                edit_price = st.number_input(
                    "Price (Lakh)",
                    min_value=0.1,
                    value=float(selected_car["price_lakh"])
                )

            with col2:

                edit_mileage = st.number_input(
                    "Mileage (KM)",
                    min_value=0,
                    value=selected_car["mileage_km"]
                )

                edit_city = st.text_input(
                    "City",
                    value=selected_car["city"]
                )

                edit_condition = st.selectbox(
                    "Condition",
                    ["New", "Used"],
                    index=["New", "Used"].index(
                        selected_car["condition"]
                    )
                )

            update_clicked = st.form_submit_button("Update Car")

            if update_clicked:

                if (
                    edit_make.strip()
                    and edit_model.strip()
                    and edit_city.strip()
                ):

                    update_car(
                        selected_id,
                        edit_make.strip(),
                        edit_model.strip(),
                        int(edit_year),
                        edit_price,
                        int(edit_mileage),
                        edit_city.strip(),
                        edit_condition
                    )

                    st.success("Car updated successfully!")
                    st.rerun()

                else:
                    st.error("Please fill in all text fields.")

        if st.button("Delete Selected Car", type="primary"):

            delete_car(selected_id)

            st.success("Car deleted successfully!")
            st.rerun()

    else:
        st.info("No cars available in inventory.")

    st.divider()

    # Customer selling requests
    st.subheader("Customer Selling Requests")

    selling_requests = get_all_selling_requests()

    if selling_requests:

        st.write("Customer requests for selling their cars:")

        st.dataframe(
            selling_requests,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Review Selling Request")

        selected_request_id = st.selectbox(
            "Select Request ID",
            [request["id"] for request in selling_requests]
        )

        selected_request = next(
            request for request in selling_requests
            if request["id"] == selected_request_id
        )

        st.write(
            f"**Car:** {selected_request['make']} "
            f"{selected_request['model']}"
        )

        st.write(f"**Year:** {selected_request['year']}")
        st.write(f"**Mileage:** {selected_request['mileage_km']} KM")
        st.write(f"**Fuel:** {selected_request['fuel']}")
        st.write(f"**Transmission:** {selected_request['transmission']}")

        st.write(
            f"**ML Estimated Price:** "
            f"{selected_request['estimated_price_lakh']} lakh"
        )

        st.write(f"**Current Status:** {selected_request['status']}")

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Approve Request"):

                update_selling_request_status(
                    selected_request_id,
                    "Approved"
                )

                st.success("Selling request approved!")
                st.rerun()

        with col2:

            if st.button("Reject Request"):

                update_selling_request_status(
                    selected_request_id,
                    "Rejected"
                )

                st.warning("Selling request rejected!")
                st.rerun()

    else:
        st.info("No selling requests available.")