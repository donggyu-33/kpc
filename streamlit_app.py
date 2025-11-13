import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from io import StringIO


def make_sample_grades(n_students: int = 30) -> pd.DataFrame:
    np.random.seed(42)
    students = [f"Student {i+1}" for i in range(n_students)]
    classes = np.random.choice(["A", "B", "C"], size=n_students)
    math = np.clip(np.random.normal(70, 12, n_students).round(1), 0, 100)
    english = np.clip(np.random.normal(65, 15, n_students).round(1), 0, 100)
    science = np.clip(np.random.normal(72, 10, n_students).round(1), 0, 100)
    total = (math + english + science) / 3
    return pd.DataFrame({
        "Student": students,
        "Class": classes,
        "Math": math,
        "English": english,
        "Science": science,
        "Average": total.round(1),
    })


st.set_page_config(page_title="성적 시각화 앱", layout="wide")

st.title("📊 성적 데이터 시각화 도구")
st.write("CSV 파일을 업로드하거나 예제 데이터를 사용해 다양한 그래프를 확인하세요.")

# --- 파일 업로드 ---
uploaded = st.file_uploader("CSV 파일 업로드 (예: 성적 데이터)", type=["csv"] ,help="컬럼명에 숫자형 성적(예: Math, English)이 있어야 합니다.")

if uploaded is not None:
    try:
        df = pd.read_csv(uploaded)
    except Exception:
        # try with different encodings
        uploaded.seek(0)
        df = pd.read_csv(uploaded, encoding="utf-8", engine="python")
else:
    st.info("업로드된 파일이 없어 예제 성적 데이터를 사용합니다. 직접 업로드하면 그 데이터로 시각화됩니다.")
    df = make_sample_grades(40)

st.markdown("---")
st.subheader("데이터 미리보기")
st.dataframe(df.head(100), use_container_width=True)

# Helper lists
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

tabs = st.tabs(["Histogram", "Bar", "Scatter", "Boxplot"])

# Histogram tab
with tabs[0]:
    st.header("히스토그램")
    if not numeric_cols:
        st.warning("숫자형 컬럼이 없습니다. CSV를 확인하거나 숫자형 컬럼을 추가하세요.")
    else:
        col = st.selectbox("히스토그램 변수 선택", options=numeric_cols, key="hist_col")
        bins = st.slider("빈 개수", 5, 100, 20, key="hist_bins")
        chart = alt.Chart(df).mark_bar().encode(
            alt.X(f"{col}:Q", bin=alt.Bin(maxbins=bins)),
            y="count()",
            tooltip=[col, alt.Tooltip('count()', title='Count')],
        ).properties(width=700, height=400)
        st.altair_chart(chart, use_container_width=True)

# Bar tab
with tabs[1]:
    st.header("막대그래프")
    if not categorical_cols:
        st.warning("범주형(문자열) 컬럼이 없습니다. 그룹화할 컬럼이 필요합니다.")
    else:
        x_col = st.selectbox("X (범주) 선택", options=categorical_cols, key="bar_x")
        agg_option = st.selectbox("집계 방식", ["count", "mean", "sum"], key="bar_agg")
        y_candidates = numeric_cols if numeric_cols else []
        y_col = st.selectbox("Y (숫자) 선택 (mean/sum 용)", options=[None] + y_candidates, key="bar_y")
        if agg_option == "count":
            agg_df = df.groupby(x_col).size().reset_index(name="count")
            chart = alt.Chart(agg_df).mark_bar().encode(
                x=alt.X(f"{x_col}:N", sort="-y"),
                y=alt.Y("count:Q"),
                tooltip=[x_col, "count"],
            )
        else:
            if not y_col:
                st.warning("mean 또는 sum을 선택하려면 Y(숫자) 컬럼을 선택하세요.")
                chart = None
            else:
                if agg_option == "mean":
                    agg_df = df.groupby(x_col)[y_col].mean().reset_index()
                    y_field = f"{y_col} mean"
                else:
                    agg_df = df.groupby(x_col)[y_col].sum().reset_index()
                    y_field = f"{y_col} sum"
                agg_df = agg_df.rename(columns={y_col: y_field})
                chart = alt.Chart(agg_df).mark_bar().encode(
                    x=alt.X(f"{x_col}:N", sort="-y"),
                    y=alt.Y(f"{y_field}:Q"),
                    tooltip=[x_col, y_field],
                )
        if 'chart' in locals() and chart is not None:
            st.altair_chart(chart.properties(width=700, height=400), use_container_width=True)

# Scatter tab
with tabs[2]:
    st.header("산점도")
    if len(numeric_cols) < 2:
        st.warning("산점도에는 최소 2개의 숫자형 컬럼이 필요합니다.")
    else:
        x = st.selectbox("X 축 (숫자)", options=numeric_cols, key="scatter_x")
        y = st.selectbox("Y 축 (숫자)", options=[c for c in numeric_cols if c != x], key="scatter_y")
        color = None
        if categorical_cols:
            color = st.selectbox("색상 그룹(선택)", options=[None] + categorical_cols, key="scatter_color")
        point_size = st.slider("포인트 크기", 10, 200, 60, key="scatter_size")
        enc = {
            "x": alt.X(f"{x}:Q"),
            "y": alt.Y(f"{y}:Q"),
            "tooltip": [x, y],
        }
        if color:
            enc["color"] = alt.Color(f"{color}:N")
            enc["tooltip"].append(color)
        chart = alt.Chart(df).mark_circle(size=point_size, opacity=0.7).encode(**enc).interactive()
        st.altair_chart(chart.properties(width=700, height=500), use_container_width=True)

# Boxplot tab
with tabs[3]:
    st.header("상자그림(Boxplot)")
    if not numeric_cols:
        st.warning("숫자형 컬럼이 없습니다.")
    else:
        val = st.selectbox("값(숫자) 선택", options=numeric_cols, key="box_val")
        group = None
        if categorical_cols:
            group = st.selectbox("그룹(선택)", options=[None] + categorical_cols, key="box_group")
        if group:
            chart = alt.Chart(df).mark_boxplot().encode(x=alt.X(f"{group}:N"), y=alt.Y(f"{val}:Q"))
        else:
            # single column boxplot
            chart = alt.Chart(df).mark_boxplot().encode(y=alt.Y(f"{val}:Q"))
        st.altair_chart(chart.properties(width=700, height=400), use_container_width=True)

st.markdown("---")
st.caption("업로드된 CSV의 컬럼을 기반으로 각 탭에서 자동으로 변수 선택 UI가 나타나고, 선택 즉시 그래프가 갱신됩니다.")


