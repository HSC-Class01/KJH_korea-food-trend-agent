from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(
    page_title="부산불꽃축제 소비 트렌드 대시보드",
    page_icon="🎆",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    [data-testid="stMetric"] {
        background: #f3f7fb;
        border: 1px solid #e2eaf2;
        padding: 16px 18px;
        border-radius: 12px;
    }
    [data-testid="stMetricLabel"] {color: #526579;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    monthly = pd.read_csv(DATA_DIR / "monthly_metrics.csv", parse_dates=["month"])
    namyangju = pd.read_csv(DATA_DIR / "namyangju_visitors.csv", parse_dates=["month"])
    return monthly.sort_values("month"), namyangju.sort_values("month")


def pct_change(current, previous):
    if previous == 0:
        return None
    return (current - previous) / previous * 100


def pct_text(value):
    return "계산 불가" if value is None else f"{value:+.1f}%"


monthly, namyangju = load_data()
monthly["month_label"] = monthly["month"].dt.strftime("%m월")
monthly["visitors_million"] = monthly["visitors"] / 1_000_000

october = monthly.loc[monthly["month"].dt.month == 10].iloc[0]
november = monthly.loc[monthly["month"].dt.month == 11].iloc[0]
jan_oct = monthly[monthly["month"].dt.month <= 10]

visitor_change = pct_change(november["visitors"], october["visitors"])
spending_change = pct_change(
    november["restaurant_spending_100m"], october["restaurant_spending_100m"]
)
visitor_vs_average = pct_change(november["visitors"], jan_oct["visitors"].mean())
spending_vs_average = pct_change(
    november["restaurant_spending_100m"],
    jan_oct["restaurant_spending_100m"].mean(),
)

st.title("🎆 부산불꽃축제 소비 트렌드 대시보드")
st.caption("2025년 부산광역시 월별 외지인 방문자 수와 일반외식업 소비액")
st.info(
    "분석 기준: 2025년 11월 부산불꽃축제 개최월(11월 15일). "
    "월별 자료이므로 축제 당일이나 전후 며칠의 효과를 따로 분리할 수 없습니다."
)

st.subheader("핵심 지표 | 2025년 11월")
k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "11월 외지인 방문자",
    f"{november['visitors'] / 1_000_000:.2f}백만 명",
    f"{pct_text(visitor_change)} vs 10월",
)
k2.metric(
    "11월 일반외식업 소비",
    f"{november['restaurant_spending_100m']:,.0f}억 원",
    f"{pct_text(spending_change)} vs 10월",
)
k3.metric(
    "방문자 수",
    pct_text(visitor_vs_average),
    "1~10월 월평균 대비",
)
k4.metric(
    "외식 소비액",
    pct_text(spending_vs_average),
    "1~10월 월평균 대비",
)

st.divider()
st.subheader("월별 추이")
left, right = st.columns(2)
with left:
    st.markdown("**부산 외지인 방문자 수**")
    st.line_chart(
        monthly.set_index("month_label")[["visitors_million"]],
        height=320,
    )
    st.caption("단위: 백만 명")
with right:
    st.markdown("**일반외식업 소비액**")
    st.line_chart(
        monthly.set_index("month_label")[["restaurant_spending_100m"]],
        height=320,
    )
    st.caption("단위: 억 원")

st.divider()
st.subheader("10월과 11월 비교")
compare = pd.DataFrame(
    {
        "월": ["10월", "11월"],
        "외지인 방문자 수(백만 명)": [
            october["visitors"] / 1_000_000,
            november["visitors"] / 1_000_000,
        ],
        "일반외식업 소비액(억 원)": [
            october["restaurant_spending_100m"],
            november["restaurant_spending_100m"],
        ],
    }
).set_index("월")
c1, c2 = st.columns(2)
with c1:
    st.markdown("**방문자 수 비교**")
    st.bar_chart(compare[["외지인 방문자 수(백만 명)"]], height=260)
with c2:
    st.markdown("**외식 소비액 비교**")
    st.bar_chart(compare[["일반외식업 소비액(억 원)"]], height=260)

st.subheader("데이터에서 확인되는 점")
insight1, insight2 = st.columns(2)
with insight1:
    st.markdown("**방문자 수**")
    st.write(
        f"11월 방문자 수는 10월보다 {abs(visitor_change):.1f}% "
        f"감소했습니다. 다만 1~10월 월평균과 비교하면 "
        f"{pct_text(visitor_vs_average)}입니다."
    )
with insight2:
    st.markdown("**외식 소비액**")
    st.write(
        f"11월 외식 소비액은 10월보다 {abs(spending_change):.1f}% "
        f"감소했습니다. 1~10월 월평균과 비교하면 "
        f"{pct_text(spending_vs_average)}입니다."
    )

st.caption(
    "해석 유의: 11월의 변화가 부산불꽃축제 때문에 발생했다고 단정할 수 없습니다. "
    "계절성, 날씨, 공휴일 및 다른 행사 등의 영향이 분리되지 않았습니다."
)

with st.expander("월별 데이터 표"):
    display_monthly = monthly[
        ["month_label", "visitors", "restaurant_spending_100m"]
    ].rename(
        columns={
            "month_label": "월",
            "visitors": "외지인 방문자 수(명)",
            "restaurant_spending_100m": "일반외식업 소비액(억 원)",
        }
    )
    st.dataframe(display_monthly, use_container_width=True, hide_index=True)

with st.expander("남양주시 거주자 부산 방문 추이"):
    st.caption(
        "특정 거주지역의 참고 데이터입니다. 전체 외지인 방문객을 대표하지 않으며, "
        "비율 값은 별도 분석에 사용하지 않습니다."
    )
    ny = namyangju.copy()
    ny["month_label"] = ny["month"].dt.strftime("%m월")
    st.line_chart(ny.set_index("month_label")[["visitors"]], height=280)
    st.caption("단위: 명")
    st.dataframe(
        ny[["month_label", "residence", "visit_destination", "visitors"]].rename(
            columns={
                "month_label": "월",
                "residence": "거주지",
                "visit_destination": "방문지",
                "visitors": "방문자 수(명)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

st.divider()
st.caption(
    "자료: 사용자가 제공한 2025년 월별 방문 추이 및 업종별 소비액 데이터. "
    "방문자 수는 원자료의 과학적 표기 값을 옮긴 근사치이며, "
    "본 대시보드는 월별 기술통계 비교로 축제의 인과효과를 입증하지 않습니다."
)
