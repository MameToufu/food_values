# 米価格ダッシュボード

e-Stat の小売物価統計調査から米関連品目の年平均価格を取得し、都道府県代表地点や都市別の価格推移を確認できる静的ダッシュボードです。

公開アプリは `outputs/rice-dashboard` 配下の HTML、CSS、JavaScript、JSON だけで動作します。データ取得時に使う e-Stat API キーは公開ファイルへ含めません。

## 特長

- e-Stat の統計表 `0003420453` から米関連品目の年平均価格を整形
- 「コシヒカリ」と「コシヒカリ以外」の品目を表示対象として収録
- 都道府県代表地点の推移、都市別データ、公開用 JSON を静的ファイルとして配信
- Cloudflare Pages、GitHub Pages などの静的ホスティングで運用可能
- Python の取得・整形パイプラインと、ブラウザだけで動くフロントエンドを分離

## デモ

公開デモ URL は未設定です。ローカルでは次のコマンドで同じ静的ファイルを確認できます。

```bash
python3 -m http.server 8787 --directory outputs/rice-dashboard
```

ブラウザで `http://localhost:8787` を開いてください。

## リポジトリ構成

```text
outputs/rice-dashboard/      公開対象の静的ダッシュボード
outputs/rice-dashboard/data/ 公開用に整形済みの JSON データ
work/rice_price_api/         e-Stat 取得・整形パイプライン
scripts/                     品質チェック、Git hooks、シークレット検査
docs/                        設計メモ、レビュー資料、補助ドキュメント
```

## 必要なもの

- Python 3.12 以上
- e-Stat API のアプリケーション ID

静的ダッシュボードを閲覧するだけなら e-Stat API のアプリケーション ID は不要です。データを更新する場合だけ必要です。

## セットアップ

リポジトリを取得します。

```bash
git clone <repository-url>
cd food_values
```

必要に応じて Git hooks を有効化します。

```bash
python3 scripts/install_hooks.py
```

データ更新を行う場合は `.env.example` を `.env` にコピーし、`E_STAT_APP_ID` を設定してください。

```bash
cp .env.example .env
```

`.env` は Git 管理対象外です。実際のアプリケーション ID をコミットしないでください。

## データ更新

次のコマンドで e-Stat からデータを取得し、公開用 JSON を生成します。

```bash
python3 work/rice_price_api/fetch_estat.py
```

生成物は `outputs/rice-dashboard/data` に出力されます。取得元や収録範囲などのメタデータは `outputs/rice-dashboard/data/manifest.json` に含まれます。

## 静的ホスティングへのデプロイ

`outputs/rice-dashboard` を公開ディレクトリとして指定してください。ビルドコマンドは不要です。

Cloudflare Pages の設定例:

- Production branch: `main`
- Build command: なし
- Build output directory: `outputs/rice-dashboard`
- Root directory: repository root

## 開発

標準の品質チェックは次のコマンドに集約しています。

```bash
python3 scripts/check_quality.py
```

このチェックには Ruff、Pyright、シークレット検査、Python 単体テスト、ダッシュボード JavaScript テストが含まれます。Ruff の自動修正と format を実行する場合は次のコマンドを使います。

```bash
python3 scripts/check_quality.py --fix
```

通常の変更は作業ブランチで行い、`python3 scripts/check_quality.py` が成功した状態で Pull Request を作成してください。

## データソース

このプロジェクトは e-Stat の小売物価統計調査をもとに、公開ダッシュボード向けの派生データを生成します。

- 統計表 ID: `0003420453`
- 対象品目: `01001`, `01002`
- 公開データ: `outputs/rice-dashboard/data/*.json`

データを再利用する場合は、生成済み JSON の `manifest.json` と e-Stat 側の利用条件を確認してください。

## 貢献

Issue や Pull Request を歓迎します。変更を送る前に、少なくとも次を確認してください。

1. `python3 scripts/check_quality.py` が成功している
2. API キーやローカルの `.env` を含めていない
3. 公開用データを変更した場合は、取得元や生成日時が `manifest.json` に反映されている

## ライセンス

このプロジェクトのコードはパブリックドメイン相当の The Unlicense で公開します。詳細は [LICENSE](LICENSE) を参照してください。
