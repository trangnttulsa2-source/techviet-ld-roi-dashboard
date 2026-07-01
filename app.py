"""
TechViet Corporation - Learning & Development ROI Dashboard
Run: streamlit run app.py
"""

from __future__ import annotations

import math
from io import BytesIO
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import r2_score
from sklearn.preprocessing import StandardScaler

# =========================================================
# App constants
# =========================================================

st.set_page_config(
    page_title="TechViet L&D ROI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_DATA_PATH = Path("data/LD_ROI_Data.xlsx")

EXPECTED_COLUMNS = [
    "Training_Record_ID",
    "Employee_ID",
    "Employee_Name",
    "Department",
    "Position_Level",
    "Years_of_Service",
    "Monthly_Salary_VND",
    "Program_ID",
    "Program_Name",
    "Program_Category",
    "Training_Year",
    "Training_Quarter",
    "Training_Date",
    "Duration_Hours",
    "Cost_Per_Person_VND",
    "Provider",
    "Completion_Status",
    "Pre_Test_Score",
    "Post_Test_Score",
    "Knowledge_Gain",
    "Satisfaction_Score",
    "Performance_Before",
    "KPI_Achievement_Before_Pct",
    "Revenue_Before_VND",
    "Performance_After",
    "KPI_Achievement_After_Pct",
    "Revenue_After_VND",
    "Performance_Improvement",
    "Revenue_Increase_VND",
    "Estimated_Annual_Benefit_VND",
    "Training_ROI_Pct",
]

CRITICAL_COLUMNS = [
    "Training_Record_ID",
    "Employee_ID",
    "Department",
    "Program_Name",
    "Program_Category",
    "Training_Year",
    "Training_Quarter",
    "Cost_Per_Person_VND",
    "Provider",
    "Completion_Status",
    "Knowledge_Gain",
    "Satisfaction_Score",
    "Performance_Improvement",
    "Estimated_Annual_Benefit_VND",
    "Training_ROI_Pct",
]

NUMERIC_COLUMNS = [
    "Years_of_Service",
    "Monthly_Salary_VND",
    "Training_Year",
    "Duration_Hours",
    "Cost_Per_Person_VND",
    "Pre_Test_Score",
    "Post_Test_Score",
    "Knowledge_Gain",
    "Satisfaction_Score",
    "Performance_Before",
    "KPI_Achievement_Before_Pct",
    "Revenue_Before_VND",
    "Performance_After",
    "KPI_Achievement_After_Pct",
    "Revenue_After_VND",
    "Performance_Improvement",
    "Revenue_Increase_VND",
    "Estimated_Annual_Benefit_VND",
    "Training_ROI_Pct",
]

FILTER_COLUMNS = [
    "Training_Year",
    "Training_Quarter",
    "Department",
    "Position_Level",
    "Program_Category",
    "Program_Name",
    "Provider",
    "Completion_Status",
    "Employee_ID",
    "Employee_Name",
]

PALETTE = {
    "navy": "#0A192F",
    "deep_blue": "#0F3D5E",
    "teal": "#0E7490",
    "cyan": "#06B6D4",
    "emerald": "#10B981",
    "ice": "#E0F2FE",
    "light": "#F8FAFC",
    "text": "#0F172A",
    "muted": "#64748B",
    "line": "#CBD5E1",
    "warn": "#F59E0B",
    "danger": "#DC2626",
}

PLOTLY_TEMPLATE = "plotly_white"
COLOR_SEQUENCE = [
    PALETTE["teal"],
    PALETTE["cyan"],
    PALETTE["emerald"],
    PALETTE["deep_blue"],
    "#38BDF8",
    "#14B8A6",
    "#22C55E",
    "#60A5FA",
]


# =========================================================
# Styling
# =========================================================

st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}

        .stApp {{
            background: linear-gradient(180deg, {PALETTE['light']} 0%, #FFFFFF 46%, {PALETTE['ice']} 130%);
            color: {PALETTE['text']};
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {PALETTE['navy']} 0%, {PALETTE['deep_blue']} 100%);
        }}
        [data-testid="stSidebar"] * {{
            color: #F8FAFC !important;
        }}
        [data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] * {{
            color: {PALETTE['text']} !important;
        }}
        [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] * {{
            color: {PALETTE['text']} !important;
        }}

        .hero-card {{
            border: 1px solid rgba(14, 116, 144, 0.20);
            background: linear-gradient(135deg, {PALETTE['navy']} 0%, {PALETTE['deep_blue']} 54%, {PALETTE['teal']} 100%);
            color: #FFFFFF;
            padding: 28px 30px;
            border-radius: 24px;
            box-shadow: 0 18px 42px rgba(15, 23, 42, 0.18);
            margin-bottom: 18px;
        }}
        .hero-kicker {{
            text-transform: uppercase;
            letter-spacing: 0.12em;
            font-size: 0.78rem;
            font-weight: 700;
            color: #A5F3FC;
            margin-bottom: 8px;
        }}
        .hero-title {{
            font-size: 2.08rem;
            font-weight: 800;
            line-height: 1.18;
            margin-bottom: 10px;
        }}
        .hero-sub {{
            color: #DFFAFE;
            font-size: 1.02rem;
            line-height: 1.6;
            max-width: 1120px;
        }}

        .section-title {{
            margin-top: 22px;
            margin-bottom: 10px;
            font-size: 1.40rem;
            font-weight: 800;
            color: {PALETTE['navy']};
        }}
        .section-subtitle {{
            font-size: 0.94rem;
            color: {PALETTE['muted']};
            margin-top: -4px;
            margin-bottom: 12px;
        }}

        .kpi-card {{
            background: rgba(255,255,255,0.90);
            border: 1px solid rgba(14, 116, 144, 0.16);
            border-radius: 18px;
            padding: 16px 17px;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
            min-height: 124px;
        }}
        .kpi-label {{
            color: {PALETTE['muted']};
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 7px;
        }}
        .kpi-value {{
            color: {PALETTE['navy']};
            font-size: 1.42rem;
            font-weight: 800;
            line-height: 1.20;
            margin-bottom: 8px;
        }}
        .kpi-note {{
            color: {PALETTE['muted']};
            font-size: 0.78rem;
            line-height: 1.35;
        }}

        .answer-card {{
            border-left: 6px solid {PALETTE['emerald']};
            border-radius: 18px;
            padding: 17px 20px;
            background: #ECFDF5;
            box-shadow: 0 8px 20px rgba(16, 185, 129, 0.08);
            margin: 10px 0 16px 0;
        }}
        .answer-card b {{ color: {PALETTE['navy']}; }}

        .insight-box {{
            background: white;
            border: 1px solid rgba(14, 116, 144, 0.16);
            border-radius: 18px;
            padding: 16px 18px;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.055);
            min-height: 190px;
        }}
        .insight-box h4 {{
            margin: 0 0 10px 0;
            color: {PALETTE['navy']};
            font-size: 1rem;
        }}
        .insight-box li {{
            margin-bottom: 8px;
            color: {PALETTE['text']};
            line-height: 1.45;
        }}

        .formula-note {{
            background: #FFFFFF;
            border: 1px dashed rgba(14, 116, 144, 0.30);
            border-radius: 14px;
            padding: 12px 15px;
            color: {PALETTE['muted']};
            font-size: 0.88rem;
            margin: 10px 0 18px 0;
        }}

        div[data-testid="stMetric"] {{
            background: white;
            padding: 14px 16px;
            border-radius: 16px;
            border: 1px solid rgba(14, 116, 144, 0.15);
            box-shadow: 0 7px 18px rgba(15, 23, 42, 0.05);
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# Utility functions
# =========================================================

def fmt_vnd(value: float | int | None) -> str:
    if value is None or pd.isna(value) or not np.isfinite(value):
        return "0 ₫"
    return f"{value:,.0f} ₫"


def fmt_num(value: float | int | None, decimals: int = 1) -> str:
    if value is None or pd.isna(value) or not np.isfinite(value):
        return "0"
    return f"{value:,.{decimals}f}"


def fmt_pct(value: float | int | None, decimals: int = 1) -> str:
    if value is None or pd.isna(value) or not np.isfinite(value):
        return "0.0%"
    return f"{value:,.{decimals}f}%"


def safe_div(numerator: float, denominator: float) -> float:
    if denominator is None or denominator == 0 or pd.isna(denominator):
        return 0.0
    return float(numerator) / float(denominator)


def card(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(title: str, subtitle: str = "") -> None:
    st.markdown(f"<div class='section-title'>{title}</div>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<div class='section-subtitle'>{subtitle}</div>", unsafe_allow_html=True)


def render_list_box(title: str, items: Iterable[str], empty_text: str = "Chưa có dữ liệu phù hợp.") -> None:
    items = [str(item) for item in items if str(item).strip()]
    if not items:
        items = [empty_text]
    html_items = "".join([f"<li>{item}</li>" for item in items])
    st.markdown(
        f"""
        <div class="insight-box">
            <h4>{title}</h4>
            <ol>{html_items}</ol>
        </div>
        """,
        unsafe_allow_html=True,
    )


def normalize_columns(columns: Iterable[str]) -> List[str]:
    clean = []
    for col in columns:
        clean.append(str(col).strip().replace("\n", " ").replace("\r", " "))
    return clean


def to_number(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace("₫", "", regex=False)
        .str.replace("VND", "", case=False, regex=False)
        .str.replace("%", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace(" ", "", regex=False)
        .replace({"": np.nan, "nan": np.nan, "None": np.nan, "-": np.nan})
    )
    return pd.to_numeric(cleaned, errors="coerce")


def chart_layout(fig: go.Figure, height: int = 430) -> go.Figure:
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=height,
        margin=dict(l=18, r=18, t=55, b=36),
        font=dict(family="Inter, Arial", color=PALETTE["text"]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=COLOR_SEQUENCE,
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#E2E8F0", zeroline=False)
    return fig


def sort_quarter_values(values: Iterable) -> List:
    def key_func(x):
        text = str(x)
        q = 0
        y = 0
        if "Q" in text.upper():
            try:
                q = int(text.upper().split("Q")[-1].split("-")[0].strip())
            except Exception:
                q = 0
        for part in text.replace("/", "-").split("-"):
            if part.strip().isdigit() and len(part.strip()) == 4:
                y = int(part.strip())
        return (y, q, text)
    return sorted([v for v in values if pd.notna(v)], key=key_func)


# =========================================================
# Data functions
# =========================================================

@st.cache_data(show_spinner=False)
def load_data(file_bytes: bytes | None, default_path: str) -> Tuple[pd.DataFrame, str, List[str]]:
    """Load Excel data and auto-detect the sheet containing L&D records."""
    if file_bytes is not None:
        excel = pd.ExcelFile(BytesIO(file_bytes), engine="openpyxl")
    else:
        if not Path(default_path).exists():
            raise FileNotFoundError(
                f"Không tìm thấy file mặc định tại {default_path}. Hãy đặt file Excel vào thư mục data/."
            )
        excel = pd.ExcelFile(default_path, engine="openpyxl")

    sheet_scores: List[Tuple[int, str]] = []
    for sheet in excel.sheet_names:
        try:
            preview = pd.read_excel(excel, sheet_name=sheet, nrows=3, engine="openpyxl")
            preview.columns = normalize_columns(preview.columns)
            overlap = len(set(preview.columns) & set(EXPECTED_COLUMNS))
            priority = sum(c in preview.columns for c in ["Training_Record_ID", "Employee_ID", "Department", "Training_ROI_Pct"])
            sheet_scores.append((overlap * 10 + priority, sheet))
        except Exception:
            sheet_scores.append((0, sheet))

    best_sheet = max(sheet_scores, key=lambda x: x[0])[1] if sheet_scores else excel.sheet_names[0]
    df = pd.read_excel(excel, sheet_name=best_sheet, engine="openpyxl")
    df.columns = normalize_columns(df.columns)
    return df, best_sheet, excel.sheet_names


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean column names, convert numeric/date fields, and standardize categories."""
    df = df.copy()
    df.columns = normalize_columns(df.columns)

    # Drop completely empty rows/columns.
    df = df.dropna(how="all").dropna(axis=1, how="all")

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = to_number(df[col])

    if "Training_Date" in df.columns:
        df["Training_Date"] = pd.to_datetime(df["Training_Date"], errors="coerce", dayfirst=True)

    text_cols = [c for c in df.columns if c not in NUMERIC_COLUMNS and c != "Training_Date"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"nan": np.nan, "None": np.nan, "": np.nan})

    if "Provider" in df.columns:
        df["Provider"] = (
            df["Provider"].astype(str).str.strip().str.title().replace({"Nan": np.nan})
        )

    if "Completion_Status" in df.columns:
        df["Completion_Status"] = df["Completion_Status"].astype(str).str.strip().replace({"nan": np.nan})

    if "Training_Year" in df.columns:
        df["Training_Year"] = pd.to_numeric(df["Training_Year"], errors="coerce").astype("Int64")

    return df


def validate_columns(df: pd.DataFrame) -> Tuple[List[str], List[str]]:
    missing_critical = [c for c in CRITICAL_COLUMNS if c not in df.columns]
    missing_expected = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    return missing_critical, missing_expected


def apply_filters(df: pd.DataFrame, filters: Dict[str, List]) -> pd.DataFrame:
    filtered = df.copy()
    for col, selected in filters.items():
        if col not in filtered.columns or not selected:
            continue
        filtered = filtered[filtered[col].astype(str).isin([str(x) for x in selected])]
    return filtered


def is_completed(series: pd.Series) -> pd.Series:
    
    clean = series.astype(str).str.lower().str.strip()
    negative = clean.str.contains("incomplete|not complete|not completed|chưa|không|cancel|drop|failed", regex=True, na=False)
    positive = clean.isin(["completed", "complete", "done", "hoàn thành", "finished", "pass", "passed"]) | clean.str.contains("^completed$|^complete$|^done$|hoàn thành", regex=True, na=False)
    return positive & ~negative


def calculate_kpis(df: pd.DataFrame) -> Dict[str, float]:
    investment = df.get("Cost_Per_Person_VND", pd.Series(dtype=float)).sum(skipna=True)
    benefit = df.get("Estimated_Annual_Benefit_VND", pd.Series(dtype=float)).sum(skipna=True)
    net_benefit = benefit - investment
    overall_roi = safe_div(net_benefit, investment) * 100
    benefit_per_vnd = safe_div(benefit, investment)
    net_profit_per_vnd = safe_div(net_benefit, investment)

    if "Training_Record_ID" in df.columns:
        total_records = df["Training_Record_ID"].nunique(dropna=True)
    else:
        total_records = len(df)

    unique_employees = df["Employee_ID"].nunique(dropna=True) if "Employee_ID" in df.columns else 0
    completion_rate = safe_div(is_completed(df["Completion_Status"]).sum(), len(df)) * 100 if "Completion_Status" in df.columns and len(df) else 0

    return {
        "Total Investment": investment,
        "Total Benefit": benefit,
        "Net Benefit": net_benefit,
        "Overall ROI %": overall_roi,
        "Benefit per 1 VND": benefit_per_vnd,
        "Net Profit per 1 VND": net_profit_per_vnd,
        "Total Training Records": total_records,
        "Unique Employees": unique_employees,
        "Average Satisfaction Score": df["Satisfaction_Score"].mean(skipna=True) if "Satisfaction_Score" in df.columns else 0,
        "Completion Rate %": completion_rate,
        "Average Knowledge Gain": df["Knowledge_Gain"].mean(skipna=True) if "Knowledge_Gain" in df.columns else 0,
        "Average Performance Improvement": df["Performance_Improvement"].mean(skipna=True) if "Performance_Improvement" in df.columns else 0,
    }


def aggregate_roi(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    if group_col not in df.columns:
        return pd.DataFrame()
    required = ["Cost_Per_Person_VND", "Estimated_Annual_Benefit_VND"]
    if any(c not in df.columns for c in required):
        return pd.DataFrame()
    agg = (
        df.groupby(group_col, dropna=False)
        .agg(
            Investment=("Cost_Per_Person_VND", "sum"),
            Benefit=("Estimated_Annual_Benefit_VND", "sum"),
            Records=(group_col, "size"),
        )
        .reset_index()
        .rename(columns={group_col: "Group"})
    )
    agg["Net_Benefit"] = agg["Benefit"] - agg["Investment"]
    agg["ROI_Pct"] = np.where(agg["Investment"] != 0, agg["Net_Benefit"] / agg["Investment"] * 100, 0)
    agg["Benefit_per_1_VND"] = np.where(agg["Investment"] != 0, agg["Benefit"] / agg["Investment"], 0)
    return agg.sort_values("ROI_Pct", ascending=False)


def generate_optimization_matrix(df: pd.DataFrame, group_col: str = "Program_Name") -> pd.DataFrame:
    base = aggregate_roi(df, group_col)
    if base.empty:
        return base
    roi_threshold = base["ROI_Pct"].median()
    cost_threshold = base["Investment"].median()

    def label(row):
        if row["ROI_Pct"] >= roi_threshold and row["Investment"] <= cost_threshold:
            return "Invest"
        if row["ROI_Pct"] >= roi_threshold and row["Investment"] > cost_threshold:
            return "Maintain"
        if row["ROI_Pct"] < roi_threshold and row["Investment"] <= cost_threshold:
            return "Redesign"
        return "Divest"

    base["Action"] = base.apply(label, axis=1)
    return base


def generate_priority_table(df: pd.DataFrame) -> pd.DataFrame:
    needed = ["KPI_Achievement_After_Pct", "Knowledge_Gain", "Satisfaction_Score", "Performance_Improvement"]
    if any(c not in df.columns for c in needed):
        return pd.DataFrame()
    out = df.copy()
    out["KPI gap"] = (100 - out["KPI_Achievement_After_Pct"]).clip(lower=0)
    out["Learning Potential"] = (
        out["Knowledge_Gain"].fillna(0)
        + out["Satisfaction_Score"].fillna(0)
        + out["Performance_Improvement"].fillna(0)
    )
    out["Priority Score"] = out["KPI gap"] * out["Learning Potential"]
    out["Recommendation"] = np.where(
        out["Priority Score"] >= out["Priority Score"].quantile(0.75),
        "Ưu tiên đào tạo/coaching trong kỳ tới",
        "Theo dõi và đào tạo bổ sung theo nhu cầu",
    )
    display_cols = [
        "Employee_ID",
        "Employee_Name",
        "Department",
        "Program_Category",
        "KPI gap",
        "Priority Score",
        "Recommendation",
    ]
    display_cols = [c for c in display_cols if c in out.columns]
    return out.sort_values("Priority Score", ascending=False).head(20)[display_cols]


def generate_insights(df: pd.DataFrame) -> Tuple[List[str], List[str], List[str]]:
    """Rule-based insight generator for the current filtered dataset."""
    insights: List[str] = []
    recommendations: List[str] = []
    risks: List[str] = []

    if df.empty:
        return ["Không có dữ liệu sau khi lọc."], ["Hãy bấm Reset Filter hoặc chọn lại bộ lọc."], ["Dữ liệu rỗng nên chưa thể đánh giá rủi ro."]

    kpis = calculate_kpis(df)
    benefit_per_vnd = kpis["Benefit per 1 VND"]
    net_per_vnd = kpis["Net Profit per 1 VND"]
    roi = kpis["Overall ROI %"]
    completion = kpis["Completion Rate %"]
    avg_sat = kpis["Average Satisfaction Score"]
    avg_perf = kpis["Average Performance Improvement"]
    avg_gain = kpis["Average Knowledge Gain"]

    if benefit_per_vnd > 1:
        insights.append(
            f"L&D tạo giá trị dương: 1 VNĐ đầu tư tạo ra khoảng {fmt_num(benefit_per_vnd, 2)} VNĐ lợi ích và {fmt_num(net_per_vnd, 2)} VNĐ lợi nhuận ròng."
        )
    else:
        insights.append(
            f"L&D chưa hòa vốn ở tập dữ liệu đang lọc: 1 VNĐ đầu tư chỉ tạo ra {fmt_num(benefit_per_vnd, 2)} VNĐ lợi ích."
        )

    if roi >= 100:
        insights.append(f"Overall ROI đạt {fmt_pct(roi)}, cho thấy hiệu quả đầu tư vượt trội so với chi phí đào tạo.")
    elif roi > 0:
        insights.append(f"Overall ROI đạt {fmt_pct(roi)}, tạo giá trị dương nhưng vẫn còn dư địa tối ưu chi phí/chương trình.")
    else:
        risks.append(f"Overall ROI đang âm ({fmt_pct(roi)}), cần rà soát danh mục đào tạo chi phí cao hoặc benefit thấp.")

    for group_col, label in [("Program_Category", "nhóm chương trình"), ("Department", "phòng ban"), ("Provider", "nhà cung cấp")]:
        agg = aggregate_roi(df, group_col)
        if not agg.empty:
            top = agg.iloc[0]
            low = agg.iloc[-1]
            insights.append(f"{label.title()} có ROI cao nhất là {top['Group']} với ROI {fmt_pct(top['ROI_Pct'])}.")
            if low["ROI_Pct"] < max(0, roi * 0.4):
                risks.append(f"{label.title()} {low['Group']} có ROI thấp ({fmt_pct(low['ROI_Pct'])}), cần xem lại chi phí, nội dung hoặc đối tượng học.")

    if "Provider" in df.columns:
        provider_roi = aggregate_roi(df, "Provider")
        if len(provider_roi) >= 2 and {"Internal", "External"}.issubset(set(provider_roi["Group"].astype(str))):
            internal_roi = provider_roi.loc[provider_roi["Group"].astype(str) == "Internal", "ROI_Pct"].iloc[0]
            external_roi = provider_roi.loc[provider_roi["Group"].astype(str) == "External", "ROI_Pct"].iloc[0]
            if internal_roi > external_roi:
                recommendations.append(
                    f"Tăng tỷ trọng internal training vì ROI Internal ({fmt_pct(internal_roi)}) đang cao hơn External ({fmt_pct(external_roi)})."
                )
            elif external_roi > internal_roi:
                recommendations.append(
                    f"Duy trì các nhà cung cấp external có hiệu quả cao vì ROI External ({fmt_pct(external_roi)}) đang cao hơn Internal ({fmt_pct(internal_roi)})."
                )

    cat_roi = aggregate_roi(df, "Program_Category")
    if not cat_roi.empty:
        top_cat = cat_roi.iloc[0]
        recommendations.append(
            f"Ưu tiên ngân sách cho nhóm {top_cat['Group']} vì đang có ROI cao nhất ({fmt_pct(top_cat['ROI_Pct'])}) và benefit/1 VNĐ đạt {fmt_num(top_cat['Benefit_per_1_VND'], 2)}."
        )

    matrix = generate_optimization_matrix(df, "Program_Name")
    if not matrix.empty:
        divest = matrix[matrix["Action"].isin(["Divest", "Redesign"])].sort_values("Investment", ascending=False).head(3)
        invest = matrix[matrix["Action"] == "Invest"].head(3)
        if not invest.empty:
            recommendations.append(
                "Nhân rộng các chương trình thuộc nhóm Invest: " + ", ".join(invest["Group"].astype(str).tolist()) + "."
            )
        if not divest.empty:
            risks.append(
                "Cần tái thiết kế hoặc loại bỏ các chương trình có ROI thấp/chi phí kém hiệu quả: " + ", ".join(divest["Group"].astype(str).tolist()) + "."
            )

    if avg_sat >= 4.2 and avg_perf < max(0.3, df.get("Performance_Improvement", pd.Series([0])).median()):
        risks.append("Điểm hài lòng cao nhưng cải thiện hiệu suất chưa tương xứng: có dấu hiệu 'học hài lòng nhưng chưa chuyển hóa thành hiệu suất'.")

    if completion < 85:
        risks.append(f"Completion Rate chỉ đạt {fmt_pct(completion)}, có rủi ro thất thoát ngân sách do học viên chưa hoàn thành chương trình.")

    if avg_sat < 3.5:
        risks.append(f"Satisfaction Score trung bình thấp ({fmt_num(avg_sat, 1)}/5), cần đánh giá lại trải nghiệm học tập và chất lượng trainer.")

    recommendations.append("Dùng Training Optimization Matrix để phân bổ ngân sách theo 4 nhóm Invest/Maintain/Redesign/Divest thay vì phân bổ đều.")
    recommendations.append("Theo dõi Knowledge Gain, Performance Improvement và ROI sau 60-90 ngày để chứng minh chuyển hóa đào tạo thành kết quả kinh doanh.")

    # Keep the dashboard crisp.
    return insights[:5], recommendations[:5], risks[:5]


# =========================================================
# Export functions
# =========================================================

def export_filtered_data(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Filtered_Data")
        worksheet = writer.sheets["Filtered_Data"]
        for idx, col in enumerate(df.columns):
            width = min(max(len(str(col)) + 2, 12), 34)
            worksheet.set_column(idx, idx, width)
    return output.getvalue()


def export_insight_summary(kpis: Dict[str, float], insights: List[str], recommendations: List[str], risks: List[str]) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        pd.DataFrame([kpis]).to_excel(writer, index=False, sheet_name="KPI_Summary")
        rows = []
        for category, items in [("Insight", insights), ("Recommendation", recommendations), ("Risk", risks)]:
            for i, item in enumerate(items, start=1):
                rows.append({"Type": category, "No.": i, "Content": item})
        pd.DataFrame(rows).to_excel(writer, index=False, sheet_name="Executive_Insight")
    return output.getvalue()


def insight_summary_csv(insights: List[str], recommendations: List[str], risks: List[str]) -> bytes:
    rows = []
    for category, items in [("Insight", insights), ("Recommendation", recommendations), ("Risk", risks)]:
        for i, item in enumerate(items, start=1):
            rows.append({"Type": category, "No.": i, "Content": item})
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")


# =========================================================
# Dashboard sections
# =========================================================

def build_header(kpis: Dict[str, float], df: pd.DataFrame, source_label: str, sheet_name: str) -> None:
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-kicker">The Outcome • L&D Economic Value</div>
            <div class="hero-title">TechViet Learning & Development ROI Dashboard</div>
            <div class="hero-sub">
                Dashboard tự động phân tích hiệu quả đào tạo theo 4 cấp độ: Descriptive, Diagnostic, Predictive và Prescriptive.
                Nguồn dữ liệu: <b>{source_label}</b> • Sheet đang đọc: <b>{sheet_name}</b> • Số dòng sau lọc: <b>{len(df):,}</b>.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="answer-card">
            <b>Câu 1 - Kết luận ROI:</b> 1 VNĐ đầu tư tạo ra <b>{fmt_num(kpis['Benefit per 1 VND'], 2)} VNĐ lợi ích</b>
            và <b>{fmt_num(kpis['Net Profit per 1 VND'], 2)} VNĐ lợi nhuận ròng</b>.
            Tổng đầu tư là <b>{fmt_vnd(kpis['Total Investment'])}</b>, tổng lợi ích là <b>{fmt_vnd(kpis['Total Benefit'])}</b>,
            lợi ích ròng là <b>{fmt_vnd(kpis['Net Benefit'])}</b>, tương đương ROI tổng <b>{fmt_pct(kpis['Overall ROI %'])}</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_kpi_cards(kpis: Dict[str, float]) -> None:
    cols = st.columns(6)
    with cols[0]:
        card("Total Investment", fmt_vnd(kpis["Total Investment"]), "SUM(Cost_Per_Person_VND)")
    with cols[1]:
        card("Total Benefit", fmt_vnd(kpis["Total Benefit"]), "SUM(Estimated_Annual_Benefit_VND)")
    with cols[2]:
        card("Net Benefit", fmt_vnd(kpis["Net Benefit"]), "Total Benefit - Total Investment")
    with cols[3]:
        card("Overall ROI %", fmt_pct(kpis["Overall ROI %"]), "Net Benefit / Total Investment × 100")
    with cols[4]:
        card("Benefit / 1 VND", fmt_num(kpis["Benefit per 1 VND"], 2), "Total Benefit / Total Investment")
    with cols[5]:
        card("Net Profit / 1 VND", fmt_num(kpis["Net Profit per 1 VND"], 2), "Net Benefit / Total Investment")

    cols2 = st.columns(6)
    with cols2[0]:
        card("Training Records", fmt_num(kpis["Total Training Records"], 0), "Số lượt đào tạo")
    with cols2[1]:
        card("Unique Employees", fmt_num(kpis["Unique Employees"], 0), "Số nhân viên duy nhất")
    with cols2[2]:
        card("Avg Satisfaction", fmt_num(kpis["Average Satisfaction Score"], 1), "Điểm trung bình")
    with cols2[3]:
        card("Completion Rate", fmt_pct(kpis["Completion Rate %"]), "Completed / Total records")
    with cols2[4]:
        card("Avg Knowledge Gain", fmt_num(kpis["Average Knowledge Gain"], 1), "Post Test - Pre Test")
    with cols2[5]:
        card("Avg Performance Gain", fmt_num(kpis["Average Performance Improvement"], 1), "After - Before")

    st.markdown(
        """
        <div class="formula-note">
            <b>Công thức:</b> Total Investment = SUM(Cost_Per_Person_VND) • Total Benefit = SUM(Estimated_Annual_Benefit_VND) •
            Net Benefit = Total Benefit - Total Investment • Benefit per 1 VND = Total Benefit / Total Investment •
            Net Profit per 1 VND = Net Benefit / Total Investment • Overall ROI % = Net Benefit / Total Investment × 100.
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_descriptive_section(df: pd.DataFrame) -> None:
    section("LEVEL 1: DESCRIPTIVE ANALYTICS – Cái gì đã xảy ra?", "Quy mô đào tạo, mức đầu tư, tỷ lệ hoàn thành và phân bổ nguồn lực.")

    left, right = st.columns([1.25, 1])
    with left:
        if {"Department", "Position_Level"}.issubset(df.columns):
            bar_df = df.groupby(["Department", "Position_Level"], dropna=False).size().reset_index(name="Training Records")
            fig = px.bar(
                bar_df,
                x="Department",
                y="Training Records",
                color="Position_Level",
                barmode="group",
                title="Số lượt đào tạo theo Department và Position Level",
                color_discrete_sequence=COLOR_SEQUENCE,
            )
            fig.update_layout(xaxis_tickangle=-25)
            st.plotly_chart(chart_layout(fig), use_container_width=True)
        else:
            st.info("Thiếu Department hoặc Position_Level để vẽ grouped bar chart.")

    with right:
        if "Provider" in df.columns and "Cost_Per_Person_VND" in df.columns:
            budget_df = df.groupby("Provider", dropna=False)["Cost_Per_Person_VND"].sum().reset_index()
            fig = px.pie(
                budget_df,
                names="Provider",
                values="Cost_Per_Person_VND",
                hole=0.56,
                title="Tỷ trọng ngân sách Internal vs External",
                color_discrete_sequence=COLOR_SEQUENCE,
            )
            fig.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(chart_layout(fig, height=360), use_container_width=True)
        else:
            st.info("Thiếu Provider hoặc Cost_Per_Person_VND để vẽ donut ngân sách.")

    col1, col2 = st.columns([1, 1.25])
    with col1:
        if "Provider" in df.columns:
            count_df = df.groupby("Provider", dropna=False).size().reset_index(name="Records")
            fig = px.pie(
                count_df,
                names="Provider",
                values="Records",
                hole=0.56,
                title="Tỷ trọng số lượng Internal vs External",
                color_discrete_sequence=COLOR_SEQUENCE,
            )
            fig.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(chart_layout(fig, height=360), use_container_width=True)
        else:
            st.info("Thiếu Provider để vẽ donut số lượng.")

    with col2:
        if {"Training_Quarter", "Program_Category"}.issubset(df.columns):
            heat = df.groupby(["Training_Quarter", "Program_Category"], dropna=False).size().reset_index(name="Records")
            pivot = heat.pivot(index="Program_Category", columns="Training_Quarter", values="Records").fillna(0)
            pivot = pivot.reindex(columns=sort_quarter_values(pivot.columns))
            fig = go.Figure(
                data=go.Heatmap(
                    z=pivot.values,
                    x=pivot.columns.astype(str),
                    y=pivot.index.astype(str),
                    colorscale=[[0, "#E0F2FE"], [0.5, "#06B6D4"], [1, "#0A192F"]],
                    hovertemplate="Quarter: %{x}<br>Category: %{y}<br>Records: %{z}<extra></extra>",
                )
            )
            fig.update_layout(title="Heatmap mật độ đào tạo theo Quarter và Program Category")
            st.plotly_chart(chart_layout(fig, height=360), use_container_width=True)
        else:
            st.info("Thiếu Training_Quarter hoặc Program_Category để vẽ heatmap.")


def build_diagnostic_section(df: pd.DataFrame) -> None:
    section("LEVEL 2: DIAGNOSTIC ANALYTICS – Tại sao xảy ra?", "Tìm yếu tố thúc đẩy ROI, chi phí, benefit và khả năng chuyển hóa học tập thành hiệu suất.")

    tabs = st.tabs(["ROI Drivers", "Learning Efficiency", "Correlation", "Pareto & ROI Distribution", "Ranking"])

    with tabs[0]:
        if {"Cost_Per_Person_VND", "Training_ROI_Pct", "Estimated_Annual_Benefit_VND", "Program_Category"}.issubset(df.columns):
            plot_df = df.copy()
            plot_df["Bubble_Benefit"] = plot_df["Estimated_Annual_Benefit_VND"].clip(lower=0)
            fig = px.scatter(
                plot_df,
                x="Cost_Per_Person_VND",
                y="Training_ROI_Pct",
                size="Bubble_Benefit",
                color="Program_Category",
                hover_data=[c for c in ["Program_Name", "Department", "Provider", "Employee_Name"] if c in df.columns],
                title="Cost per Person vs Training ROI %",
                color_discrete_sequence=COLOR_SEQUENCE,
                size_max=45,
            )
            fig.update_xaxes(tickprefix="₫", tickformat=",.0f")
            fig.update_yaxes(ticksuffix="%")
            st.plotly_chart(chart_layout(fig), use_container_width=True)
        else:
            st.info("Thiếu cột cho scatter plot ROI Drivers.")

    with tabs[1]:
        group_option = st.radio("Chọn cấp phân tích", ["Program_Category", "Program_Name"], horizontal=True, key="learning_group")
        if {group_option, "Knowledge_Gain", "Performance_Improvement"}.issubset(df.columns):
            dual_df = (
                df.groupby(group_option, dropna=False)
                .agg(Knowledge_Gain=("Knowledge_Gain", "mean"), Performance_Improvement=("Performance_Improvement", "mean"))
                .reset_index()
                .sort_values("Performance_Improvement", ascending=False)
                .head(20)
            )
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(go.Bar(x=dual_df[group_option], y=dual_df["Knowledge_Gain"], name="Knowledge Gain"), secondary_y=False)
            fig.add_trace(go.Scatter(x=dual_df[group_option], y=dual_df["Performance_Improvement"], name="Performance Improvement", mode="lines+markers"), secondary_y=True)
            fig.update_layout(title="Knowledge Gain và Performance Improvement")
            fig.update_yaxes(title_text="Knowledge Gain", secondary_y=False)
            fig.update_yaxes(title_text="Performance Improvement", secondary_y=True)
            fig.update_xaxes(tickangle=-30)
            st.plotly_chart(chart_layout(fig), use_container_width=True)
        else:
            st.info("Thiếu cột để vẽ dual analysis.")

    with tabs[2]:
        corr_cols = [
            "Years_of_Service",
            "Post_Test_Score",
            "Knowledge_Gain",
            "Satisfaction_Score",
            "Performance_Improvement",
            "Training_ROI_Pct",
        ]
        corr_cols = [c for c in corr_cols if c in df.columns]
        corr_df = df[corr_cols].dropna()
        if len(corr_cols) >= 2 and len(corr_df) >= 3:
            corr = corr_df.corr(numeric_only=True)
            fig = px.imshow(
                corr,
                text_auto=".2f",
                color_continuous_scale=[[0, "#0A192F"], [0.5, "#E0F2FE"], [1, "#10B981"]],
                zmin=-1,
                zmax=1,
                title="Correlation Matrix",
            )
            st.plotly_chart(chart_layout(fig), use_container_width=True)
        else:
            st.warning("Không đủ dữ liệu số để tính correlation matrix.")

    with tabs[3]:
        col1, col2 = st.columns([1.2, 1])
        with col1:
            if {"Program_Name", "Estimated_Annual_Benefit_VND"}.issubset(df.columns):
                pareto = (
                    df.groupby("Program_Name", dropna=False)["Estimated_Annual_Benefit_VND"]
                    .sum()
                    .reset_index()
                    .sort_values("Estimated_Annual_Benefit_VND", ascending=False)
                )
                pareto["Cumulative Benefit %"] = pareto["Estimated_Annual_Benefit_VND"].cumsum() / pareto["Estimated_Annual_Benefit_VND"].sum() * 100
                pareto_top = pareto.head(20)
                fig = make_subplots(specs=[[{"secondary_y": True}]])
                fig.add_trace(go.Bar(x=pareto_top["Program_Name"], y=pareto_top["Estimated_Annual_Benefit_VND"], name="Benefit"), secondary_y=False)
                fig.add_trace(go.Scatter(x=pareto_top["Program_Name"], y=pareto_top["Cumulative Benefit %"], name="Cumulative %", mode="lines+markers"), secondary_y=True)
                fig.add_hline(y=80, line_dash="dash", line_color=PALETTE["emerald"], secondary_y=True)
                fig.update_layout(title="Pareto Chart - Benefit theo Program Name")
                fig.update_yaxes(title_text="Benefit", secondary_y=False, tickprefix="₫", tickformat=",.0f")
                fig.update_yaxes(title_text="Cumulative %", secondary_y=True, ticksuffix="%", range=[0, 105])
                fig.update_xaxes(tickangle=-30)
                st.plotly_chart(chart_layout(fig), use_container_width=True)
            else:
                st.info("Thiếu Program_Name hoặc Estimated_Annual_Benefit_VND để vẽ Pareto chart.")
        with col2:
            box_option = st.selectbox("Box plot ROI theo", [c for c in ["Department", "Program_Category", "Provider", "Position_Level"] if c in df.columns])
            if box_option and "Training_ROI_Pct" in df.columns:
                fig = px.box(
                    df,
                    x=box_option,
                    y="Training_ROI_Pct",
                    points="outliers",
                    title=f"ROI Distribution theo {box_option}",
                    color=box_option,
                    color_discrete_sequence=COLOR_SEQUENCE,
                )
                fig.update_yaxes(ticksuffix="%")
                fig.update_xaxes(tickangle=-25)
                st.plotly_chart(chart_layout(fig), use_container_width=True)

    with tabs[4]:
        rank_cols = st.columns(2)
        with rank_cols[0]:
            top_roi = aggregate_roi(df, "Program_Name").head(10)
            st.markdown("**Top chương trình có ROI cao nhất**")
            if not top_roi.empty:
                st.dataframe(
                    top_roi[["Group", "Investment", "Benefit", "ROI_Pct", "Benefit_per_1_VND"]].rename(
                        columns={"Group": "Program_Name"}
                    ),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("Chưa đủ dữ liệu để tính Top ROI.")
        with rank_cols[1]:
            if {"Program_Name", "Estimated_Annual_Benefit_VND"}.issubset(df.columns):
                top_benefit = (
                    df.groupby("Program_Name", dropna=False)["Estimated_Annual_Benefit_VND"]
                    .sum()
                    .reset_index()
                    .sort_values("Estimated_Annual_Benefit_VND", ascending=False)
                    .head(10)
                )
                st.markdown("**Top chương trình tạo Benefit cao nhất**")
                st.dataframe(top_benefit, use_container_width=True, hide_index=True)
            else:
                st.info("Chưa đủ dữ liệu để tính Top Benefit.")


def build_predictive_section(df: pd.DataFrame) -> None:
    section("LEVEL 3: PREDICTIVE ANALYTICS – Điều gì có khả năng xảy ra?", "Mô hình dự báo đơn giản để ước tính benefit, high performer và xu hướng ngân sách.")

    tabs = st.tabs(["Benefit Forecast", "High Performer", "Budget Forecast", "Retention / Engagement Proxy"])

    features = ["Performance_Improvement", "Knowledge_Gain", "Satisfaction_Score", "Duration_Hours", "Cost_Per_Person_VND"]

    with tabs[0]:
        target = "Estimated_Annual_Benefit_VND" if "Estimated_Annual_Benefit_VND" in df.columns else "Revenue_Increase_VND"
        available_features = [f for f in features if f in df.columns]
        if target in df.columns and len(available_features) >= 2:
            model_df = df[available_features + [target]].dropna()
            if len(model_df) >= 15:
                X = model_df[available_features]
                y = model_df[target]
                model = LinearRegression()
                model.fit(X, y)
                pred = model.predict(X)
                r2 = r2_score(y, pred)
                model_df = model_df.copy()
                model_df["Predicted Benefit"] = pred

                c1, c2, c3 = st.columns(3)
                c1.metric("Rows used", f"{len(model_df):,}")
                c2.metric("R² Score", f"{r2:.3f}")
                c3.metric("Avg Predicted Benefit", fmt_vnd(model_df["Predicted Benefit"].mean()))

                fig = px.scatter(
                    model_df,
                    x=target,
                    y="Predicted Benefit",
                    title="Actual vs Predicted Benefit",
                    color_discrete_sequence=COLOR_SEQUENCE,
                )
                fig.update_xaxes(tickprefix="₫", tickformat=",.0f")
                fig.update_yaxes(tickprefix="₫", tickformat=",.0f")
                st.plotly_chart(chart_layout(fig), use_container_width=True)

                coef = pd.DataFrame({"Feature": available_features, "Coefficient": model.coef_}).sort_values("Coefficient", ascending=False)
                st.dataframe(coef, use_container_width=True, hide_index=True)
            else:
                st.warning("Không đủ dữ liệu sạch để chạy Linear Regression. Cần tối thiểu khoảng 15 dòng hợp lệ.")
        else:
            st.info("Thiếu target hoặc feature để dự báo benefit.")

    with tabs[1]:
        hp_features = [f for f in features if f in df.columns]
        if "KPI_Achievement_After_Pct" in df.columns and len(hp_features) >= 2:
            hp_df = df[hp_features + ["KPI_Achievement_After_Pct"] + [c for c in ["Employee_ID", "Employee_Name", "Program_Name"] if c in df.columns]].dropna()
            hp_df = hp_df.copy()
            hp_df["High Performer"] = (hp_df["KPI_Achievement_After_Pct"] >= 95).astype(int)
            if len(hp_df) >= 20 and hp_df["High Performer"].nunique() == 2:
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(hp_df[hp_features])
                clf = LogisticRegression(max_iter=500)
                clf.fit(X_scaled, hp_df["High Performer"])
                hp_df["High Performer Probability"] = clf.predict_proba(X_scaled)[:, 1]
                st.metric("Avg High Performer Probability", fmt_pct(hp_df["High Performer Probability"].mean() * 100))
                show_cols = [c for c in ["Employee_ID", "Employee_Name", "Program_Name", "KPI_Achievement_After_Pct", "High Performer Probability"] if c in hp_df.columns]
                st.dataframe(hp_df.sort_values("High Performer Probability", ascending=False)[show_cols].head(20), use_container_width=True, hide_index=True)

                if "Program_Name" in hp_df.columns:
                    prob_chart = hp_df.groupby("Program_Name")["High Performer Probability"].mean().reset_index().sort_values("High Performer Probability", ascending=False).head(15)
                    fig = px.bar(prob_chart, x="Program_Name", y="High Performer Probability", title="High Performer Probability theo Program", color_discrete_sequence=COLOR_SEQUENCE)
                    fig.update_yaxes(tickformat=".0%")
                    fig.update_xaxes(tickangle=-30)
                    st.plotly_chart(chart_layout(fig), use_container_width=True)
            else:
                hp_df["Rule-based High Performer Signal"] = np.where(hp_df["KPI_Achievement_After_Pct"] >= 95, "High Performer", "Needs Development")
                st.warning("Dữ liệu chưa đủ hoặc chỉ có một lớp High Performer. Dashboard chuyển sang rule-based segmentation.")
                show_cols = [c for c in ["Employee_ID", "Employee_Name", "Program_Name", "KPI_Achievement_After_Pct", "Rule-based High Performer Signal"] if c in hp_df.columns]
                st.dataframe(hp_df.sort_values("KPI_Achievement_After_Pct", ascending=False)[show_cols].head(20), use_container_width=True, hide_index=True)
        else:
            st.info("Thiếu KPI_Achievement_After_Pct hoặc feature để dự báo High Performer.")

    with tabs[2]:
        if {"Training_Year", "Cost_Per_Person_VND"}.issubset(df.columns):
            budget = df.groupby("Training_Year", dropna=True)["Cost_Per_Person_VND"].sum().reset_index().dropna()
            budget["Training_Year"] = budget["Training_Year"].astype(int)
            if budget["Training_Year"].nunique() >= 2:
                X = budget[["Training_Year"]]
                y = budget["Cost_Per_Person_VND"]
                model = LinearRegression()
                model.fit(X, y)
                next_year = int(budget["Training_Year"].max() + 1)
                forecast = float(model.predict(pd.DataFrame({"Training_Year": [next_year]}))[0])
                forecast_df = pd.concat(
                    [budget.assign(Type="Actual"), pd.DataFrame({"Training_Year": [next_year], "Cost_Per_Person_VND": [forecast], "Type": ["Forecast"]})],
                    ignore_index=True,
                )
                st.metric(f"Forecast Budget {next_year}", fmt_vnd(forecast))
                fig = px.line(forecast_df, x="Training_Year", y="Cost_Per_Person_VND", markers=True, color="Type", title="Budget Trend / Forecast", color_discrete_sequence=COLOR_SEQUENCE)
                fig.update_yaxes(tickprefix="₫", tickformat=",.0f")
                st.plotly_chart(chart_layout(fig), use_container_width=True)
            else:
                st.warning("Không đủ dữ liệu time series, đề xuất bổ sung dữ liệu nhiều năm hơn.")
        else:
            st.info("Thiếu Training_Year hoặc Cost_Per_Person_VND để forecast ngân sách.")

    with tabs[3]:
        needed = {"Satisfaction_Score", "Years_of_Service", "Training_ROI_Pct"}
        if needed.issubset(df.columns):
            proxy_df = df.copy()
            proxy_df["ROI_Size"] = proxy_df["Training_ROI_Pct"].clip(lower=0)
            if proxy_df["ROI_Size"].sum() == 0:
                proxy_df["ROI_Size"] = 1
            fig = px.scatter(
                proxy_df,
                x="Years_of_Service",
                y="Satisfaction_Score",
                color="Training_ROI_Pct",
                size="ROI_Size",
                hover_data=[c for c in ["Employee_Name", "Department", "Program_Name"] if c in df.columns],
                title="Retention / Engagement Proxy: Satisfaction, Tenure và ROI",
                color_continuous_scale=[PALETTE["deep_blue"], PALETTE["cyan"], PALETTE["emerald"]],
                size_max=35,
            )
            st.plotly_chart(chart_layout(fig), use_container_width=True)
            corr = df[["Satisfaction_Score", "Years_of_Service", "Training_ROI_Pct"]].corr(numeric_only=True)
            st.caption("Gợi ý đọc: Satisfaction cao + ROI cao ở nhóm thâm niên phù hợp có thể là tín hiệu đào tạo hỗ trợ engagement/retention tốt hơn.")
            st.dataframe(corr, use_container_width=True)
        else:
            st.info("Thiếu Satisfaction_Score, Years_of_Service hoặc Training_ROI_Pct để phân tích proxy retention/engagement.")


def build_prescriptive_section(df: pd.DataFrame) -> None:
    section("LEVEL 4: PRESCRIPTIVE ANALYTICS – Nên làm gì?", "What-if scenario, ma trận tối ưu đào tạo và danh sách ưu tiên hành động.")

    tabs = st.tabs(["What-if Scenario", "Optimization Matrix", "Smart Recommendation Engine"])

    with tabs[0]:
        if {"Program_Category", "Provider", "Cost_Per_Person_VND", "Estimated_Annual_Benefit_VND"}.issubset(df.columns):
            cats = sorted(df["Program_Category"].dropna().astype(str).unique().tolist())
            col1, col2, col3 = st.columns(3)
            with col1:
                source_cat = st.selectbox("Chuyển ngân sách từ", cats, index=0 if cats else None)
            with col2:
                target_cat = st.selectbox("Sang nhóm", cats, index=1 if len(cats) > 1 else 0)
            with col3:
                transfer_pct = st.slider("% ngân sách chuyển", 0, 80, 30, 5)

            col4, col5 = st.columns(2)
            with col4:
                internal_increase_pct = st.slider("Tăng tỷ lệ Internal training thêm", 0, 50, 15, 5)
            with col5:
                external_cost_reduction_pct = st.slider("Giảm chi phí External training", 0, 50, 10, 5)

            base_investment = df["Cost_Per_Person_VND"].sum()
            base_benefit = df["Estimated_Annual_Benefit_VND"].sum()

            cat_perf = aggregate_roi(df, "Program_Category")
            source_bpv = cat_perf.loc[cat_perf["Group"].astype(str) == str(source_cat), "Benefit_per_1_VND"]
            target_bpv = cat_perf.loc[cat_perf["Group"].astype(str) == str(target_cat), "Benefit_per_1_VND"]
            source_bpv = float(source_bpv.iloc[0]) if not source_bpv.empty else safe_div(base_benefit, base_investment)
            target_bpv = float(target_bpv.iloc[0]) if not target_bpv.empty else safe_div(base_benefit, base_investment)

            source_budget = df.loc[df["Program_Category"].astype(str) == str(source_cat), "Cost_Per_Person_VND"].sum()
            transfer_budget = source_budget * transfer_pct / 100

            provider_perf = aggregate_roi(df, "Provider")
            internal_bpv = provider_perf.loc[provider_perf["Group"].astype(str) == "Internal", "Benefit_per_1_VND"]
            internal_bpv = float(internal_bpv.iloc[0]) if not internal_bpv.empty else safe_div(base_benefit, base_investment)
            external_budget = df.loc[df["Provider"].astype(str) == "External", "Cost_Per_Person_VND"].sum()
            shift_to_internal = external_budget * internal_increase_pct / 100
            external_saving = external_budget * external_cost_reduction_pct / 100

            new_investment = max(base_investment - external_saving, 0)
            new_benefit = base_benefit - transfer_budget * source_bpv + transfer_budget * target_bpv
            new_benefit = new_benefit - shift_to_internal * safe_div(base_benefit, base_investment) + shift_to_internal * internal_bpv
            new_roi = safe_div(new_benefit - new_investment, new_investment) * 100
            base_roi = safe_div(base_benefit - base_investment, base_investment) * 100

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Base Investment", fmt_vnd(base_investment))
            c2.metric("Scenario Investment", fmt_vnd(new_investment), delta=fmt_vnd(new_investment - base_investment))
            c3.metric("Base ROI", fmt_pct(base_roi))
            c4.metric("Estimated New ROI", fmt_pct(new_roi), delta=fmt_pct(new_roi - base_roi))

            scenario_df = pd.DataFrame(
                {
                    "Scenario": ["Base", "After What-if"],
                    "Investment": [base_investment, new_investment],
                    "Benefit": [base_benefit, new_benefit],
                    "ROI %": [base_roi, new_roi],
                }
            )
            fig = px.bar(scenario_df, x="Scenario", y="ROI %", title="So sánh ROI trước và sau What-if", color="Scenario", color_discrete_sequence=COLOR_SEQUENCE)
            fig.update_yaxes(ticksuffix="%")
            st.plotly_chart(chart_layout(fig, height=360), use_container_width=True)
            st.caption("Lưu ý: What-if là mô phỏng rule-based, dùng hiệu suất Benefit/Cost hiện tại của từng nhóm để ước tính ROI mới.")
        else:
            st.info("Thiếu cột Program_Category, Provider, Cost hoặc Benefit để tạo What-if scenario.")

    with tabs[1]:
        group_col = st.selectbox("Ma trận theo", [c for c in ["Program_Name", "Program_Category", "Department"] if c in df.columns], key="matrix_group")
        matrix = generate_optimization_matrix(df, group_col)
        if not matrix.empty:
            action_color = {"Invest": PALETTE["emerald"], "Maintain": PALETTE["cyan"], "Redesign": PALETTE["warn"], "Divest": PALETTE["danger"]}
            fig = px.scatter(
                matrix,
                x="Investment",
                y="ROI_Pct",
                size="Benefit",
                color="Action",
                hover_name="Group",
                title="Training Optimization Matrix",
                color_discrete_map=action_color,
                size_max=45,
            )
            fig.add_vline(x=matrix["Investment"].median(), line_dash="dash", line_color=PALETTE["muted"])
            fig.add_hline(y=matrix["ROI_Pct"].median(), line_dash="dash", line_color=PALETTE["muted"])
            fig.update_xaxes(tickprefix="₫", tickformat=",.0f")
            fig.update_yaxes(ticksuffix="%")
            st.plotly_chart(chart_layout(fig), use_container_width=True)
            st.dataframe(matrix, use_container_width=True, hide_index=True)
        else:
            st.info("Chưa đủ dữ liệu để tạo Training Optimization Matrix.")

    with tabs[2]:
        priority = generate_priority_table(df)
        if not priority.empty:
            st.markdown(
                "**Công thức:** KPI gap = 100 - KPI_Achievement_After_Pct • Learning Potential = Knowledge_Gain + Satisfaction_Score + Performance_Improvement • Priority Score = KPI gap × Learning Potential"
            )
            st.dataframe(priority, use_container_width=True, hide_index=True)
        else:
            st.info("Thiếu dữ liệu KPI/Knowledge/Satisfaction/Performance để tạo Smart Recommendation Engine.")


def build_executive_insights(insights: List[str], recommendations: List[str], risks: List[str]) -> None:
    section("Executive Insight – Kết luận, khuyến nghị và cảnh báo", "Tự động sinh theo dữ liệu đang lọc để trả lời Câu 2 và Câu 3 của đề bài.")
    c1, c2, c3 = st.columns(3)
    with c1:
        render_list_box("5 insight quan trọng", insights)
    with c2:
        render_list_box("5 recommendation hành động", recommendations)
    with c3:
        render_list_box("Cảnh báo rủi ro", risks, "Chưa phát hiện rủi ro lớn trong bộ lọc hiện tại.")


# =========================================================
# Sidebar
# =========================================================

def build_sidebar(df: pd.DataFrame, sheet_names: List[str], sheet_name: str) -> Tuple[Dict[str, List], bytes | None, str]:
    st.sidebar.markdown("## 📊 TechViet L&D ROI")
    uploaded_file = st.sidebar.file_uploader("Upload file Excel mới", type=["xlsx", "xls"])
    file_bytes = uploaded_file.getvalue() if uploaded_file is not None else None
    source_label = uploaded_file.name if uploaded_file is not None else str(DEFAULT_DATA_PATH)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Data source")
    st.sidebar.caption(f"Sheet đang đọc: {sheet_name}")
    if len(sheet_names) > 1:
        st.sidebar.caption("App đã tự nhận diện sheet phù hợp nhất dựa trên các cột dữ liệu L&D ROI.")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Slicer / Filter")

    if st.sidebar.button("Reset Filter", use_container_width=True):
        for col in FILTER_COLUMNS:
            st.session_state[f"filter_{col}"] = []
        st.rerun()

    filters: Dict[str, List] = {}
    for col in FILTER_COLUMNS:
        if col not in df.columns:
            continue
        options = sorted(df[col].dropna().astype(str).unique().tolist())
        if col == "Training_Quarter":
            options = [str(x) for x in sort_quarter_values(options)]
        key = f"filter_{col}"
        if key not in st.session_state:
            st.session_state[key] = []
        selected = st.sidebar.multiselect(col, options=options, default=st.session_state[key], key=key)
        filters[col] = selected

    return filters, file_bytes, source_label


# =========================================================
# Main app
# =========================================================

def main() -> None:
    # First load the file from upload if present. Because the file uploader is in sidebar,
    # we render a lightweight uploader first, then reload when it changes.
    st.sidebar.markdown("## 📊 TechViet L&D ROI")
    initial_upload = st.sidebar.file_uploader("Upload file Excel mới", type=["xlsx", "xls"], key="main_upload")
    uploaded_bytes = initial_upload.getvalue() if initial_upload is not None else None
    source_label = initial_upload.name if initial_upload is not None else str(DEFAULT_DATA_PATH)

    try:
        raw_df, sheet_name, sheet_names = load_data(uploaded_bytes, str(DEFAULT_DATA_PATH))
    except Exception as e:
        st.error(f"Không thể đọc dữ liệu Excel: {e}")
        st.stop()

    df = clean_data(raw_df)
    missing_critical, missing_expected = validate_columns(df)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Data source")
    st.sidebar.caption(f"Nguồn: {source_label}")
    st.sidebar.caption(f"Sheet đang đọc: {sheet_name}")
    if len(sheet_names) > 1:
        st.sidebar.caption("App đã tự nhận diện sheet có nhiều cột L&D ROI nhất.")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Slicer / Filter")
    if st.sidebar.button("Reset Filter", use_container_width=True):
        for col in FILTER_COLUMNS:
            st.session_state[f"filter_{col}"] = []
        st.rerun()

    filters: Dict[str, List] = {}
    for col in FILTER_COLUMNS:
        if col not in df.columns:
            continue
        options = sorted(df[col].dropna().astype(str).unique().tolist())
        if col == "Training_Quarter":
            options = [str(x) for x in sort_quarter_values(options)]
        key = f"filter_{col}"
        if key not in st.session_state:
            st.session_state[key] = []
        filters[col] = st.sidebar.multiselect(col, options=options, default=st.session_state[key], key=key)

    df_filtered = apply_filters(df, filters)

    if missing_critical:
        st.warning(
            "File đang thiếu cột quan trọng: " + ", ".join(missing_critical) + ". Một số KPI/biểu đồ có thể không hiển thị."
        )
    elif missing_expected:
        st.info("Một số cột không bắt buộc đang thiếu: " + ", ".join(missing_expected[:8]) + ("..." if len(missing_expected) > 8 else ""))

    if df_filtered.empty:
        st.error("Không có dữ liệu sau khi áp dụng filter. Hãy bấm Reset Filter hoặc chọn lại bộ lọc.")
        st.stop()

    kpis = calculate_kpis(df_filtered)
    insights, recommendations, risks = generate_insights(df_filtered)

    build_header(kpis, df_filtered, source_label, sheet_name)
    build_kpi_cards(kpis)

    with st.expander("📥 Download dữ liệu và insight summary", expanded=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.download_button(
                "Download filtered data (.xlsx)",
                data=export_filtered_data(df_filtered),
                file_name="techviet_ld_roi_filtered_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        with c2:
            st.download_button(
                "Download insight summary (.xlsx)",
                data=export_insight_summary(kpis, insights, recommendations, risks),
                file_name="techviet_ld_roi_insight_summary.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        with c3:
            st.download_button(
                "Download insight summary (.csv)",
                data=insight_summary_csv(insights, recommendations, risks),
                file_name="techviet_ld_roi_insight_summary.csv",
                mime="text/csv",
                use_container_width=True,
            )

    build_descriptive_section(df_filtered)
    build_diagnostic_section(df_filtered)
    build_predictive_section(df_filtered)
    build_prescriptive_section(df_filtered)
    build_executive_insights(insights, recommendations, risks)

    st.markdown("---")
    st.caption(
        "The Action: Dashboard này tính toán động từ file Excel upload, không hard-code số liệu. Khi upload dữ liệu mới hoặc thay đổi slicer, toàn bộ KPI, chart, insight và recommendation sẽ tự cập nhật."
    )


if __name__ == "__main__":
    main()
