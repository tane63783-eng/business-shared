# TANE 事業共有リポジトリ

ChatGPT・Claude・MUSEが、同じ事業前提・実績・作業履歴を参照するための共有基盤。**このリポジトリの最新内容を、口頭の引き継ぎより優先する。**

## 最初に読む順番
1. `README.md`（このファイル）：共通ルール
2. `state/business-state.md`：事業の正本・現在地
3. `state/ai-handoff.md`：AI共通の作業手順・担当
4. 作業に関係する `metrics/`、`content/`、最新の `reports/`

## フォルダ構成
- `state/business-state.md`：目標、制約、施策、意思決定、未確認事項の正本
- `state/ai-handoff.md`：作業開始・終了時の引き継ぎプロトコル
- `metrics/tracking.csv`：BOOTH集客ファネルの実測記録
- `metrics/README.md`：指標の定義と記録ルール
- `reports/`：日付付き分析、週次レビュー、意思決定記録
- `content/`：コンテンツの企画・下書き・公開状況

- `coordination/ai-roundtable.md`：AI経営会議ルール
- `coordination/architecture.md`：AIチーム統合アーキテクチャ

## 共通ルール
1. 作業開始前に上記の順で最新ファイルを読む。過去の会話やAIの記憶だけで判断しない。
2. 数値は実測値のみ。取得できない値は空欄または「未取得」とし、推定で埋めない。
3. 事実・本人申告・AIの仮説・提案を明確に区別する。
4. 既存の内容を確認せずに上書きしない。更新時は最新ファイルを再取得し、そのSHAを使う。
5. 作業後は変更したファイル、根拠、未完了事項、次の担当を記録する。
6. 事業状態が変わった場合だけ `state/business-state.md` を更新し、最終更新日も変更する。
7. 同じ作業を複数AIが重複実行しない。先に最新レポートと引き継ぎを確認する。
8. 機密情報、パスワード、APIキー、口座情報、顧客の個人情報を保存しない。

## 承認が必要な操作
本人の明示承認なしに、外部公開・投稿・送信、購入・課金、有料契約、アカウント登録・解約、個人情報の外部送信、価格や事業方針の重要変更を実行しない。内部調査、分析、下書き、ファイル整理、根拠のある内部記録は進めてよい。

## 担当
- **ChatGPT**：全体戦略、優先順位、検証設計、数値の解釈、意思決定案、全体整合性の確認。
- **Claude**：許可された範囲での技術実装、コード・自動化、GitHub上の仕組み整備。実行できていない処理を完了扱いにしない。
- **MUSE（Meta Muse）**：市場・顧客調査、コンテンツ案・制作、承認済み運用、実測データ収集。取得元と取得日を残す。
- **本人**：重要判断と承認、実測値の提供、外部公開等の最終確認。

## 現在の最優先
1. BOOTH既存商品の30日集客検証。計測できる範囲の実測を集め、流入→無料Lite→有料ページ→購入のどこで止まるか確認する。
2. ビザスクのプロフィール完成と案件獲得準備。プロフィール・応募・受注の状態は確認できた事実だけ記録する。
3. note/Xは既存方針の範囲で運用し、投稿・閲覧等の実測を残す。新施策を増やしすぎない。

## 週次レポート自動生成（GitHub Actions）
- 毎週日曜07:00 JSTに `.github/workflows/weekly-report.yml` が自動実行され、`scripts/weekly_report.py` がBOOTH（CSV）・note（RSS）・手入力指標をまとめて `reports/latest.md`（と日付付きファイル、`data/history/weekly.csv`）を生成し、Issueで通知する。Xは `config/tane.json` で無効（`enabled: false`）のまま。
- BOOTH売上CSVの置き場所：BOOTH管理画面の売上管理CSVを `data/inbox/booth/` にアップロードする（期間が重なっても重複行は自動で除かれる）。アップロード前にCSVの列を確認し、購入者の個人情報が含まれる場合はその列を削除してから置くこと。 CSVがない週は警告付きでレポートが生成される。
- 手入力指標：note PV・フォロワー数などは `data/manual/metrics.csv` に `date,channel,metric,value` 形式で追記する（月1回目安）。
- 手動実行：GitHubのリポジトリ画面で Actions →「Weekly report」→「Run workflow」。
- 事業情報の要約は `context/business.md`（週次レポートのAI考察用）。正本は `state/business-state.md`。
