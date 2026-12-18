# x-rikuto 自動化ツール（公開リポジトリ配置用）

Xに触らない自動化のみ。自動いいね・フォロー・リプ、スクレイピング、直接投稿はしない。
投稿はWoopSocial公式連携の予約、または本人手動のみ。

- check_drafts.py: 下書きCSVの重複・文字数チェック
- rss_topics.py: 公開RSSからネタ候補を topics.md に更新
- weekly_report.py: 計測CSVの型別・時間帯別集計
- x-rikuto-tools.yml: Actionsワークフロー（.github/workflows/ に配置）

下書き本文そのものは公開リポジトリに置かない（ネタバレ防止）。置くのはコードとテンプレートのみ。
投稿カレンダーは drafts.csv の date/time_slot/post_type 列で管理する（本文列はローカル管理）。
