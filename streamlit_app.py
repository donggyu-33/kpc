import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
import pydeck as pdk
from datetime import datetime

st.set_page_config(page_title="Streamlit 요소 예시", layout="wide")

st.title("🎈 Streamlit 페이지 요소 예시 [1]")

st.header("기본 텍스트와 마크다운 [2]")
st.markdown(
    "이 영역은 일반 텍스트, **강조**, 링크 같은 마크다운을 보여줍니다.\n\n" 
    "다양한 컨텐츠를 한 페이지에 배치하는 예시입니다."
)

st.subheader("데이터표와 차트")
df = pd.DataFrame({
    "날짜": pd.date_range(start="2025-01-01", periods=20, freq="D"),
    "값": (np.random.randn(20).cumsum() + 50).round(2),
})
df_display = df.copy()
df_display.index = df_display["날짜"]
st.dataframe(df_display[["값"]], use_container_width=True)  # [3]

st.line_chart(df.set_index("날짜")["값"]).caption("간단한 라인 차트 예시")  # [4]

chart = alt.Chart(df).mark_area(opacity=0.3).encode(
    x="날짜:T",
    y="값:Q",
)
st.altair_chart(chart, use_container_width=True)  # [5]

st.subheader("지도(위치) 예시")
map_df = pd.DataFrame(
    np.random.randn(100, 2) / [50, 50] + [37.56, 126.97], columns=["lat", "lon"]
)
st.map(map_df)  # [6]

st.subheader("이미지 생성 및 표시")
img = np.zeros((120, 240, 3), dtype=np.uint8)
img[..., 0] = np.linspace(0, 255, img.shape[1], dtype=np.uint8)
img[..., 1] = 120
st.image(img, caption="프로그램으로 생성한 예시 이미지")  # [7]

st.subheader("사용자 입력 위젯")
col1, col2, col3 = st.columns(3)
with col1:
    name = st.text_input("이름 입력", placeholder="홍길동")  # [8]
    agree = st.checkbox("약관에 동의합니다")  # [9]
with col2:
    option = st.selectbox("옵션 선택", ["옵션 A", "옵션 B", "옵션 C"])  # [10]
    n = st.slider("수량", 0, 100, 10)  # [11]
with col3:
    date = st.date_input("날짜 선택", datetime.today())  # [12]
    upload = st.file_uploader("파일 업로드")  # [13]

st.subheader("대시보드/레이아웃 및 상태 표시")
metric_col1, metric_col2, metric_col3 = st.columns(3)
metric_col1.metric("매출", "$12.4k", "+5%")  # [14]
metric_col2.metric("활성 사용자", "1,024")  # [15]
metric_col3.metric("에러율", "0.3%", "-0.02%")  # [16]

with st.expander("추가 옵션 (토글 가능한 섹션)"):
    st.write("여기는 확장 가능한 영역입니다.")  # [17]

with st.form("입력폼 예시"):
    submitted_text = st.text_area("설명 입력", "간단한 설명을 입력하세요...")  # [18]
    submitted = st.form_submit_button("제출")
    if submitted:
        st.success("폼이 제출되었습니다.")

st.subheader("상호작용 예시: 버튼, 진행바, 스피너")
if st.button("작업 시작"):
    with st.spinner("처리 중..."):
        for i in range(100):
            st.progress(i + 1)
    st.success("완료!")  # [19]

st.subheader("코드 / JSON / 다운로드")
st.code("print('Hello Streamlit')", language="python")  # [20]
st.json({"이름": name or "(미입력)", "옵션": option})  # [21]

csv = df.to_csv(index=False).encode("utf-8")
st.download_button("CSV 다운로드", csv, file_name="sample.csv", mime="text/csv")  # [22]

st.markdown("---")
st.header("각주 (Footnotes)")
st.markdown(
    """
- [1] 페이지의 제목 요소 예시입니다 (큰 제목).
- [2] 마크다운/텍스트 영역 — 설명이나 문서화에 사용합니다.
- [3] `st.dataframe`은 상호작용 가능한 표를 표시합니다.
- [4] `st.line_chart`는 빠른 시계열 시각화에 적합합니다.
- [5] `altair` 차트는 복잡한 시각화 제어가 가능합니다.
- [6] `st.map`은 위도/경도 포인트를 빠르게 그립니다.
- [7] 이미지는 배열이나 URL로 표시할 수 있습니다.
- [8] `st.text_input`은 단일 줄 텍스트 입력입니다.
- [9] `st.checkbox`는 불리언 토글을 제공합니다.
- [10] `st.selectbox`는 단일 선택 드롭다운입니다.
- [11] `st.slider`는 범위/숫자 입력을 직관적으로 제공합니다.
- [12] `st.date_input`으로 날짜를 선택할 수 있습니다.
- [13] `st.file_uploader`로 파일을 받아 처리할 수 있습니다.
- [14-16] `st.metric`은 KPI 같은 요약숫자 표시용입니다.
- [17] `st.expander`로 보조 정보를 숨기거나 표시합니다.
- [18] `st.form`은 여러 입력을 묶어 일괄 제출할 때 사용합니다.
- [19] 버튼/스피너/진행바 조합으로 작업 피드백을 줄 수 있습니다.
- [20] `st.code`로 코드 블록을 보여줍니다.
- [21] `st.json`은 JSON 데이터를 보기 좋게 렌더링합니다.
- [22] `st.download_button`으로 생성한 데이터를 다운로드하게 합니다.
"""
)

st.caption("이 예시는 단일 페이지에 배치할 수 있는 대표적 요소들의 모음입니다.")

