# 부산불꽃축제 소비 트렌드 대시보드 + AI 분석 에이전트

## 구성
- `index.html`: GitHub Pages 정적 대시보드
- `data/monthly_metrics.csv`: 2025년 부산 월별 방문자·일반외식업 소비 데이터
- `data/namyangju_visitors.csv`: 남양주시 거주자 부산 방문 참고 데이터
- `agent.py`: OpenAI Responses API를 사용하는 로컬 분석 에이전트 예제
- `API_KEY_SETUP.md`: API 키 설정 안내
- `.github/workflows/deploy-pages.yml`: GitHub Pages 자동 배포 워크플로

## GitHub Pages 배포
1. 저장소의 **Settings → Pages**로 이동합니다.
2. Build and deployment의 Source를 **GitHub Actions**로 설정합니다.
3. `main` 브랜치에 push하면 Pages 워크플로가 실행됩니다.
4. Actions 탭에서 배포 작업이 성공하면 Settings → Pages에 표시된 URL로 접속합니다.

## AI 에이전트 실행
Python 3.10 이상에서:
```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```
API 키를 설정한 뒤:
```powershell
python agent.py
```
API 키 설정 방법은 `API_KEY_SETUP.md`를 확인하세요.

## 분석상 한계
- 축제 개최일은 2025년 11월 15일이며 데이터는 월 단위라 당일/전후 효과를 분리할 수 없습니다.
- 방문자 기간별 합계는 월별 누계(명·월)이며 고유 방문자 수가 아닙니다.
- 계절성, 날씨, 공휴일, 다른 행사 등의 영향을 통제하지 않았으므로 축제의 인과효과를 입증하지 않습니다.
