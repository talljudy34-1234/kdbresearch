# KDB Research & Study — 사용 및 무료 배포 가이드

## 1. 바로 사용
`site/index.html`을 Chrome 또는 Edge로 열면 스터디 계획, 학습 노트, 기사 직접 등록, 스크랩, 메모, 백업 기능을 사용할 수 있습니다. 같은 파일 위치와 브라우저 프로필을 유지하세요. 파일 URL의 localStorage 동작은 브라우저별로 다를 수 있으므로 처음에 간단한 메모 입력 후 새로고침해 확인하세요. 데이터 수집은 파일을 여는 것만으로 작동하지 않습니다.

## 2. 다음 달 계획 추가
스터디 일정 / 노트 → 월간 계획 붙여넣기 → 화면에 있는 ChatGPT 요청용 프롬프트를 복사하여 ChatGPT에 입력 → 받은 JSON을 붙여넣고 계획 반영. 동일 날짜·URL 또는 제목의 자료는 중복 등록하지 않습니다. 기존 노트는 덮어쓰지 않습니다. 2027년 1월 이후도 월 이동으로 접근 가능합니다. 예시 형식은 `example_plan.json` 참고(예시이므로 실제 일정이 아닙니다).

## 3. PC를 꺼도 자동 수집되게 배포 (GitHub 무료 공개 저장소)
1. https://github.com/signup 에서 계정을 만들고, https://github.com/new 에서 `kdb-research` 이름의 **Public** 저장소를 생성합니다. 초기 README, .gitignore, license 자동 추가는 선택하지 않습니다.
2. 압축 파일을 풀어 `KDB_Research` 폴더를 엽니다. Windows에서 Git이 없다면 https://git-scm.com/download/win 에서 Git을 설치합니다. 해당 폴더에서 Git Bash를 열고 아래 명령을 실행합니다. YOUR-ID는 본인의 GitHub 사용자명으로 바꿉니다. 인증 요청 시 GitHub 계정으로 로그인합니다.

```bash
git init -b main
git add .
git commit -m "Initial KDB research site"
git remote add origin https://github.com/YOUR-ID/kdb-research.git
git push -u origin main
```

Git이 처음이라 commit에 실패하면 `git config user.name "YOUR-ID"` 및 `git config user.email "YOUR-GITHUB-EMAIL"`을 먼저 실행합니다. GitHub Desktop으로 같은 폴더를 로컬 저장소로 만든 다음 Publish repository로 공개 업로드해도 됩니다. `.github/workflows/update.yml` 폴더도 반드시 포함되어야 합니다.

3. 저장소의 **Settings → Pages → Build and deployment → Source → GitHub Actions** 선택. Settings → Actions → General에서 Actions가 허용되어 있는지 확인합니다. 워크플로의 저장소 쓰기 권한이 조직 정책으로 제한되면 허용 가능한 개인 저장소에서 진행합니다.
4. **Actions → KDB research update and publish → Run workflow → Run workflow** 클릭. 실행 상태에서 collect와 deploy가 정상 완료됐는지 확인합니다. Settings → Pages에 표시되는 실제 주소를 엽니다. 첫 실행이 Pages 설정 전에 실패했더라도 설정 후 수동 재실행하면 됩니다.
5. 사이트 주소를 즐겨찾기에 등록합니다. 이후 3시간마다 GitHub Actions가 실행되도록 설정되어 있습니다. 한국시간 00:07, 03:07, 06:07, 09:07, 12:07, 15:07, 18:07, 21:07. 서버 혼잡에 따른 지연/누락이 가능하며 수동 Run workflow도 가능합니다. 공개 저장소에서 60일간 활동이 없으면 예약 실행이 비활성화될 수 있습니다.
6. 로컬 파일에서 작성한 기록이 있다면 설정에서 백업 JSON을 저장하고, 새 웹사이트의 설정에서 **백업 복원**을 실행하세요. 배포 주소와 로컬 파일은 저장 공간이 다릅니다.

공식 안내: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## 4. 데이터 설명 및 한계
- 뉴스: Google News RSS에서 산업은행, 정책금융, 은행·자본시장, 주요 산업 등 10개 주제를 검색. 링크는 Google News의 기사 연결 주소입니다. 제목/언론사/발행일만 저장하고 기사 본문이나 AI 요약은 수집하지 않습니다. 키워드 검색이므로 모든 기사의 중요성·정확성·관련성을 보장하지 않습니다. 동일 RSS ID 중복 제거, 최대 180일/18,000건 유지. 개인 메모/읽음/스크랩을 한 기사 자체는 브라우저에서 별도 보관됩니다.
- 시세: Yahoo Finance의 비공식 yfinance 라이브러리에서 최근 1년 일봉 종가를 수집. 25개 종목·지수·선물·ETF. ETF는 산업의 주가 흐름에 대한 대리 지표이며 열연코일·철광석 등 현물의 직접 가격이 아닙니다. 미국 국채 10년물 수익률 변화는 현재 화면에서 상대 퍼센트로 표시됩니다. 선물 가격은 롤오버의 영향을 받습니다. 실시간 호가가 아닙니다.
- 데이터 출처 실패 시 마지막으로 성공한 값을 유지하고 기준일 및 오류 건수를 표시합니다. 데이터가 없으면 — 로 표시됩니다. 초기 배포 파일에는 가상의 차트 값이나 뉴스가 없습니다. 외부 연결은 제작 환경에서 제한되어 실제 최초 수집/배포를 검증하지 못했습니다. Yahoo Finance/Google News 사용 조건 및 무료 이용 가능 범위는 변경될 수 있습니다. 공개 재배포 전에 각 데이터 공급자 조건을 확인하세요. 공개 게시가 적합하지 않으면 아래 로컬 방법을 사용하세요.
- 공개 저장소에는 뉴스/시세 데이터와 코드만 올라갑니다. 개인 학습 기록 및 기사 메모는 localStorage에 저장되며 GitHub로 전송하지 않습니다. 같은 브라우저/주소에서 유지되며 자동 클라우드 동기화는 없습니다. 브라우저 기록 삭제/기기 변경 전 반드시 백업하세요. 백업 병합 시 기존에 비어 있지 않은 기록을 우선합니다. 이전 버전 백업도 병합 가능하나 새 계획과 옛 계획이 함께 나타날 수 있습니다.
- 12월 학습은 12/2~12/31 평일, 성탄절 제외 21편. 최신 자본시장·은행 보고서 중심, 일부 10월/연초 자료도 포함. 자료 링크는 발간기관 또는 KDI 경제정보센터입니다. 날짜는 확인 가능한 발간/등록일입니다.

## 5. GitHub 없이 내 PC에서만 데이터 수집
Python 3.11 이상 설치 후 압축을 푼 폴더에서:

```bash
python -m pip install -r requirements.txt
python collect.py
python -m http.server 8000 --directory site
```

브라우저에서 http://localhost:8000/ 접속. 다시 `python collect.py` 실행하면 데이터가 갱신됩니다. Windows 작업 스케줄러에서 3시간마다 실행하도록 설정할 수 있지만 PC가 켜져 있어야 합니다. GitHub Actions 방식은 PC가 꺼져 있어도 실행됩니다.
