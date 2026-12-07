import csv
import os
from pathlib import Path
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "data" / "monthly_metrics.csv"
MODEL = os.getenv("OPENAI_MODEL", "gpt-5.5")

def main():
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY 환경변수가 없습니다. API_KEY_SETUP.md를 확인하세요.")
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    dataset = "\\n".join(
        f"{r['month']}: 외지인 방문자 {int(r['visitors']):,}명, 일반외식업 소비액 {int(r['restaurant_spending_100m']):,}억 원"
        for r in rows
    )
    question = input("데이터에 대해 질문하세요: ").strip()
    if not question:
        raise SystemExit("질문이 비어 있습니다.")
    client = OpenAI()
    response = client.responses.create(
        model=MODEL,
        instructions=("너는 공공데이터 분석 보조 에이전트다. 제공된 데이터만 근거로 한국어로 답한다. "
        "상관관계를 인과관계로 표현하지 않는다. 기간별 방문자 수 합계는 고유 방문자 수가 아니라 "
        "월별 누계임을 명시한다. 데이터에 없는 사실은 추정하지 않는다."),
        input=f"부산광역시 2025년 월별 데이터:\\n{dataset}\\n\\n질문: {question}",
    )
    print("\\n" + response.output_text)

if __name__ == "__main__":
    main()
