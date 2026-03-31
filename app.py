import streamlit as st
import pandas as pd
import json
import os
from PIL import Image, ImageDraw

# ---------- FILE SETUP ----------
FILE = "data.json"

def load_data():
    if not os.path.exists(FILE):
        return {"products": [], "events": [], "bills": []}
    with open(FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="Catering Manager", layout="wide")

# ---------- MENU ----------
menu = st.sidebar.selectbox("Menu", [
    "🏠 Home",
    "📦 Products",
    "🎉 Event Entry",
    "🧾 Bill Book",
    "📊 Reports",
    "📜 View Bills"
])

# ---------- HOME ----------
if menu == "🏠 Home":
    st.markdown("""
    <h1 style='text-align:center; color:#ff4b4b;'>🍽️ Sri Sai Catering Services</h1>
    """, unsafe_allow_html=True)

    st.markdown("## 👋 Welcome to Smart Catering Manager")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📦 Manage Products")
    with col2:
        st.success("💰 Calculate Profit")
    with col3:
        st.warning("📊 View Reports")

# ---------- PRODUCTS ----------
elif menu == "📦 Products":
    st.header("📦 Add Product")

    name = st.text_input("Product Name")
    qty = st.number_input("Quantity", step=1)
    price = st.number_input("Total Price", step=100)

    if st.button("Save Product"):
        data = load_data()
        data["products"].append({
            "name": name,
            "quantity": int(qty),
            "price": int(price)
        })
        save_data(data)
        st.success("Product Saved!")

# ---------- EVENT ENTRY ----------
elif menu == "🎉 Event Entry":
    st.header("🎉 Event Details")

    event_name = st.text_input("Event Name")
    income = st.number_input("Customer Payment", step=100)

    workers = st.number_input("Number of Workers", step=1)
    wage = st.number_input("Wage per Worker", step=100)
    worker_cost = workers * wage

    product_cost = st.number_input("Product Cost", step=100)
    gas_cost = st.number_input("Gas Cost", step=100)
    transport_cost = st.number_input("Transport Cost", step=100)

    total_expense = worker_cost + product_cost + gas_cost + transport_cost

    if st.button("Calculate Profit"):
        profit = int(income - total_expense)

        data = load_data()
        data["events"].append({
            "event": event_name,
            "income": int(income),
            "worker_cost": int(worker_cost),
            "product_cost": int(product_cost),
            "gas_cost": int(gas_cost),
            "transport_cost": int(transport_cost),
            "profit": profit
        })
        save_data(data)

        st.success(f"Profit: ₹{profit}")

# ---------- BILL BOOK ----------
elif menu == "🧾 Bill Book":
    st.header("🧾 Bill Generator")

    data = load_data()

    # ---------- CUSTOMER ----------
    customer = st.text_input("Customer Name")
    mobile = st.text_input("Mobile Number")

    # ---------- DYNAMIC MENU ----------
    if "items" not in st.session_state:
        st.session_state["items"] = []

    if st.button("➕ Add Item"):
        st.session_state["items"].append({"name": "", "qty": 1, "price": 0})

    menu_items = []

    for i, item in enumerate(st.session_state["items"]):
        col1, col2, col3 = st.columns(3)

        with col1:
            item_name = st.text_input(f"Item {i+1}", key=f"name{i}")
        with col2:
            qty = st.number_input(f"Qty {i+1}", min_value=1, key=f"qty{i}")
        with col3:
            price = st.number_input(f"Price {i+1}", step=100, key=f"price{i}")

        total = qty * price

        if item_name:
            menu_items.append({
                "item": item_name,
                "qty": int(qty),
                "price": int(price),
                "total": int(total)
            })

    # ---------- GENERATE BILL ----------
    if st.button("Generate Bill"):
        if not customer or not menu_items:
            st.warning("Please enter customer name and at least one item.")
        else:
            grand_total = sum(i["total"] for i in menu_items)

            st.markdown("### 🧾 Bill Preview")
            df = pd.DataFrame(menu_items)
            st.table(df)
            st.success(f"Total Amount: ₹{grand_total}")

            # ---------- SAVE BILL ----------
            data["bills"] = data.get("bills", [])
            data["bills"].append({
                "customer": customer,
                "mobile": mobile,
                "items": menu_items,
                "total": grand_total
            })
            save_data(data)

            # ---------- IMAGE GENERATION ----------
            img = Image.new('RGB', (600, 800), color='white')
            d = ImageDraw.Draw(img)

            y = 20
            d.text((150, y), "Sri Sai Catering Services", fill="black")
            y += 40

            d.text((20, y), f"Customer: {customer}", fill="black")
            y += 30
            d.text((20, y), f"Mobile: {mobile}", fill="black")
            y += 40

            for i in menu_items:
                text = f"{i['item']} - {i['qty']} x {i['price']} = {i['total']}"
                d.text((20, y), text, fill="black")
                y += 25

            y += 20
            d.text((20, y), f"Total: ₹{grand_total}", fill="black")

            img.save("bill.png")

            # DOWNLOAD IMAGE
            with open("bill.png", "rb") as file:
                st.download_button(
                    label="📥 Download Bill Image",
                    data=file,
                    file_name="bill.png",
                    mime="image/png"
                )

# ---------- VIEW BILLS ----------
elif menu == "📜 View Bills":
    st.header("📜 Saved Bills")

    data = load_data()

    if "bills" in data and data["bills"]:
        for b in data["bills"]:
            st.markdown("---")
            st.write(f"Customer: {b['customer']}")
            st.write(f"Mobile: {b['mobile']}")

            st.write("Items:")
            for i in b["items"]:
                st.write(f"- {i['item']} - {i['qty']} x ₹{i['price']}")

            st.success(f"Total: ₹{b['total']}")
    else:
        st.warning("No bills found")

# ---------- REPORTS ----------
elif menu == "📊 Reports":
    st.header("📊 Business Reports")

    data = load_data()

    if data["events"]:
        df = pd.DataFrame(data["events"])
        st.table(df)

        total_profit = int(df["profit"].sum())
        st.success(f"Total Profit: ₹{total_profit}")

        st.line_chart(df["profit"])
    else:
        st.warning("No data available")

# ---------- INVALID MENU ----------
else:
    st.error("Invalid menu option")