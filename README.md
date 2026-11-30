# 부산 축제 외식 소비 분석 AI Agent

2025년 부산광역시 월별 외지인 방문자 수와 일반외식업 소비액을 비교하는 기본형 AI 분석 앱입니다.

## 주요 기능

- 월별 방문자 수와 일반외식업 소비액 시각화
- 2025년 11월과 10월 비교
- 2025년 11월과 1~10월 월평균 비교
- 남양주시 거주자의 부산 방문 추이 참고 분석
- OpenAI API를 활용한 자연어 질의응답

## 실행 방법

Python 3.10 이상을 권장합니다.

```bash
git clone https://github.com/HSC-Class01/KJH_korea-food-trend-agent.git
cd KJH_korea-food-trend-agent
python -m venv .venv
```

가상환경을 활성화한 뒤 패키지를 설치합니다.

```bash
pip install -r requirements.txt
```

OpenAI API를 통한 AI 답변을 사용하려면 환경변수를 설정합니다.

macOS/Linux:
```bash
export OPENAI_API_KEY="발급받은_API_키"
```

Windows PowerShell:
```powershell
$env:OPENAI_API_KEY="발급받은_API_키"
```

앱 실행:

```bash
streamlit run app.py
```

API 키가 없어도 기본 통계와 그래프는 볼 수 있습니다. 자연어 AI 답변에는 OpenAI API 키가 필요하며 API 사용료가 발생할 수 있습니다.

## 데이터 설명

- `data/monthly_metrics.csv`: 부산광역시 2025년 월별 전체 외지인 방문자 수 및 일반외식업 소비액
- `data/namyangju_visitors.csv`: 경기도 남양주시 거주자의 월별 부산 방문자 수와 비율

방문자 수는 제공된 표의 과학적 표기 값을 정수로 옮긴 근사치입니다. 소비액 원자료 단위는 천원이며 앱에서는 억 원으로 환산해 저장했습니다.

## 해석상 한계

- 소비 데이터가 월 단위이므로 2025년 11월 15일 부산불꽃축제 당일 또는 축제 전후 며칠의 소비효과를 분리할 수 없습니다.
- 11월의 변화가 축제 때문에 발생했다고 단정할 수 없습니다. 계절성, 날씨, 공휴일 등 다른 요인이 영향을 미쳤을 수 있습니다.
- 남양주시 거주자 데이터는 특정 거주지역의 사례로, 전체 외지인 방문객을 대표하지 않습니다.
- 현재 구현은 기술통계와 자연어 해석을 제공하며, 축제의 인과효과를 추정하는 모델은 아닙니다.
