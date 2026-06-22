# AGENTS.md

## プロジェクト指示

- このプロジェクトで作成・更新する README、仕様書、設計メモ、レビュー対象の説明資料、運用手順書などのドキュメントは、原則として日本語で記述する。
- 外部向け API 名、コマンド、ファイルパス、環境変数、コード識別子は英語表記のまま保持してよい。
- 既存ドキュメントをレビュー、要約、修正する場合も、成果物とレビューコメントは日本語で作成する。
- 英語の原文が必要な場合は、ユーザーから明示されたときだけ併記する。
- コミットメッセージは Semantic Commit Message 形式に従い、原則として日本語で作成する。基本形は `type(scope): 日本語の要約` とする。
- 実装・修正後は、導入済みの静的解析ツールを必ず実行し、エラー・警告・推奨をすべて解消する。解消後は同じ静的解析を再実行し、指摘が 0 件になるまで修正を繰り返す。
- 導入済み静的解析ツールがある場合、静的解析と既存テストのすべてが成功した状態だけを「完了」とみなす。例外的に指摘を残す必要がある場合は、理由と対象ルールを明記し、ユーザー承認を得る。
- Ruff、Pyright、Bandit 導入後の標準完了チェックは、`uvx ruff check .`、`uvx ruff format --check .`、`uvx pyright`、`uvx --from "bandit[toml]" bandit -c pyproject.toml -r scripts work/rice_price_api`、`python3 scripts/check_secrets.py`、`python3 -m unittest discover -s work/rice_price_api/tests -v` とする。
- AI エージェントは作業開始時にこのファイルを読み、上記のドキュメント言語方針を優先する。
