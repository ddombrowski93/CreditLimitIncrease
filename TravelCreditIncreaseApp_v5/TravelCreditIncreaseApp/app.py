
import io, sys
import pandas as pd
import streamlit as st

# Page config (title changed)
st.set_page_config(page_title="Travel Credit Increase", page_icon="🧮", layout="wide")
st.title("🧮 Travel Credit Increase")

# ---- Session defaults ----
ss = st.session_state
ss.setdefault("hotels", [{"rate": 0.0, "days": 0}])
ss.setdefault("meals_days", 0)
ss.setdefault("supplies", [{"name": "", "amount": 0.0}])
ss.setdefault("flights", [{"amount": 0.0}, {"amount": 0.0}])
ss.setdefault("rentals", [{"amount": 0.0}])
ss.setdefault("estimated_gas", 0.0)
ss.setdefault("available_credit", 0.0)

left, right = st.columns([2, 1.3])

with left:
    with st.container(border=True):
        st.subheader("Hotel")
        for i, row in enumerate(ss.hotels):
            c = st.columns([1,1,0.3])
            with c[0]:
                ss.hotels[i]["rate"] = st.number_input(f"Rate ${i+1}", value=float(row["rate"]), step=1.0, min_value=0.0, key=f"hotel_rate_{i}")
            with c[1]:
                ss.hotels[i]["days"] = st.number_input(f"Days {i+1}", value=int(row["days"]), step=1, min_value=0, key=f"hotel_days_{i}")
            with c[2]:
                if st.button("🗑️", key=f"hotel_del_{i}") and len(ss.hotels)>1:
                    ss.hotels.pop(i); st.rerun()
        if st.button("➕ Add hotel"):
            ss.hotels.append({"rate":0.0,"days":0}); st.rerun()

    with st.container(border=True):
        st.subheader("Meals (Per Diem $70/day)")
        ss.meals_days = st.number_input("Meal Days", value=int(ss.meals_days), step=1, min_value=0)

    with st.container(border=True):
        st.subheader("Supplies")
        for i, row in enumerate(ss.supplies):
            c = st.columns([1.3,1,0.3])
            with c[0]:
                ss.supplies[i]["name"] = st.text_input(f"Item Name {i+1}", value=row["name"], key=f"sup_name_{i}")
            with c[1]:
                ss.supplies[i]["amount"] = st.number_input(f"Amount {i+1}", value=float(row["amount"]), step=1.0, min_value=0.0, key=f"sup_amt_{i}")
            with c[2]:
                if st.button("🗑️", key=f"sup_del_{i}") and len(ss.supplies)>1:
                    ss.supplies.pop(i); st.rerun()
        if st.button("➕ Add supply item"):
            ss.supplies.append({"name":"","amount":0.0}); st.rerun()

    with st.container(border=True):
        st.subheader("Flights")
        for i, row in enumerate(ss.flights):
            c = st.columns([1,0.3])
            with c[0]:
                ss.flights[i]["amount"] = st.number_input(f"Flight {i+1} Amount", value=float(row["amount"]), step=1.0, min_value=0.0, key=f"flt_amt_{i}")
            with c[1]:
                if st.button("🗑️", key=f"flight_del_{i}") and len(ss.flights)>1:
                    ss.flights.pop(i); st.rerun()
        if st.button("➕ Add flight"):
            ss.flights.append({"amount":0.0}); st.rerun()

    with st.container(border=True):
        st.subheader("Rentals & Gas")
        for i, row in enumerate(ss.rentals):
            c = st.columns([1,0.3])
            with c[0]:
                ss.rentals[i]["amount"] = st.number_input(f"Rental {i+1} Amount", value=float(row["amount"]), step=1.0, min_value=0.0, key=f"rent_amt_{i}")
            with c[1]:
                if st.button("🗑️", key=f"rent_del_{i}") and len(ss.rentals)>1:
                    ss.rentals.pop(i); st.rerun()
        if st.button("➕ Add rental"):
            ss.rentals.append({"amount":0.0}); st.rerun()
        ss.estimated_gas = st.number_input("Estimated Gas", value=float(ss.estimated_gas), step=1.0, min_value=0.0)

    with st.container(border=True):
        st.subheader("Available Credit")
        ss.available_credit = st.number_input("Amount", value=float(ss.available_credit), step=1.0, min_value=0.0)

def totals():
    hotel = sum(h["rate"]*h["days"] for h in ss.hotels)
    meals = 70.0*ss.meals_days
    supplies = sum(s["amount"] for s in ss.supplies)
    flight = sum(f["amount"] for f in ss.flights)
    rental = sum(r["amount"] for r in ss.rentals) + ss.estimated_gas
    total = hotel+meals+supplies+flight+rental
    needed = max(total-ss.available_credit, 0.0)
    return dict(hotel=hotel, meals=meals, supplies=supplies, flight=flight, rental=rental, total=total, available=ss.available_credit, needed=needed)

def summary_df(t):
    return pd.DataFrame({
        "Expense Type": ["Hotel","Meal","Supplies","Flight","Rental","Total","Available Credit","Total Minus Available Credit"],
        "Estimated Amount": [t["hotel"],t["meals"],t["supplies"],t["flight"],t["rental"],t["total"],t["available"],t["needed"]]
    })

def excel_bytes(t):
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as w:
        summary_df(t).to_excel(w, index=False, sheet_name="Summary")
        pd.DataFrame(ss.hotels).to_excel(w, index=False, sheet_name="Hotels")
        pd.DataFrame(ss.supplies).to_excel(w, index=False, sheet_name="Supplies")
        pd.DataFrame(ss.flights).to_excel(w, index=False, sheet_name="Flights")
        pd.DataFrame(ss.rentals).to_excel(w, index=False, sheet_name="Rentals")
        pd.DataFrame({"Meals_Days":[ss.meals_days],"Per_Diem":[70.0],"Meals_Total":[t["meals"]]}).to_excel(w, index=False, sheet_name="Meals")
        pd.DataFrame({"Available_Credit":[t["available"]],"Total":[t["total"]],"Needed":[t["needed"]]}).to_excel(w, index=False, sheet_name="Credit")
    out.seek(0)
    return out.getvalue()

with right:
    st.subheader("List of Estimated Travel Expense Totals")
    t = totals()
    st.dataframe(summary_df(t), use_container_width=True)

    st.markdown("---")
    st.subheader("Recipient (for greeting only)")
    recipient_name = st.text_input("Recipient name (e.g., Brian)", value="")

    st.markdown("---")
    st.subheader("Email text (copy/paste)")

    subject = st.text_input("Subject", value="Credit Limit Increase Request")

    first = recipient_name.strip() or "Team"
    body = (
        f"Hello {first},\n\n"
        "Please review my estimated travel expenses below and approve the requested credit limit increase.\n\n"
        "Hotels:\n" +
        "".join([f" - Hotel {i+1}: ${h['rate']:,.2f} x {h['days']} day(s) = ${h['rate']*h['days']:,.2f}\n" for i, h in enumerate(ss.hotels)]) +
        f"\nMeals (Per Diem $70): {ss.meals_days} day(s) = ${t['meals']:,.2f}\n\n"
        "Supplies:\n" +
        ("".join([f" - {s['name'] or 'Item'}: ${s['amount']:,.2f}\n" for s in ss.supplies]) or " - None\n") +
        "\nFlights:\n" +
        ("".join([f" - Flight {i+1}: ${f['amount']:,.2f}\n" for i, f in enumerate(ss.flights)]) or " - None\n") +
        "\nRentals & Gas:\n" +
        ("".join([f" - Rental {i+1}: ${r['amount']:,.2f}\n" for i, r in enumerate(ss.rentals)]) or " - None\n") +
        f" - Estimated Gas: ${ss.estimated_gas:,.2f}\n\n"
        f"Totals:\n"
        f" - Hotel: ${t['hotel']:,.2f}\n"
        f" - Meals: ${t['meals']:,.2f}\n"
        f" - Supplies: ${t['supplies']:,.2f}\n"
        f" - Flight: ${t['flight']:,.2f}\n"
        f" - Rental (incl. gas): ${t['rental']:,.2f}\n"
        f" - Grand Total: ${t['total']:,.2f}\n"
        f" - Available Credit: ${t['available']:,.2f}\n"
        f" - Requested Increase: ${t['needed']:,.2f}\n\n"
        "An Excel breakdown is attached for your records (Summary + detail tabs).\n\n"
        "Thank you."
    )

    st.text_area("Email body (copy/paste)", value=body, height=260)

    xls = excel_bytes(t)
    st.download_button("⬇️ Download Excel", data=xls, file_name="Travel_Estimate.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
