"""
newhigh_map.py 에 '휴장일에는 자동 실행을 건너뛰기'를 넣어 주는 한 번용 도구.
사용법 (kiwoom_autotrade 폴더에서):  python patch_holiday.py
- 원래 파일은 newhigh_map_backup.py 로 먼저 복사해 둡니다.
- 이미 넣었으면 아무것도 바꾸지 않습니다.
"""
import shutil, sys

F = "newhigh_map.py"
MARK = "# [휴장일 건너뛰기]"
GUARD = '''    # [휴장일 건너뛰기] 자동 실행(--auto) 때 주말·증시 휴장일이면 아무것도 하지 않음
    if AUTO:
        _d = datetime.now()
        _closed = {
            "2027-01-01", "2027-02-08", "2027-02-09", "2027-03-01", "2027-05-03",
            "2027-05-05", "2027-05-13", "2027-07-19", "2027-08-16", "2027-09-14",
            "2027-09-15", "2027-09-16", "2027-10-04", "2027-10-11", "2027-12-27",
            "2027-12-31",
        }
        if _d.weekday() >= 5 or f"{_d:%Y-%m-%d}" in _closed or f"{_d:%m-%d}" == "12-31":
            print(f"{_d:%Y-%m-%d} 은 증시 휴장일이라 건너뛰어요.")
            return
'''

s = open(F, encoding="utf-8").read()
if MARK in s:
    print("이미 휴장일 건너뛰기가 들어 있어요. 바꿀 것 없어요.")
    sys.exit()
anchor = "def main():\n    load_dotenv()\n"
if anchor not in s:
    print("newhigh_map.py 모양이 예상과 달라서 고치지 않았어요. Claude 에게 알려 주세요.")
    sys.exit(1)
shutil.copy(F, "newhigh_map_backup.py")
s = s.replace(anchor, anchor + GUARD, 1)
compile(s, F, "exec")
open(F, "w", encoding="utf-8").write(s)
print("완료! 이제 주말·휴장일에는 지도·블로그·릴스를 만들지 않아요. (원본: newhigh_map_backup.py)")
