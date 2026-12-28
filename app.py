
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Libya Fungi Checklist",
    page_icon="🍄",
    layout="wide",
)

st.markdown(
    """
    <style>
        .main-header {
            padding: 0.75rem 0 0.5rem 0;
            border-bottom: 1px solid #e5e7eb;
            margin-bottom: 1rem;
        }
        .meta-note {
            color: #4b5563;
            font-size: 0.92rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="main-header">
        <h2>Search the Checklist — Fungi of Libya</h2>
        <p class="meta-note">
            Prepared &amp; maintained by <strong>Asmaa A. Abdulsayed</strong> (أسماء المبروك عبد السيد) ·
            Independent reference portal
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

COLUMN_ALIASES = {
    "name": ["Name in the checklist", "Name", "Species", "Taxon", "Scientific name"],
    "synonym": ["Synonym", "Current name", "Accepted name", "Status today"],
    "status": ["Status", "Taxonomic status", "Category"],
    "source": ["Source", "Reference", "Checklist source"],
    "host": ["Host or substrate", "Host", "Substrate"],
    "locality": ["Locality", "Location", "Region"],
}


def find_column(df: pd.DataFrame, key: str):
    lower_map = {c.strip().lower(): c for c in df.columns}
    for alias in COLUMN_ALIASES[key]:
        found = lower_map.get(alias.lower())
        if found:
            return found
    return None


@st.cache_data
def load_excel(file_or_path) -> pd.DataFrame:
    df = pd.read_excel(file_or_path)
    df.columns = [str(c).strip() for c in df.columns]
    return df


default_file = "Libya_Fungi_Checklist.xlsx"
uploaded_file = st.file_uploader(
    "Upload audited Excel file (.xlsx) — or keep Libya_Fungi_Checklist.xlsx in the repo",
    type=["xlsx", "xls"],
)

try:
    if uploaded_file is not None:
        df = load_excel(uploaded_file)
    else:
        df = load_excel(default_file)
except Exception as e:
    st.error(f"تعذّر قراءة ملف الإكسل: {e}")
    st.info("ارفعي ملف الإكسل باسم Libya_Fungi_Checklist.xlsx في المستودع أو ارفعيه من الأعلى.")
    st.stop()

col_name = find_column(df, "name")
col_syn = find_column(df, "synonym")
col_status = find_column(df, "status")
col_source = find_column(df, "source")
col_host = find_column(df, "host")
col_locality = find_column(df, "locality")

c1, c2 = st.columns([3, 1])
with c1:
    query = st.text_input(
        "Search (multi-word supported: name, synonym, host, locality)",
        placeholder="مثال: Alternaria   أو   Morchella Tripoli   أو   Citrullus",
    )
with c2:
    if col_source:
        sources = ["All sources"] + sorted(
            df[col_source].dropna().astype(str).str.strip().unique().tolist()
        )
        selected_source = st.selectbox("Source", sources)
    else:
        selected_source = "All sources"

selected_status = "All"
if col_status:
    statuses = ["All"] + sorted(
        df[col_status].dropna().astype(str).str.strip().unique().tolist()
    )
    selected_status = st.radio("Status filter", statuses, horizontal=True)

search_cols = [c for c in [col_name, col_syn, col_host, col_locality, col_source] if c]
if not search_cols:
    search_cols = list(df.columns)

filtered = df.copy()

if selected_source != "All sources" and col_source:
    filtered = filtered[filtered[col_source].astype(str).str.strip() == selected_source]

if selected_status != "All" and col_status:
    filtered = filtered[filtered[col_status].astype(str).str.strip() == selected_status]

terms = [t.strip().lower() for t in query.split() if t.strip()]
if terms:
    combined_text = (
        filtered[search_cols]
        .fillna("")
        .astype(str)
        .agg(" ".join, axis=1)
        .str.lower()
    )
    mask = pd.Series(True, index=filtered.index)
    for term in terms:
        mask &= combined_text.str.contains(term, regex=False)
    filtered = filtered[mask]

m1, m2, m3 = st.columns(3)
m1.metric("Total records in file", len(df))
m2.metric("Matching records", len(filtered))
m3.metric("Search terms", len(terms))

if filtered.empty:
    st.warning("No name matches your search.")
else:
    display_cols = [
        c for c in [col_name, col_syn, col_status, col_source, col_host, col_locality] if c
    ]
    extra_cols = [c for c in df.columns if c not in display_cols]
    show_all = st.checkbox("Show all columns", value=False)
    cols_to_show = df.columns.tolist() if show_all else (display_cols + extra_cols[:2])

    st.dataframe(filtered[cols_to_show], use_container_width=True, hide_index=True)

    csv_data = filtered.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Download filtered results (CSV)",
        data=csv_data,
        file_name="libya_fungi_filtered.csv",
        mime="text/csv",
    )
