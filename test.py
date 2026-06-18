import pandas as pd
import random


# ==================================================
# PRIORITY ENGINE
# ==================================================

def evaluate_agent(
    bookings_df,
    requirements_df,
    phone_number,
    member_id
):

    # --------------------------
    # Booking Metrics
    # --------------------------

    total_bookings = len(bookings_df)

    total_amount = 0
    if "Amount_INR" in bookings_df.columns:
        total_amount = bookings_df["Amount_INR"].fillna(0).sum()

    pending_bookings = 0

    if "Status" in bookings_df.columns:
        pending_bookings = len(
            bookings_df[
                bookings_df["Status"]
                .astype(str)
                .str.lower()
                .eq("pending")
            ]
        )

    # --------------------------
    # Requirement Metrics
    # --------------------------

    open_requirements = len(requirements_df)

    # --------------------------
    # Last Requirement Date
    # --------------------------

    last_open_requirement = "N/A"

    if len(requirements_df) > 0:

        date_col = None

        possible_columns = [
            "Last Updated",
            "Last_Updated",
            "Created Date",
            "Created_Date",
            "Date_of_Travel"
        ]

        for col in possible_columns:
            if col in requirements_df.columns:
                date_col = col
                break

        if date_col:

            requirements_df[date_col] = pd.to_datetime(
                requirements_df[date_col],
                errors="coerce"
            )

            latest = requirements_df[date_col].max()

            if pd.notna(latest):
                last_open_requirement = latest.strftime(
                    "%Y-%m-%d"
                )

    # --------------------------
    # Last Booking Date
    # --------------------------

    last_booking = "N/A"

    booking_date_col = None

    possible_booking_cols = [
        "Booking_Date",
        "Booking Date"
    ]

    for col in possible_booking_cols:
        if col in bookings_df.columns:
            booking_date_col = col
            break

    if booking_date_col and len(bookings_df) > 0:

        bookings_df[booking_date_col] = pd.to_datetime(
            bookings_df[booking_date_col],
            errors="coerce"
        )

        latest = bookings_df[booking_date_col].max()

        if pd.notna(latest):
            last_booking = latest.strftime("%Y-%m-%d")

    # ==================================================
    # PRIORITY LOGIC
    # ==================================================

    # Rule 1:
    # Any pending booking = High

    if pending_bookings > 0:

        return {
            "Member_ID": member_id,
            "Phone_Number": phone_number,
            "Priority": "High",
            "Reason": "Pending Booking",
            "Last_Open_Requirement": last_open_requirement,
            "Last_Booking": last_booking
        }

    score = 0

    # --------------------------
    # Booking Frequency
    # --------------------------

    if total_bookings >= 5:
        score += 3

    elif total_bookings >= 2:
        score += 2

    elif total_bookings >= 1:
        score += 1

    # --------------------------
    # Historical Spend
    # --------------------------

    if total_amount >= 100000:
        score += 3

    elif total_amount >= 30000:
        score += 2

    elif total_amount > 0:
        score += 1

    # --------------------------
    # Open Requirements
    # --------------------------

    if open_requirements > 0:
        score += 2

    # ==================================================
    # PRIORITY LABEL
    # ==================================================

    if score >= 5:
        priority = "High"

    elif score >= 2:
        priority = "Medium"

    else:
        priority = "Low"

    # ==================================================
    # REASON
    # ==================================================

    if total_amount >= 100000:
        reason = "High Historical Spend"

    elif open_requirements > 0:
        reason = "Active Requirement"

    elif total_bookings >= 5:
        reason = "Frequent Customer"

    else:
        reason = "Limited Activity"

    return {
        "Member_ID": member_id,
        "Phone_Number": phone_number,
        "Priority": priority,
        "Reason": reason,
        "Last_Open_Requirement": last_open_requirement,
        "Last_Booking": last_booking
    }


# ==================================================
# DEMO DRIVER
# ==================================================
#
# For demo:
# Reads one Excel file
# Generates output Excel
#
# In production:
# API will call evaluate_agent()
# directly with dataframes.
#
# ==================================================

INPUT_FILE = "demo_customers_bookings_requirements.xlsx"
OUTPUT_FILE = "priority_output.xlsx"

bookings = pd.read_excel(
    INPUT_FILE,
    sheet_name="Bookings"
)

requirements = pd.read_excel(
    INPUT_FILE,
    sheet_name="Requirements"
)

all_agents = sorted(
    set(bookings["Customer_ID"])
    | set(requirements["Customer_ID"])
)

results = []

for agent_id in all_agents:

    agent_bookings = bookings[
        bookings["Customer_ID"] == agent_id
    ].copy()

    agent_requirements = requirements[
        requirements["Customer_ID"] == agent_id
    ].copy()

    # Demo values only
    member_id = random.randint(100, 99999)

    phone_number = (
        "9" +
        str(random.randint(
            100000000,
            999999999
        ))
    )

    result = evaluate_agent(
        bookings_df=agent_bookings,
        requirements_df=agent_requirements,
        phone_number=phone_number,
        member_id=member_id
    )

    results.append(result)

# ==================================================
# EXPORT
# ==================================================

output_df = pd.DataFrame(results)

output_df.to_excel(
    OUTPUT_FILE,
    index=False
)

print("Created:", OUTPUT_FILE)
print(output_df)