
import streamlit as st
import sqlite3
import pandas as pd
import os
from datetime import datetime

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Smart Doorbell Dashboard",
    page_icon="🔔",
    layout="wide"
)

DATABASE_PATH = "visitor_logs.db"

# -------------------------------
# DASHBOARD HEADER
# -------------------------------

st.title("🔔 Smart Doorbell System")
st.caption("Visitor Recognition and Monitoring Dashboard")

st.divider()

# -------------------------------
# FETCH DATABASE RECORDS
# -------------------------------

def get_visitor_data():

    if not os.path.exists(DATABASE_PATH):
        return pd.DataFrame()

    connection = sqlite3.connect(DATABASE_PATH)

    query = """
    SELECT id, visitor_name, status, timestamp, snapshot_path
    FROM visitor_events
    ORDER BY id DESC
    """

    data = pd.read_sql_query(query, connection)

    connection.close()

    return data


# -------------------------------
# LOAD DATA
# -------------------------------

df = get_visitor_data()

if df.empty:

    st.warning("No visitor records found. Start the face recognition system first.")

else:

    # -------------------------------
    # SUMMARY METRICS
    # -------------------------------

    total_visitors = len(df)
    known_visitors = len(df[df["status"] == "KNOWN"])
    unknown_visitors = len(df[df["status"] == "UNKNOWN"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Visitor Events", total_visitors)
    col2.metric("Known Visitors", known_visitors)
    col3.metric("Unknown Visitors", unknown_visitors)

    st.divider()

    # -------------------------------
    # VISITOR DISTRIBUTION
    # -------------------------------

    st.subheader("📊 Visitor Statistics")

    chart_data = pd.DataFrame({
        "Visitor Type": ["Known", "Unknown"],
        "Count": [known_visitors, unknown_visitors]
    })

    col1, col2 = st.columns(2)

    with col1:
        st.bar_chart(
            chart_data.set_index("Visitor Type")
        )

    with col2:
        st.write("**Visitor Summary**")

        st.write(f"🟢 Known visitor events: {known_visitors}")
        st.write(f"🔴 Unknown visitor events: {unknown_visitors}")

        if total_visitors > 0:
            known_percentage = known_visitors / total_visitors * 100
            unknown_percentage = unknown_visitors / total_visitors * 100

            st.write(f"Known: {known_percentage:.1f}%")
            st.write(f"Unknown: {unknown_percentage:.1f}%")

    st.divider()

    # -------------------------------
    # RECENT VISITOR ACTIVITY
    # -------------------------------

    st.subheader("🕒 Recent Visitor Activity")

    recent_data = df.head(10).copy()

    recent_data["Visitor"] = recent_data.apply(
        lambda row: (
            row["visitor_name"]
            if row["status"] == "KNOWN"
            else "Unknown Visitor"
        ),
        axis=1
    )

    recent_data["Visitor Status"] = recent_data["status"].map({
        "KNOWN": "🟢 Known",
        "UNKNOWN": "🔴 Unknown"
    })

    display_data = recent_data[
        ["id", "Visitor", "Visitor Status", "timestamp"]
    ]

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # -------------------------------
    # VISITOR SNAPSHOTS
    # -------------------------------

    st.subheader("📸 Visitor Snapshots")

    snapshot_data = df.head(8)

    columns = st.columns(4)

    for index, (_, visitor) in enumerate(snapshot_data.iterrows()):

        with columns[index % 4]:

            image_path = visitor["snapshot_path"]

            if os.path.exists(image_path):

                st.image(
                    image_path,
                    use_container_width=True
                )

                if visitor["status"] == "KNOWN":
                    st.success(visitor["visitor_name"])
                else:
                    st.error("Unknown Visitor")

                st.caption(visitor["timestamp"])

            else:
                st.warning("Snapshot unavailable")

    st.divider()

    # -------------------------------
    # COMPLETE VISITOR HISTORY
    # -------------------------------

    st.subheader("📋 Complete Visitor History")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # -------------------------------
    # REFRESH BUTTON
    # -------------------------------

    if st.button("🔄 Refresh Dashboard"):
        st.rerun()

    st.caption(
        "Dashboard displays locally stored visitor events. "
        "Refresh to load newly recorded events."
    )

