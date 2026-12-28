import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Fungi of Libya — Checklist",
    page_icon="🍄",
    layout="wide",
)

# الهوية البصرية: أخضر داكن، خلفية كريمية منقطة، وبطاقات إحصائية
st.markdown(
    """
    <style>
        .stApp {
            background-color: #fbf7ef;
            background-image: radial-gradient(#dfd6c3 1px, transparent 1px);
            background-size: 22px 22px;
        }
        .hero-box {
            background-color: #163d2d;
            color: #f7f4ec;
            padding: 2.2rem 2.4rem;
            border-radius: 6px;
            margin-bottom: 1.4rem;
        }
        .hero-box h1 {
            color: #ffffff;
            font-size: 2.4rem;
            margin: 0 0 0.5rem 0;
            font-weight: 700;
        }
        .hero-box p {
            color: #dce6e0;
            font-size: 1.05rem;
            margin: 0;
            max-width: 78ch;
            line-height: 1.6;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 1rem;
            margin-bottom: 1.6rem;
        }
        .stat-card {
            background-color: #163d2d;
            color: #f7f4ec;
            padding: 1.3rem 1.4rem;
            border-radius: 10px;
        }
        .stat-num {
            color: #e4a93b;
            font-size: 2.3rem;
            font-weight: 700;
            line-height: 1.1;
            margin-bottom: 0.45rem;
        }
        .stat-title {
            font-size: 1.02rem;
            font-weight: 600;
            margin-bottom: 0.35rem;
        }
        .stat-sub {
            color: #c8d6ce;
            font-size: 0.85rem;
            line-height: 1.45;
        }
        @media (max-width: 900px) {
            .stats-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# الترويسة المستقلة باسمكِ
st.markdown(
    """
    <div class="hero-box">
        <h1>Fungi of Libya</h1>
        <p>
            Every name in the updated checklist of Libyan fungi by <strong>Asmaa A. Abdulsayed</strong>
            (أسماء المبروك عبد السيد), 2026. Independent reference portal — separate from Egypt.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# البطاقات الإحصائية الأربع
st.markdown(
    """
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-num">716</div>
            <div class="stat-title">names in the checklist</div>
            <div class="stat-sub">Audited baseline &amp; literature records</div>
        </div>
        <div class="stat-card">
            <div class="stat-num">588</div>
            <div class="stat-title">species after checking</div>
            <div class="stat-sub">Fungi &amp; chromistan analogues after taxonomic review</div>
        </div>
        <div class="stat-card">
            <div class="stat-num">174</div>
            <div class="stat-title">name changes</div>
            <div class="stat-sub">Synonyms &amp; spelling corrections</div>
        </div>
        <div class="stat-card">
            <div class="stat-num">18</div>
            <div class="stat-title">records excluded</div>
            <div class="stat-sub">Out-of-scope or non-name entries</div>
        </div>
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
    "Upload audited Excel file (.xlsx) — or keep Libya_Fungi_Checklist.xlsx in the repository root",
    type=["xlsx", "xls"],
)

try:
    if uploaded_file is not None:
        df = load_excel(uploaded_file)
    else:
        df = load_excel(default_file)
except Exception as e:
    st.error(f"تعذّر قراءة ملف الإكسل: {e}")
    st.info("ارفعي ملف الإكسل المدقق إلى المستودع باسم Libya_Fungi_Checklist.xlsx أو ارفعيه من الأداة أعلاه.")
    st.stop()

col_name = find_column(df, "name")
col_syn = find_column(df, "synonym")
col_status = find_column(df, "status")
col_source = find_column(df, "source")
col_host = find_column(df, "host")
col_locality = find_column(df, "locality")

st.subheader("Search the checklist")

c1, c2 = st.columns([3, 1])
with c1:
    query = st.text_input(
        "Search (multi-word: name, synonym, host, locality)",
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

st.caption(f"Showing {len(filtered)} of {len(df)} records")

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
