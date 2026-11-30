import os
from pathlib import Path

import pandas as pd
import streamlit as st

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(page_title="부산 축제 외식 소비 분석 Agent", page_icon="🎆", layout="wide")


@st.cache_data
def load_data():
    monthly = pd.read_csv(DATA_DIR / "monthly_metrics.csv", parse_dates=["month"])
    namyangju = pd.read_csv(DATA_DIR / "namyangju_visitors.csv", parse_dates=["month"])
    return monthly, namyangju


def pct_change(current, previous):
    if previous == 0:
        return None
    return (current - previous) / previous * 100


def build_analysis(monthly):
    df = monthly.sort_values("month").copy()
    df["month_label"] = df["month"].dt.strftime("%Y-%m")
    df["visitor_million"] = df["visitors"] / 1_000_000

    october = df.loc[df["month"].dt.month == 10].iloc[0]
    november = df.loc[df["month"].dt.month == 11].iloc[0]
    jan_oct = df[df["month"].dt.month <= 10]

    result = {
        "oct_visitors": float(october["visitors"]),
        "nov_visitors": float(november["visitors"]),
        "visitor_mom": pct_change(float(november["visitors"]), float(october["visitors"])),
        "avg_visitors_jan_oct": float(jan_oct["visitors"].mean()),
        "visitor_vs_avg": pct_change(float(november["visitors"]), float(jan_oct["visitors"].mean())),
        "oct_spending": float(october["restaurant_spending_100m"]),
        "nov_spending": float(november["restaurant_spending_100m"]),
        "spending_mom": pct_change(float(november["restaurant_spending_100m"]), float(october["restaurant_spending_100m"])),
        "avg_spending_jan_oct": float(jan_oct["restaurant_spending_100m"].mean()),
        "spending_vs_avg": pct_change(float(november["restaurant_spending_100m"]), float(jan_oct["restaurant_spending_100m"].mean())),
    }
    return df, result


def format_pct(value):
    return "계산 불가" if value is None else f"{value:+.1f}%"


def make_context(df, metrics, namyangju):
    table = df[["month_label", "visitors", "restaurant_spending_100m"]].to_string(index=False)
    return f"""
분석 주제: 2025년 부산불꽃축제 개최월(11월)의 부산광역시 전체 방문 및 일반외식업 소비 추이.
데이터:
{table}

핵심 계산 결과:
- 10월 방문자 수: {metrics['oct_visitors']:,.0f}명
- 11월 방문자 수: {metrics['nov_visitors']:,.0f}명
- 방문자 수 10월 대비 변화율: {format_pct(metrics['visitor_mom'])}
- 1~10월 월평균 방문자 수 대비 11월: {format_pct(metrics['visitor_vs_avg'])}
- 10월 일반외식업 소비액: {metrics['oct_spending']:,.0f}억 원
- 11월 일반외식업 소비액: {metrics['nov_spending']:,.0f}억 원
- 외식 소비액 10월 대비 변화율: {format_pct(metrics['spending_mom'])}
- 1~10월 월평균 외식 소비액 대비 11월: {format_pct(metrics['spending_vs_avg'])}

남양주시 거주자 부산 방문 데이터:
{namyangju[['month', 'visitors', 'share_percent']].to_string(index=False)}

해석상 주의:
- 방문자 수는 원자료의 과학적 표기(예: 1.42E+07)를 정수로 옮긴 값으로 유효숫자가 제한된 근사치일 수 있다.
- 외식 소비액은 원자료 단위 천원을 억 원으로 환산한 값이다.
- 소비 자료는 월 단위이므로 축제 당일 또는 축제 전후 며칠의 소비효과를 분리할 수 없다.
- 11월 변화가 축제 때문에 발생했다고 인과적으로 단정하지 않는다. 계절성, 날씨, 공휴일 등 다른 요인이 있을 수 있다.
- 남양주시 거주자 자료는 특정 거주지역의 사례이며 전체 외지인 방문객을 대표하지 않는다.
"""


def ask_openai(question, context):
    api_key = os.getenv("OPENAI_API_KEY", "")
    try:
        api_key = st.secrets.get("OPENAI_API_KEY", api_key)
    except Exception:
        pass
    if not api_key:
        return None, "OPENAI_API_KEY가 설정되지 않았습니다. 통계 요약과 그래프는 사용할 수 있지만 자연어 AI 답변에는 API 키가 필요합니다."
    if OpenAI is None:
        return None, "openai 패키지가 설치되지 않았습니다. requirements.txt의 패키지를 설치하세요."

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    response = client.responses.create(
        model=model,
        instructions=(
            "너는 공공데이터 분석 보조 AI다. 반드시 제공된 데이터와 계산 결과에 근거해 한국어로 답하라. "
            "데이터에 없는 사실을 만들지 말고, 월별 동향과 인과관계를 구분하라. "
            "축제의 인과효과를 입증할 수 없으면 명시하라. 계산이 필요하면 제공된 값으로 검산하고 단위를 표시하라."
        ),
        input=f"[분석 데이터 및 유의사항]\n{context}\n\n[사용자 질문]\n{question}",
    )
    return response.output_text, None


st.title("🎆 부산 축제 외식 소비 분석 AI Agent")
st.caption("2025년 부산광역시 월별 외지인 방문자 수와 일반외식업 소비액을 분석합니다.")

monthly, namyangju = load_data()
df, metrics = build_analysis(monthly)
context = make_context(df, metrics, namyangju)

st.info("분석 기준: 2025년 11월 부산불꽃축제 개최월. 월별 데이터이므로 축제 당일의 효과를 분리하거나 축제의 인과효과를 입증할 수는 없습니다.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("11월 방문자 수", f"{metrics['nov_visitors'] / 1_000_000:.2f}백만 명", format_pct(metrics["visitor_mom"]) + " vs 10월")
c2.metric("11월 외식 소비액", f"{metrics['nov_spending']:,.0f}억 원", format_pct(metrics["spending_mom"]) + " vs 10월")
c3.metric("방문자 수", format_pct(metrics["visitor_vs_avg"]), "1~10월 평균 대비")
c4.metric("외식 소비액", format_pct(metrics["spending_vs_avg"]), "1~10월 평균 대비")

st.subheader("월별 추이")
left, right = st.columns(2)
with left:
    st.markdown("**부산 외지인 방문자 수**")
    st.line_chart(df.set_index("month_label")["visitor_million"], y_label="백만 명")
with right:
    st.markdown("**일반외식업 소비액**")
    st.line_chart(df.set_index("month_label")["restaurant_spending_100m"], y_label="억 원")

st.subheader("월별 원자료 및 계산 기준")
display_df = df[["month_label", "visitors", "restaurant_spending_100m"]].rename(
    columns={"month_label": "기준년월", "visitors": "방문자 수(명)", "restaurant_spending_100m": "일반외식업 소비액(억 원)"}
)
st.dataframe(display_df, use_container_width=True, hide_index=True)

with st.expander("남양주시 거주자 방문 추이"):
    st.caption("특정 거주지역의 참고 데이터이며 전체 외지인 방문객의 대표값으로 해석하면 안 됩니다.")
    st.line_chart(namyangju.set_index("month")["visitors"], y_label="명")
    st.dataframe(namyangju, use_container_width=True, hide_index=True)

st.subheader("AI에게 질문하기")
st.write("예: 11월 방문자 수와 외식 소비액을 비교해줘 / 축제 개최월의 분석 한계를 설명해줘")
question = st.text_area("분석할 내용을 질문하세요.", placeholder="부산불꽃축제 개최월의 방문객과 외식 소비 변화는 어떤 관계가 있어?")
if st.button("AI 분석 실행", type="primary", disabled=not question.strip()):
    with st.spinner("데이터를 바탕으로 분석 중입니다..."):
        answer, error = ask_openai(question, context)
    if error:
        st.warning(error)
        st.markdown("**기본 통계 결과**")
        st.write(
            f"11월 방문자 수는 10월 대비 {format_pct(metrics['visitor_mom'])}, "
            f"1~10월 평균 대비 {format_pct(metrics['visitor_vs_avg'])}입니다. "
            f"11월 일반외식업 소비액은 10월 대비 {format_pct(metrics['spending_mom'])}, "
            f"1~10월 평균 대비 {format_pct(metrics['spending_vs_avg'])}입니다."
        )
    else:
        st.markdown(answer)

st.divider()
st.caption("데이터 출처: 사용자가 제공한 2025년 월별 방문 추이 및 업종별 소비액 자료. 본 앱은 축제의 인과효과를 추정하는 연구 설계가 아닙니다.")
