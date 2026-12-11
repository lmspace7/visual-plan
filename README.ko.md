# visual-plan

[English](README.md)

기획서·설계서·계획·결과 보고를 글 대신 눈으로 보는 HTML 페이지(실제 화면 전·후, 도식, 숫자 막대, 결정 카드, 고르기 카드)로 만들어 링크로 건네는 스킬입니다. 읽는 사람은 페이지에서 체크하고 「결과 복사」 단추로 대화창에 붙여 넣습니다.

Builder.io 의 `visual-plan` 스킬과는 다른 프로젝트입니다(아래 출처). 생각만 참고했습니다.

페이지 만드는 부분은 같고 마지막 「공유」 단계만 환경에 따라 고릅니다.

1. 테일스케일 https 링크(테일스케일이 있을 때)
2. 대화 도구의 페이지 보기 기능(아티팩트)
3. html 파일 한 장

## 쓰는 법

**클로드 코드**: `skills/visual-plan` 폴더를 `~/.claude/skills/visual-plan`(또는 프로젝트의 `.claude/skills/`)에 복사하거나 링크합니다. 「그림계획」「기획서」「설계서」「구조안」「테일스케일로 줘」「링크로 줘」「페이지로 줘」 같은 말로 부르면 됩니다.

**claude.ai·스킬 올리기가 되는 앱**: `tools/pack.sh` 를 돌린 뒤 `dist/visual-plan.zip` 을 올립니다(zip 맨 위가 `visual-plan/` 폴더여야 해서 그렇게 만듭니다). 스크립트를 쓰려면 코드 실행이 켜져 있어야 합니다. 고칠 때마다 다시 올려야 합니다(자동으로 따라가지 않음).

**틀만 쓰기**: `skills/visual-plan/template/page.html` 을 복사해 블록을 채웁니다. 순수 HTML·CSS 이고 「결과 복사」 단추가 들어 있습니다.

## 들어 있는 것

```
skills/visual-plan/        스킬 본체(폴더 이름 = 스킬 이름 = zip 맨 위)
  SKILL.md                 언제·원칙·블록·순서·공유 방식 고르기(영어 하나만 두어 갈라지지 않게 함)
  template/page.html       복사 단추가 든 페이지 틀
  references/share.md      공유 3가지 상세
  references/diagram.md    도식 스킬이 있을 때·없을 때
  scripts/share-https      폴더를 테일스케일 https 주소로 공유(파이썬 표준 라이브러리만)
  scripts/share_server.py  그 정적 서버(127.0.0.1 전용, 폴더 목록 없음, 숨김 파일 안 보냄)
  scripts/onefile.py       페이지 폴더를 그림까지 든 html 한 장으로
  scripts/copy-check.mjs   복사 단추를 폰 폭에서 눌러 보는 검사(Playwright)
tools/pack.sh              dist/visual-plan.zip 만들기
tools/leak-check.sh        커밋·공개 전에 개인 흔적 검사
```

## share-https 요약

```
python3 skills/visual-plan/scripts/share-https --can            # 0 됨, 3 없음, 1 있는데 고장
python3 skills/visual-plan/scripts/share-https ./page --name plan --min 240
python3 skills/visual-plan/scripts/share-https --rm plan-1a2b3c4d5e6f
```

기본값: 공유 뿌리 `~/share`, 포트 8890, 최대 240분. 환경 변수 `VP_SHARE_ROOT`·`VP_SHARE_PORT`·`VP_SHARE_MAX_MIN`·`VP_SHARE_MARK`·`VP_SHARE_LOG`·`VP_TAILSCALE` 로 바꿉니다. 자세한 것은 `skills/visual-plan/references/share.md`(영어).

## 알아 둘 것

- 혼자 쓰려고 만든 도구라 문의·요청에 답하지 못할 수 있습니다.
- `share-https` 는 같은 테일넷 안에서만 열리는 주소를 만듭니다. **`tailscale funnel` 로 바깥에 열지 마세요**(funnel 이 켜져 있으면 스크립트가 멈춥니다). 테일넷 안에서 주소를 아는 사람은 페이지를 볼 수 있습니다. 폴더 이름의 무작위 꼬리가 유일한 비밀이고 폴더 목록은 꺼 두었습니다.
- 처음 공유하면 로컬 서버와 `tailscale serve`(https 443) 항목이 켜져 `share-https --off` 로 끌 때까지 남습니다. 443 을 이미 다른 서비스가 쓰고 있으면 아무것도 바꾸지 않고 멈춥니다.
- 페이지는 정한 시간 뒤 스스로 지워집니다(백그라운드 프로세스). 기계가 재부팅되면 다음에 서버를 켤 때 오래된 것을 정리합니다. 다른 정리기는 없으니 관리하지 않는 기계에서는 `--rm` 으로 직접 지우세요.
- 테일스케일은 따로 설치·로그인하는 제품이며 이 저장소와 관계가 없습니다.

## 출처와 고마움

- 생각의 출처: Builder.io 의 `visual-plan`·`visual-recap` 스킬(https://github.com/BuilderIO/skills, MIT, Copyright (c) 2026 Builder.io). 「계획을 글 대신 눈으로 보는 페이지로」라는 생각을 참고해 새로 썼습니다. 그쪽 코드·글·호스팅은 들어 있지 않습니다.
- 같이 쓰면 좋은 스킬(선택): `diagram-design`(https://github.com/cathrynlavery/diagram-design, MIT, Copyright (c) 2025 Cathryn Lavery). 깔려 있으면 도식을 그릴 때 불러 씁니다. 이 저장소에는 들어 있지 않으니 원본에서 따로 받으세요.
- 공유에는 Tailscale 의 `serve` 를 씁니다. `THIRD_PARTY.md` 참고.

## 라이선스

MIT, `LICENSE` 참고.
