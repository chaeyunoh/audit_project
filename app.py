"""AI Audit Industry Scanner — 진입점.

목적: 감사인이 처음 맡은 회사의 산업 특성을 공시로 확인하고, 위험신호와 확인 질문으로 이어 간다.
  기업 분석이 중심 화면이고, 산업 깊이 보기·목록은 참고용이다.

실행: streamlit run app.py
"""
from __future__ import annotations

import os
import sys

if __name__ == "__main__":
    # 'python app.py'(VS Code ▶ 실행 등)로 켜면 Streamlit 런타임이 없어 페이지가 동작하지 않는다
    # → 'streamlit run app.py'를 대신 실행한다. streamlit run 안에서는 그대로 통과.
    # 이때 프로젝트 가상환경(.venv)이 있으면 그 파이썬을 쓴다: VS Code가 시스템 파이썬을 고른 경우
    # 프로젝트 패키지(python-dotenv 등)가 없어 'No module named ...'로 멈추던 문제를 막는다.
    from pathlib import Path
    try:
        from streamlit.runtime import exists as _runtime_exists
    except ImportError:          # 이 파이썬에 streamlit 자체가 없음 → 런타임 밖으로 본다
        def _runtime_exists() -> bool:
            return False
    if not _runtime_exists():
        import subprocess
        venv = Path(__file__).resolve().parent / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        python = str(venv) if venv.exists() else sys.executable
        try:
            sys.exit(subprocess.call([python, "-m", "streamlit", "run", __file__, *sys.argv[1:]]))
        except KeyboardInterrupt:  # Ctrl+C로 끌 때 긴 오류 메시지 대신 조용히 종료
            sys.exit(0)

import streamlit as st

try:
    from dotenv import load_dotenv
except ImportError:
    # 시스템 파이썬처럼 python-dotenv가 없는 환경에서 'streamlit run app.py'로 직접 실행한 경우:
    # 라이브러리 없이 같은 폴더의 .env에서 KEY=VALUE 줄만 읽는다 (이미 있는 환경변수는 덮어쓰지 않음)
    def load_dotenv(*_a, override: bool = False, **_k) -> bool:
        from pathlib import Path
        env = Path(__file__).resolve().parent / ".env"
        if not env.exists():
            return False
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and (override or k not in os.environ):
                os.environ[k] = v
        return True

import ui

# DART_API_KEY를 읽는 곳 (먼저 찾은 값을 쓴다)
#  1) 이미 설정된 환경변수   2) 로컬의 .env 파일   3) 웹 배포(Streamlit Community Cloud)의 Secrets 설정
load_dotenv(override=False)
if not os.getenv("DART_API_KEY"):
    try:
        if "DART_API_KEY" in st.secrets:
            os.environ["DART_API_KEY"] = str(st.secrets["DART_API_KEY"])
    except Exception:  # 로컬에는 secrets.toml이 없어 st.secrets 접근 자체가 실패할 수 있다 — 무시
        pass

st.set_page_config(page_title="AI Audit Industry Scanner", page_icon="🔎", layout="wide")
ui.inject_css()

page = st.navigation(
    {
        "기업 분석": [
            st.Page("app_pages/company.py", title="기업 분석", icon=":material/domain:", default=True,
                    help="회사 공시로 산업 특성을 확인하고 Risk Map·확인 질문·재무 신호·중요성·특수관계자 교차점검을 봅니다."),
        ],
        "참고 · 산업 이해": [
            st.Page("app_pages/industry.py", title="산업 깊이 보기", icon=":material/account_tree:",
                    help="한 산업의 사업 구조, 가치사슬별 특성, 계정·주장 지도, 재무 지표. 기업 분석 결과에서 바로 넘어올 수 있습니다."),
            st.Page("app_pages/overview.py", title="산업 목록", icon=":material/apps:",
                    help="지식베이스에 있는 산업을 카드로 훑어봅니다."),
        ],
        # 보류: 본부별 산업(app_pages/divisions.py), 산업 비교(app_pages/compare.py) — 본부 구분은 작성자 추정이 섞여 있어 숨김
    },
    position="top",
)

st.title(page.title, icon=page.icon, anchor=False)
page.run()
