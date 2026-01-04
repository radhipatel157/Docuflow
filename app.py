import streamlit as st
import pandas as pd
import tempfile
import os
from mindee_engine import run_invoice_inference

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Invoice Viewer",
    page_icon="📄",
    layout="wide"
)

# -------------------------------------------------
# HEADER
# -------------------------------------------------
st.markdown("""
<h1 style="text-align:center;">📄 Docuflow</h1>

<hr>
""", unsafe_allow_html=True)

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------
with st.sidebar:
    st.header("⚙️ Controls")
    uploaded = st.file_uploader("Upload Invoice (PDF)", type=["pdf"])
    extract_btn = st.button("🚀 Extract", use_container_width=True)
    export_btn = st.button("📤 Export Items CSV", use_container_width=True)

# -------------------------------------------------
# SESSION STATE
# -------------------------------------------------
if "invoice_fields" not in st.session_state:
    st.session_state.invoice_fields = None

if "items_df" not in st.session_state:
    st.session_state.items_df = None

# -------------------------------------------------
# MAIN CONTAINERS
# -------------------------------------------------
top = st.container()
bottom = st.container()

# -------------------------------------------------
# EXTRACT ACTION
# -------------------------------------------------
if extract_btn:
    if not uploaded:
        st.warning("Please upload a PDF invoice")
    else:
        with st.spinner("Running Mindee inference..."):

            # Save uploaded file temporarily
            suffix = os.path.splitext(uploaded.name)[-1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded.read())
                tmp_path = tmp.name

            response = run_invoice_inference(tmp_path)

            # -------------------------------
            # 1️⃣ INVOICE-LEVEL FIELDS
            # -------------------------------
            invoice_fields = {}
            for key, value in response.inference.result.fields.items():
                if key == "line_items":
                    continue
                invoice_fields[key] = str(value)

            st.session_state.invoice_fields = invoice_fields

            # -------------------------------
            # 2️⃣ LINE ITEMS (CLEAN STRUCTURE)
            # -------------------------------
            items_field = response.inference.result.fields.get("line_items")
            rows = []

            if items_field and hasattr(items_field, "items"):
                for idx, item in enumerate(items_field.items, start=1):
                    row = {"item_index": idx}

                    # ✅ ONLY extract actual item fields
                    for field_name, field_obj in item.fields.items():
                        row[field_name] = field_obj.value if field_obj else ""

                    rows.append(row)

            st.session_state.items_df = pd.DataFrame(rows)

        st.success("✅ Extraction completed")

# -------------------------------------------------
# DISPLAY: INVOICE DETAILS
# -------------------------------------------------
with top:
    st.subheader("📑 Invoice Details")

    if st.session_state.invoice_fields:
        df_meta = pd.DataFrame(
            st.session_state.invoice_fields.items(),
            columns=["Field", "Value"]
        )
        st.dataframe(df_meta, use_container_width=True)
    else:
        st.info("Invoice-level details will appear here")

# -------------------------------------------------
# DISPLAY: LINE ITEMS TABLE
# -------------------------------------------------
with bottom:
    st.subheader("🧾 Line Items")

    if st.session_state.items_df is not None and not st.session_state.items_df.empty:
        st.dataframe(
            st.session_state.items_df,
            use_container_width=True,
            height=520
        )
    else:
        st.info("Line items will appear here")

# -------------------------------------------------
# EXPORT CSV
# -------------------------------------------------
if export_btn:
    if st.session_state.items_df is None or st.session_state.items_df.empty:
        st.warning("Extract invoice before exporting")
    else:
        csv = st.session_state.items_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Items CSV",
            csv,
            "invoice_items_clean.csv",
            "text/csv",
            use_container_width=True
        )
