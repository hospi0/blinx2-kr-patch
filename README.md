# 블링스 2: 마스터즈 오브 타임 & 스페이스 (Xbox World판) 한글 패치

BLiNX 2: Masters of Time & Space 의 시험 단계 한글 패치입니다. 배포 묶음(xdelta)은 릴리즈에 있습니다.

- 적용 대상: Blinx 2 - Masters of Time & Space (World) (En,Ja,Fr,De,Es,It).xiso.iso
- 원본 md5: `00028FB0528BDB47E7EFDBB67BE541FD`

## 방식

화면 글이 모두 언어별 그림이라, 영어 그림을 같은 크기의 한글 그림으로 바꿔 IPK1 묶음(LZSS)에 다시 넣습니다.
실행 파일은 본체 언어와 상관없이 그 그림을 읽고 하드디스크 캐시의 옛 묶음을 쓰지 않도록 분기 3바이트(와 구획 해시)만 바꿉니다.
번역 기준은 일본어판이고, 이름과 용어는 [1편 한글 패치](https://github.com/hospi0/blinx-kr-patch)와 맞췄습니다.

## 폴더

- `data/` — 한글 글(`tr/`·`kr_menu.py`)과 줄 자리(`kr_text.py`), 묶음 크기 한도
- `tools/` — 디스크 읽기(`xfs.py`)·묶음(`ipk.py`·`lzss.c`)·글자 그림(`kimg.py`)·글자 없는 공용 판(`plate.py`)·단추와 간판(`kart.py`)·상품(`kcomp.py`)·디스크 넣기(`build_iso.py`)·검사(`check.py`·`edge.py`)·배포(`make_dist.py`)
- `docs/` — 조사·작업 기록

빌드: `xfs.py dump` → `ipk.py` → `readsheet.py`(글 번호표) → `kimg.py` → `plate.py` → `kart.py`·`kcomp.py` → `build_iso.py --write` (원본 경로는 환경 변수 `BLINX2_ISO`)

원본 게임 데이터(디스크·그림·음성·영상)와 글꼴 파일은 들어 있지 않습니다.
