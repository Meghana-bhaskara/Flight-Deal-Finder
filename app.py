import streamlit as st
import hashlib
from db import SessionLocal, User, Preference, init_db
from flight_api import search_cheapest_oneway, city_to_iata
import datetime
import pandas as pd

# --- Password hashing ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- DB setup ---
session = SessionLocal()
init_db()

st.set_page_config(page_title="Flight Deal Finder", page_icon="✈️", layout="centered")
st.title("✈️ Flight Deal Finder")

# --- One-time rerun flag cleanup ---
if st.session_state.get("just_logged_in"):
    st.session_state.pop("just_logged_in", None)

if st.session_state.get("just_logged_out"):
    st.session_state.pop("just_logged_out", None)

# --- Sidebar menu ---
if "user_id" not in st.session_state:
    menu = ["Login", "Sign Up"]
    choice = st.sidebar.radio("Menu", menu)
else:
    menu = ["Dashboard", "Search Flights"]
    choice = st.sidebar.radio("Menu", menu)

    # Add logout button at bottom of sidebar
    if st.sidebar.button("🚪 Logout"):
        st.session_state.clear()
        st.success("✅ Logged out successfully")
        st.rerun()

# --- SIGN UP ---
if choice == "Sign Up":
    st.subheader("Create New Account")
    email = st.text_input("Email")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Sign Up"):
        if not email or not username or not password:
            st.error("Please fill all fields")
        elif session.query(User).filter_by(username=username).first():
            st.error("❌ Username already exists")
        else:
            new_user = User(username=username, email=email, password=hash_password(password))
            session.add(new_user)
            session.commit()
            st.success("✅ Account created! You can now login.")

# --- LOGIN ---
elif choice == "Login":
    st.subheader("Login to Your Account")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if not username or not password:
            st.error("Please enter username and password")
        else:
            user = session.query(User).filter_by(username=username, password=hash_password(password)).first()
            if user:
                st.session_state["user_id"] = user.id
                st.session_state["username"] = user.username
                st.session_state["just_logged_in"] = True
                st.rerun()
            else:
                st.error("❌ Invalid username or password")

# --- DASHBOARD ---
elif choice == "Dashboard":
    st.success(f"Welcome {st.session_state['username']} 👋")
    st.subheader("📋 Your Dashboard")

    prefs = session.query(Preference).filter_by(user_id=st.session_state["user_id"]).all()

    if prefs:
        df = pd.DataFrame([{
            "From": p.from_city,
            "To": p.to_city,
            "Date": p.departure_date,
            "Budget": p.max_budget
        } for p in prefs])
        st.table(df)

        for p in prefs:
            col1, col2 = st.columns([1, 1])

            with col1:
                if st.button(f"🔍 Check {p.from_city} → {p.to_city} ({p.departure_date})", key=f"check_{p.id}"):
                    from_iata = city_to_iata(p.from_city)
                    to_iata = city_to_iata(p.to_city)
                    if from_iata and to_iata:
                        st.info(f"🔎 Checking {p.from_city} → {p.to_city} on {p.departure_date}")
                        result = search_cheapest_oneway(from_iata, to_iata, p.departure_date, 1, "INR")
                        if result:
                            price = float(result['price'])
                            st.success(f"✅ Cheapest Flight: ₹{price} {result['currency']}")
                            gf_url = f"https://www.google.com/flights?hl=en#flt={from_iata}.{to_iata}.{p.departure_date}"
                            st.markdown(f"🔗 [Book on Google Flights]({gf_url})")
                        else:
                            st.error("❌ No flights found")
                    else:
                        st.error("❌ Could not find IATA codes")

            with col2:
                if st.button(f"🗑 Delete {p.from_city} → {p.to_city}", key=f"delete_{p.id}"):
                    session.delete(p)
                    session.commit()
                    st.warning("Preference deleted")
                    st.rerun()
    else:
        st.info("No preferences saved yet.")

# --- ADD PREFERENCE / SEARCH ---
elif choice == "Search Flights":
    st.success(f"Welcome {st.session_state['username']} 👋")
    st.subheader("➕ Add New Preference or Search Flights")

    with st.form("pref_form"):
        from_city = st.text_input("From City", "Hyderabad")
        to_city = st.text_input("To City", "Delhi")
        departure_date = st.date_input("Departure Date", datetime.date(2025, 10, 1))
        max_budget = st.number_input("Max Budget (INR)", min_value=1000, step=500, value=12000)

        col1, col2 = st.columns(2)
        save_pref = col1.form_submit_button("💾 Save Preference")
        search_now = col2.form_submit_button("🔍 Search Flights")

    if save_pref:
        pref = Preference(
            user_id=st.session_state["user_id"],
            from_city=from_city.strip(),
            to_city=to_city.strip(),
            departure_date=str(departure_date),
            max_budget=float(max_budget)
        )
        session.add(pref)
        session.commit()
        st.success("✅ Preference saved!")

    if search_now:
        from_iata = city_to_iata(from_city)
        to_iata = city_to_iata(to_city)
        if from_iata and to_iata:
            st.info(f"🔎 Searching {from_city} → {to_city} on {departure_date}")
            result = search_cheapest_oneway(from_iata, to_iata, str(departure_date), 1, "INR")
            if result:
                price = float(result['price'])
                st.success(f"✅ Cheapest Flight: ₹{price} {result['currency']}")
                gf_url = f"https://www.google.com/flights?hl=en#flt={from_iata}.{to_iata}.{departure_date}"
                st.markdown(f"🔗 [Book on Google Flights]({gf_url})")
            else:
                st.error("❌ No flights found")
        else:
            st.error("❌ Could not find IATA codes")
