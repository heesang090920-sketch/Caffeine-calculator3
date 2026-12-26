# 청소년 카페인·수면 계산기

## GitHub 업로드
`caffeine_app.py`, `requirements.txt`, `README.md`를 GitHub 저장소에 업로드합니다.

## Streamlit Community Cloud 배포
1. https://share.streamlit.io/ 에 접속해 GitHub로 로그인합니다.
2. Create app을 누릅니다.
3. 저장소와 `main` 브랜치를 선택합니다.
4. Main file path에 `caffeine_app.py`를 입력합니다.
5. Deploy를 누릅니다.

## 로컬 실행
```bash
python -m pip install -r requirements.txt
streamlit run caffeine_app.py
```

화면 상단에 네 가지 핵심 기능을 아이콘 카드로 표시합니다. 취침까지 남은 시간과 모든 표시 시각은 `Asia/Seoul` 시간대(한국 표준시)를 기준으로 계산합니다.
