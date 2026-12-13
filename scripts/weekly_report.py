#!/usr/bin/env python3
"""TANE 週次レポート。BOOTH(CSV) / note(RSS) / X(任意) / 手入力指標をまとめる。標準ライブラリのみ。"""
import csv, json, os, urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))
CFG = json.loads((ROOT / "config/tane.json").read_text(encoding="utf-8"))
END = datetime.now(JST).replace(hour=0, minute=0, second=0, microsecond=0)
START, PREV = END - timedelta(days=7), END - timedelta(days=14)
WARN = []


def fetch(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "tane-report/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def pick(row, names):
    for n in names:
        if n in row and str(row[n]).strip():
            return row[n]
    return None


def parse_dt(s):
    s = str(s).strip()
    for f in ("%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y/%m/%d %H:%M", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, f).replace(tzinfo=JST)
        except ValueError:
            pass
    try:
        d = datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=JST)
    except ValueError:
        return None


def parse_amount(s):
    t = str(s).replace("−", "-").replace("－", "-")
    t = "".join(c for c in t if c.isdigit() or c in ".-")
    try:
        return float(t)
    except ValueError:
        return None


def read_csv(path):
    for enc in ("utf-8-sig", "cp932"):
        try:
            with open(path, newline="", encoding=enc) as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    return []


def booth():
    c = CFG["booth"]
    if not c.get("enabled"):
        return None
    files = sorted((ROOT / c["inbox"]).glob("*.csv"))
    if not files:
        WARN.append("BOOTH: data/inbox/booth/ にCSVがありません")
        return None
    rows, seen, headers = [], set(), None
    for p in files:
        for r in read_csv(p):
            headers = headers or list(r.keys())
            key = tuple(r.values())  # 期間が重なるCSVの重複行を除く
            if key not in seen:
                seen.add(key)
                rows.append(r)
    parsed = []
    for r in rows:
        d, a = pick(r, c["date_columns"]), pick(r, c["amount_columns"])
        dt = parse_dt(d) if d else None
        if dt:
            parsed.append((dt, parse_amount(a) if a else None, pick(r, c["item_columns"]) or "(商品名なし)"))
    if not parsed:
        WARN.append(f"BOOTH: 日付列が見つかりません。CSVの列名={headers} → config/tane.json の booth を合わせてください")
        return None
    if all(p[1] is None for p in parsed):
        WARN.append(f"BOOTH: 金額列が見つかりません。CSVの列名={headers} → config/tane.json の amount_columns を合わせてください")
    latest = max(p[0] for p in parsed)
    if latest < START:
        WARN.append(f"BOOTH: CSVの最新日が{latest:%m/%d}です。新しいCSVを追加してください")

    def agg(a, b):
        sel = [p for p in parsed if a <= p[0] < b]
        return len(sel), sum(p[1] or 0 for p in sel), Counter(p[2] for p in sel)

    return {"cur": agg(START, END), "prev": agg(PREV, START), "rows": len(parsed), "files": len(files)}


def note():
    c = CFG["note"]
    if not c.get("enabled") or c.get("urlname") in (None, "", "YOUR_NOTE_ID"):
        return None
    try:
        root = ET.fromstring(fetch(f"https://note.com/{c['urlname']}/rss"))
    except Exception as e:
        WARN.append(f"note: RSS取得に失敗({type(e).__name__})。https://note.com/{c['urlname']}/rss をブラウザで開いて確認")
        return None
    items = []
    for it in root.iter("item"):
        try:
            d = parsedate_to_datetime(it.findtext("pubDate")).astimezone(JST)
        except Exception:
            continue
        items.append((d, it.findtext("title") or "(無題)", it.findtext("link")))
    return {"week": [i for i in items if START <= i[0] < END], "feed": len(items)}


def xposts():
    c = CFG["x"]
    if not c.get("enabled"):
        return None
    tok = os.environ.get("X_BEARER_TOKEN", "")
    if not tok or not c.get("user_id"):
        WARN.append("X: 有効ですが X_BEARER_TOKEN(Secrets) か user_id が未設定です")
        return None
    z = lambda d: d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    url = (f"https://api.x.com/2/users/{c['user_id']}/tweets?max_results=100&exclude=retweets,replies"
           f"&tweet.fields=public_metrics&start_time={z(START)}&end_time={z(END)}")
    try:
        data = json.loads(fetch(url, {"Authorization": f"Bearer {tok}"})).get("data", [])
    except Exception as e:
        WARN.append(f"X: 取得に失敗({type(e).__name__}: {e})")
        return None
    m = lambda t, k: t.get("public_metrics", {}).get(k, 0)
    top = sorted(data, key=lambda t: m(t, "reply_count") * 5 + m(t, "like_count"), reverse=True)[:3]
    return {"n": len(data), **{k: sum(m(t, k) for t in data) for k in ("impression_count", "like_count", "reply_count", "retweet_count")}, "top": top}


def manual():
    p, groups = ROOT / "data/manual/metrics.csv", {}
    for r in read_csv(p) if p.exists() else []:
        d, v = parse_dt(r.get("date", "")), parse_amount(r.get("value", ""))
        if d and v is not None:
            groups.setdefault((r.get("channel", ""), r.get("metric", "")), []).append((d, v))
    return [(k[0], k[1], *sorted(v)[-1], (sorted(v)[-2][1] if len(v) > 1 else None)) for k, v in sorted(groups.items())]


def diff(cur, prev):
    return f"{cur - prev:+,.0f}"


def main():
    b, n, x, ms = booth(), note(), xposts(), manual()
    L = [f"# TANE 週次レポート {START:%m/%d}〜{(END - timedelta(days=1)):%m/%d}", ""]
    L.append("## BOOTH")
    if b:
        (c1, s1, items), (c0, s0, _) = b["cur"], b["prev"]
        L += [f"- 件数: {c1}（前週比 {diff(c1, c0)}）", f"- 売上: ¥{s1:,.0f}（前週比 {diff(s1, s0)}）"]
        L += [f"- 売れ筋: {t} ×{k}" for t, k in items.most_common(3)] or ["- 今週の販売なし"]
    else:
        L.append("- 未取得（下の注意を参照）")
    L += ["", "## note"]
    if n:
        L.append(f"- 今週の公開: {len(n['week'])}本")
        L += [f"  - {t}" for _, t, _ in n["week"]]
    else:
        L.append("- 未取得")
    L += ["", "## X（任意・API）"]
    if x:
        L += [f"- 投稿 {x['n']}本 / インプレッション {x['impression_count']:,} / いいね {x['like_count']} / 返信 {x['reply_count']} / リポスト {x['retweet_count']}"]
        L += [f"- 反応上位: {t['text'][:40].replace(chr(10), ' ')}…" for t in x["top"]]
    else:
        L.append("- 未使用（投稿運用はClaude+Typefullyで実施中。このレポートは数値の記録のみ）")
    L += ["", "## 手入力の指標（data/manual/metrics.csv）"]
    for ch, m, d, v, pv in ms:
        old = " ⚠️30日以上前" if (END - d).days > 30 else ""
        L.append(f"- {ch} {m}: {v:,.0f}" + (f"（前回比 {diff(v, pv)}）" if pv is not None else "") + f" [{d:%m/%d}]{old}")
    if not ms:
        L.append("- 記録なし（note PV・フォロワー数などを月1回追記）")
    if WARN:
        L += ["", "## ⚠️ 未取得・要確認"] + [f"- {w}" for w in WARN]
    L += ["", "---", "## AI考察用（このIssue全文をClaude/ChatGPT/Museに貼る）",
          "context/business.md の方針に沿って、上の数値だけを根拠に、①良かった点 ②弱い点 ③来週試す施策を3つ（理由つき）を教えてください。",
          "未取得の項目は推測せず、取得方法の改善案として扱ってください。"]
    text = "\n".join(L) + "\n"
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/latest.md").write_text(text, encoding="utf-8")
    (ROOT / f"reports/{END:%Y-%m-%d}.md").write_text(text, encoding="utf-8")
    h = ROOT / "data/history/weekly.csv"
    h.parent.mkdir(parents=True, exist_ok=True)
    header = ["week_end", "booth_count", "booth_sales", "note_posts", "x_posts", "x_impressions"]
    rows = [r for r in read_csv(h) if r.get("week_end") != f"{END:%Y-%m-%d}"] if h.exists() else []
    rows.append(dict(zip(header, [f"{END:%Y-%m-%d}", b["cur"][0] if b else "", b["cur"][1] if b else "",
                    len(n["week"]) if n else "", x["n"] if x else "", x["impression_count"] if x else ""])))
    with open(h, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    print(text)


if __name__ == "__main__":
    main()
