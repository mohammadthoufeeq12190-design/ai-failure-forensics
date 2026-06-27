import streamlit as st
import requests
import pandas as pd

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Failure Forensics Dashboard", layout="wide")
st.title("🧠 AI Failure Forensics Dashboard")

# ===============================
# ANALYTICS SECTION
# ===============================
st.header("📊 System Analytics")

try:
    analytics = requests.get(f"{BACKEND_URL}/analytics").json()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Traces", analytics.get("total_traces", 0))
    col2.metric("Failed Traces", analytics.get("failed_traces", 0))
    col3.metric("Failure Rate (%)", analytics.get("failure_rate_percent", 0))

except Exception as e:
    st.warning(f"Could not load analytics: {e}")

st.markdown("---")

# ===============================
# TRACE LIST SECTION
# ===============================
st.header("📁 All Traces")

selected_trace = None

try:
    trace_list = requests.get(f"{BACKEND_URL}/trace-list").json()

    if trace_list:
        df = pd.DataFrame(trace_list)
        st.dataframe(df, use_container_width=True)

        selected_trace = st.selectbox(
            "Select Trace to Inspect",
            df["trace_id"].tolist()
        )

except Exception as e:
    st.warning(f"Could not load trace list: {e}")

st.markdown("---")

# ===============================
# TRACE INSPECTION SECTION
# ===============================
if selected_trace:
    if st.button("Load Selected Trace"):
        try:
            trace_response = requests.get(f"{BACKEND_URL}/trace/{selected_trace}")
            data = trace_response.json()

            if "error" in data:
                st.error("Trace not found.")
            else:
                st.subheader(f"Trace ID: {data['trace_id']}")

                if data["status"] == "failed":
                    st.error(f"Status: {data['status'].upper()}")
                else:
                    st.success(f"Status: {data['status'].upper()}")

                st.write(f"Total Latency: {data['total_latency']} sec")
                st.write(f"Created At: {data['created_at']}")

                st.markdown("---")
                st.subheader("🔎 Pipeline Steps")

                for step in data["steps"]:
                    with st.expander(f"{step['step_name']} | {step['status']}"):
                        st.write(f"Latency: {step['latency']} sec")

                        if step["failure_category"]:
                            st.error(f"Failure Category: {step['failure_category']}")

                        if step["error"]:
                            st.error(f"Error: {step['error']}")

                        st.code(step["input"], language="json")

                        if step["output"]:
                            st.code(step["output"], language="json")

                # ===============================
                # ROOT CAUSE ANALYSIS SECTION
                # ===============================
                if data["status"] == "failed":
                    if st.button("🧠 Run AI Root Cause Analysis"):
                        analyze_response = requests.post(
                            f"{BACKEND_URL}/analyze/{selected_trace}"
                        )
                        result = analyze_response.json()

                        st.markdown("---")
                        st.subheader("🧠 Root Cause Analysis")

                        st.success(f"Category: {result.get('category')}")
                        st.write(f"Explanation: {result.get('explanation')}")
                        st.write(f"Confidence: {result.get('confidence')}")

        except Exception as e:
            st.error(f"Error loading trace: {e}")