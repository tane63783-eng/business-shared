"""下書き在庫の重複・文字数チェック。Xには触らない。
使い方: python check_drafts.py drafts.csv  (列: date,time_slot,post_type,text)
"""
import csv, sys, unicodedata
def x_len(s):
    # Xの文字数換算の近似: 全角=2, 半角=1（上限280）
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
seen, ng = {}, 0
for i, r in enumerate(rows, 2):
    t = r["text"].strip()
    if x_len(t) > 280:
        print(f"行{i}: 文字数超過 ({x_len(t)}/280)"); ng += 1
    if t in seen:
        print(f"行{i}: 行{seen[t]}と完全重複"); ng += 1
    seen[t] = i
print(f"{len(rows)}件チェック完了、問題{ng}件")
sys.exit(1 if ng else 0)
