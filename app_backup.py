
import streamlit as st

from agents.buying_agent import (
    create_buying_chat,
    ask_buying_agent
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

st.title("🚗 Smart Car Showroom")
st.caption("AI-powered Car Showroom Management System")


# Create separate sections
buying_tab, admin_tab = st.tabs([
    "AI Buying Assistant",
    "Admin Dashboard"
])


# -------------------------
# AI BUYING ASSISTANT
# -------------------------

with buying_tab:

    st.subheader("AI Car Buying Assistant")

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
        st.session_state.buying_client.close()

        client, chat = create_buying_chat()

        st.session_state.buying_client = client
        st.session_state.buying_chat = chat

        st.rerun()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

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

with admin_tab:

    st.subheader("Admin Dashboard")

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

        # Select car for editing or deletion
        st.subheader("Manage Existing Cars")

        selected_id = st.selectbox(
            "Select Car",
            [car["id"] for car in cars],
            format_func=lambda car_id: next(
                f"{car['make']} {car['model']} - ID {car['id']}"
                for car in cars if car["id"] == car_id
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

            update_clicked = st.form_submit_button(
                "Update Car"
            )

            if update_clicked:

                if edit_make.strip() and edit_model.strip() and edit_city.strip():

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

    # Customer Selling Requests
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