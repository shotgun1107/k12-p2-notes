# 골목 관찰 노트

K12 P2 T2 재시험용 `p2-notes` 정적 서비스. 첫 버전은 해가 들기 전 골목에서 만난 세 장면을 기록한다. 페이지 하단에는 콘텐츠 버전을 표시한다.

- `/` 골목 관찰 노트
- `/healthz` JSON으로 준비 상태 응답
- `/version` JSON으로 K12가 주입한 전체 커밋 SHA 응답

개발 VM의 저장소 루트에서 로컬 검사를 실행한다.

```sh
~/.local/bin/k12ctl --repo "$PWD" --check-config "$PWD/k12/check.json" check
```
