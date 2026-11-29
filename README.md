# FRAME / NOTES

세로 영상 한 편과 그 영상을 만든 프롬프트를 함께 읽는 한국어 연출 노트다. 장면 목록에서 분야를 고른 뒤 한 컷, A/B, 연결, 편집 비교를 살펴볼 수 있다. 비교 영상의 구간 버튼을 누르면 해당 테이크나 편집본부터 재생한다. 각 페이지에 제출한 프롬프트와 실제 관찰 결과, 사용한 참조 이미지, 세로 MP4 다운로드를 담았다. [공개 사이트](https://elymas.github.io/promptwise-guide/)

## 실행

Node 22.12 이상과 pnpm 9를 사용한다.

```sh
pnpm install --frozen-lockfile
pnpm dev
pnpm build
```

Astro는 `site/`에서 페이지를 만들고 `release-assets/`의 공개 미디어를 포함한다. 배포 단위는 `dist/`이며 GitHub Actions가 main의 변경을 Pages에 게시한다.

## 콘텐츠 갱신

`prompt-collection/publication/frame-notes/`에서 장면과 미디어를 편집한다. 마지막 분석일은 `sourceDate`, 편집을 마친 시각은 시간대가 포함된 `updatedAt`이다. 새 영상은 Tein MCP의 `magi-2`로 생성하고, 제출한 문장과 실제 테이크의 관찰을 기록한다. 릴스용 MP4는 장면별로 받을 수 있다.

수집 프로젝트의 공개본 확정 명령은 최신 점검 보고서의 날짜·해시, 개별 미디어 해시와 필수 항목을 검사한 뒤 이 저장소를 갱신한다. 홈 화면 릴스는 `reels/claire-redesign/pilot-45`의 검증 해시를 확인한 뒤 `release-assets/reels/`로 복사하고, 표지는 ffmpeg로 0.5초 프레임을 추출한다. 공개 데이터와 영상 사본으로 CI가 독립 빌드한다. 로컬 검토는 아래 명령을 쓴다.

```sh
python3 scripts/sync-publication.py --collection ../prompt-collection
pnpm build
```
