# OpenAI API 키 설정 안내

1. https://platform.openai.com/api-keys 에서 Secret API key를 생성합니다.
2. Windows PowerShell에서 프로젝트 폴더를 열고 아래 명령을 실행합니다.

```powershell
$env:OPENAI_API_KEY="여기에_발급받은_API_키"
```

선택적으로 모델을 지정할 수 있습니다.

```powershell
$env:OPENAI_MODEL="gpt-5.5"
```

그 다음 아래 명령을 실행합니다.

```powershell
pip install -r requirements.txt
python agent.py
```

위 환경변수는 현재 PowerShell 세션에만 적용됩니다. 새 터미널을 열면 다시 입력해야 합니다.

**보안:** API 키를 Python 코드, HTML, README, GitHub에 직접 붙여넣지 마세요. GitHub에 노출했다면 해당 키를 즉시 폐기하고 새 키를 발급해야 합니다. GitHub Pages는 정적 사이트이므로 브라우저에 키를 넣으면 방문자에게 노출됩니다. 이 예제의 AI 에이전트는 로컬 Python에서 실행합니다. API 사용량에 따른 별도 비용이 발생할 수 있습니다.

공식 안내: https://developers.openai.com/api/docs/quickstart
