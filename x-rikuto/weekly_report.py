"""計測CSVを型別・時間帯別に集計。空欄（取得できない数字）は除外。"""
import csv, sys, collections
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
for key in ("post_type", "time_slot"):
    agg = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        a = agg[r[key]]; a[0] += 1
        a[1] += int(r["likes"] or 0); a[2] += int(r["replies"] or 0)
    print(f"## {key}別")
    for k, (n, likes, replies) in sorted(agg.items()):
        print(f"- {k}: {n}件 いいね計{likes} 返信計{replies}")
