# 米価格ダッシュボード

e-Stat の小売物価統計調査から米関連品目の年平均価格を取得し、Cloudflare Pages で配信する静的ダッシュボードです。公開サイトは `outputs/rice-dashboard` 配下の HTML、CSS、JavaScript、JSON だけを読み込み、e-Stat API キーはブラウザへ公開しません。

## ローカルプレビュー

```bash
python3 -m http.server 8787 --directory outputs/rice-dashboard
```

`http://localhost:8787` を開いて表示を確認します。

## データ更新

`.env.example` を `.env` にコピーし、`E_STAT_APP_ID` を設定してから取得スクリプトを実行します。

```bash
python3 work/rice_price_api/fetch_estat.py
```

生成された公開データは `outputs/rice-dashboard/data` に出力されます。`.env` と raw データは Git 管理対象外です。

## 品質チェック

標準の完了チェックは次のコマンドに集約しています。

```bash
python3 scripts/check_quality.py
```

このチェックには Ruff、Pyright、シークレット検査、Python 単体テスト、ダッシュボード JavaScript テストを含めます。Ruff の自動修正と format を実行する場合は以下を使います。

```bash
python3 scripts/check_quality.py --fix
```

初回のみ Git hooks を有効化してください。

```bash
python3 scripts/install_hooks.py
```

## GitHub Flow

`main` を常に本番相当のブランチとして扱います。通常の変更は `feature/<内容>` ブランチで作成し、`python3 scripts/check_quality.py` が成功した状態で Pull Request を作成します。

Pull Request では CI の成功を確認してから `main` にマージします。`main` への直接コミットは緊急時を除いて避けます。

## Cloudflare Pages

Cloudflare Pages は GitHub リポジトリ連携で運用します。

- Production branch: `main`
- Build command: なし
- Build output directory: `outputs/rice-dashboard`
- Root directory: repository root

`main` への push は本番デプロイ、`feature/*` ブランチや Pull Request は preview deploy の確認に使います。
