"""公開RSSからネタ候補を取得してMarkdown化。Xのスクレイピングはしない。"""
import urllib.request, xml.etree.ElementTree as ET, datetime
FEEDS = ["https://news.yahoo.co.jp/rss/topics/top-picks.xml"]
out = [f"# ネタ候補 {datetime.date.today()}", ""]
for url in FEEDS:
    try:
        data = urllib.request.urlopen(url, timeout=15).read()
        for item in ET.fromstring(data).iter("item"):
            out.append(f"- {item.findtext('title','')} {item.findtext('link','')}")
    except Exception as e:
        out.append(f"- 取得失敗 {url}: {e}")
open("topics.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("topics.md 更新")
