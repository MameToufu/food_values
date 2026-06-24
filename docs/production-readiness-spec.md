# 本番公開品質向上仕様書

## 目的

米価格ダッシュボードを、Public GitHub リポジトリおよび Cloudflare Pages で継続公開できる品質へ引き上げる。

本仕様書は、今後の開発で参照する改善予定を優先順位付きで定義する。実装は最優先項目から 1 つずつ進め、各項目の完了条件を満たしたうえで次の項目へ進む。

## 前提

- デプロイ先は Cloudflare Pages とする。
- 公開対象ディレクトリは `outputs/rice-dashboard` とする。
- データ取得に使う `E_STAT_APP_ID` は公開ファイルへ含めない。
- 既存の標準品質チェックは `python3 scripts/check_quality.py` に集約する。
- 実装・修正後は `python3 scripts/check_quality.py` が成功していることを最低条件とする。
- 本番公開前の追加検証は、既存チェックを置き換えるのではなく、必要に応じて拡張または別 workflow として追加する。

## 現状

現在のリポジトリには、次の品質基盤がある。

- GitHub Actions の品質チェック workflow: `.github/workflows/quality.yml`
- Python 品質チェック: Ruff、Pyright、単体テスト
- React/Vite 品質チェック: ESLint、TypeScript 型チェック、Node 単体テスト、Vite build
- 秘密情報チェック: `scripts/check_secrets.py`
- Cloudflare Pages 向け `_headers`
- 静的ダッシュボード一式: `outputs/rice-dashboard`

一方で、本番公開品質としては次の領域が不足している。

- Cloudflare Pages へのデプロイ workflow が未整備
- Ruff、Pyright、Node 関連ツールのバージョン固定が弱い
- 実ブラウザでの画面表示、操作、レスポンシブ、コンソールエラー検査がない
- セキュリティヘッダーが最小限
- OGP、description、canonical、robots.txt など公開ページのメタ情報が不足
- データ更新の自動化、監査、失敗時対応が未整備
- 公開 JSON の検証範囲が限定的
- アクセシビリティ検査が未導入
- 運用手順とリリースチェックリストが未整備

## 改善方針

品質向上は次の 3 段階で進める。

1. 本番公開前に壊れにくくする
2. 継続運用できるようにする
3. 公開リポジトリとして信頼性を高める

最初の段階では、CI/CD、依存関係固定、実ブラウザ検証、セキュリティヘッダーを優先する。

## 優先度 P0: 最優先

### P0-1. Cloudflare Pages デプロイ workflow を追加する

#### 目的

`main` ブランチへの反映後に Cloudflare Pages へ安全にデプロイできる状態を作る。Pull Request では preview deploy を確認できる状態を目指す。

#### 想定対象

- `.github/workflows/quality.yml`
- 新規 workflow: `.github/workflows/deploy-pages.yml` など
- `README.md`
- `outputs/rice-dashboard/README.md`

#### 実装方針

- 既存の品質チェック workflow は維持する。
- デプロイ workflow は Cloudflare Pages 用に独立させる。
- workflow ではデプロイ前に `python3 scripts/check_quality.py` を実行する。
- 公開対象ディレクトリは `outputs/rice-dashboard` に固定する。
- Cloudflare 認証情報は GitHub Secrets に保存する。
- Pull Request では preview deploy、`main` では production deploy を想定する。
- デプロイに必要な Cloudflare 側の project name、account id、api token は README に設定項目として記載する。

#### 完了条件

- GitHub Actions から Cloudflare Pages へデプロイできる。
- Pull Request で preview URL を確認できる。
- `main` への push または merge で production deploy が実行される。
- デプロイ前に `python3 scripts/check_quality.py` が必ず実行される。
- README に Cloudflare Pages の設定値、GitHub Secrets、運用手順が記載されている。

### P0-2. 開発・CI 依存関係を固定する

#### 目的

ローカルと CI の実行結果を再現しやすくし、ツール最新版の変化による突然の失敗を避ける。

#### 想定対象

- `pyproject.toml`
- `scripts/check_quality.py`
- 新規 lockfile または依存定義ファイル
- Node 用の `package.json` と lockfile
- `.github/workflows/quality.yml`

#### 実装方針

- Ruff、Pyright などの開発ツールのバージョンを固定する。
- Node.js テスト実行に必要な依存を `package.json` で管理する。
- CI は lockfile に基づいて依存関係を復元する。
- `scripts/check_quality.py` は固定済み依存を使う形へ更新する。
- `uvx` を使い続ける場合でも、バージョン指定を明示する。

#### 完了条件

- ローカルと CI で同じバージョンの Ruff、Pyright、Node 関連ツールが使われる。
- 新規参加者が README の手順だけで品質チェックを再現できる。
- `python3 scripts/check_quality.py` が成功する。

### P0-3. 実ブラウザ検証を追加する

#### 目的

計算ロジックだけでなく、公開ページが実際のブラウザで読み込めること、主要操作が動くこと、レスポンシブ表示が破綻しないことを CI で検出する。

#### 想定対象

- 新規 Playwright テスト
- `scripts/check_quality.py`
- `.github/workflows/quality.yml`
- `outputs/rice-dashboard/index.html`
- `outputs/rice-dashboard/assets/*.js`
- `outputs/rice-dashboard/assets/*.css`

#### 実装方針

- ローカル HTTP サーバーで `outputs/rice-dashboard` を配信して検証する。
- Playwright で Chromium を使ったスモークテストを追加する。
- デスクトップ幅とモバイル幅の両方を検証する。
- 主要な select 操作を実行し、サマリー、グラフ、表が更新されることを確認する。
- ブラウザコンソールエラーとページエラーを失敗として扱う。
- 必要に応じてスクリーンショットを CI artifact として保存する。

#### 完了条件

- 実ブラウザでトップページが表示される。
- データ読み込み状態が成功表示になる。
- 品目、年、都道府県の選択変更ができる。
- デスクトップ幅とモバイル幅で主要 UI が表示される。
- コンソールエラーとページエラーがない。
- `python3 scripts/check_quality.py` にブラウザ検証が含まれる、または別 workflow として必ず実行される。

### P0-4. Cloudflare Pages 向けセキュリティヘッダーを強化する

#### 目的

静的サイトとして不要な権限を閉じ、外部読み込みや情報漏えいのリスクを下げる。

#### 想定対象

- `outputs/rice-dashboard/_headers`
- `outputs/rice-dashboard/index.html`
- `outputs/rice-dashboard/assets/*.js`

#### 実装方針

- `Content-Security-Policy` を追加する。
- `Referrer-Policy` を追加する。
- `Permissions-Policy` を追加する。
- 既存の `X-Content-Type-Options: nosniff` は維持する。
- 現在の構成では外部スクリプトを使わないため、CSP はできるだけ厳しくする。
- e-Stat への外部リンクは維持する。
- データは同一 origin の `/data/*` または `./data/*` から読み込めるようにする。

#### 完了条件

- Cloudflare Pages で配信されるページに必要なセキュリティヘッダーが付与される。
- CSP により既存の CSS、JavaScript、JSON 読み込みが壊れない。
- 実ブラウザ検証が成功する。
- `python3 scripts/check_quality.py` が成功する。

## 優先度 P1: 次点

### P1-1. 公開ページのメタ情報を整備する

#### 目的

検索、共有、ブックマーク時にページ内容が伝わりやすい状態にする。

#### 想定対象

- `outputs/rice-dashboard/index.html`
- `outputs/rice-dashboard/robots.txt`
- `outputs/rice-dashboard/sitemap.xml`
- favicon または app icon
- `README.md`

#### 実装方針

- `meta name="description"` を追加する。
- OGP と Twitter Card 相当のメタ情報を追加する。
- Cloudflare Pages の本番 URL が決まった後、canonical URL を設定する。
- `robots.txt` と `sitemap.xml` を追加する。
- 必要に応じて favicon を整備する。

#### 完了条件

- ページ共有時にタイトルと説明が表示される。
- 本番 URL が README に記載される。
- `python3 scripts/check_quality.py` が成功する。

### P1-2. データ更新 workflow を整備する

#### 目的

e-Stat データ更新を手動作業に依存させず、変更履歴と検証結果を残せる運用にする。

#### 想定対象

- 新規 workflow: `.github/workflows/update-data.yml` など
- `work/rice_price_api/fetch_estat.py`
- `work/rice_price_api/rice_pipeline.py`
- `outputs/rice-dashboard/data/*`
- `README.md`
- 新規運用ドキュメント

#### 実装方針

- GitHub Actions の workflow_dispatch で手動更新できるようにする。
- 必要に応じて schedule 実行も検討する。
- `E_STAT_APP_ID` は GitHub Secrets から渡す。
- データ生成後に `validate_public_payload` と標準品質チェックを実行する。
- 差分がある場合は Pull Request を作る運用を検討する。
- API 失敗時は既存公開データを壊さない。

#### 完了条件

- GitHub Actions からデータ更新を実行できる。
- 生成差分を Pull Request として確認できる。
- データ更新に失敗しても production deploy が壊れない。
- README または運用ドキュメントに更新手順がある。

### P1-3. 公開 JSON の検証を拡張する

#### 目的

公開データの欠損、異常値、ファイル不整合を本番公開前に検出する。

#### 想定対象

- `work/rice_price_api/rice_pipeline.py`
- `work/rice_price_api/tests/test_pipeline.py`
- `outputs/rice-dashboard/data/*`
- `scripts/check_quality.py`

#### 実装方針

- manifest の schema version、record count、year range、files の整合性を検証する。
- 対象品目が期待通り含まれることを検証する。
- 価格の異常値や負値を検出する。
- `outputs/rice-dashboard/data/*.json` と manifest のファイル一覧の整合性を検証する。
- 公開ファイルサイズの上限または警告閾値を検討する。

#### 完了条件

- 公開 JSON の構造と整合性をテストで検証できる。
- 異常データを含む fixture で検証失敗を確認できる。
- `python3 scripts/check_quality.py` が成功する。

## 優先度 P2: 運用品質

### P2-1. アクセシビリティ検査を追加する

#### 目的

自動検査で検出できるアクセシビリティ問題を CI で継続的に検出する。

#### 想定対象

- Playwright テスト
- axe-core などの検査ライブラリ
- `outputs/rice-dashboard/index.html`
- `outputs/rice-dashboard/assets/*.css`

#### 実装方針

- トップページ読み込み後に axe-core 相当の検査を実行する。
- フォームラベル、コントラスト、ランドマーク、ARIA の不整合を確認する。
- グラフについては自動検査だけに頼らず、必要な代替説明の方針を別途整理する。

#### 完了条件

- 自動アクセシビリティ検査が CI で実行される。
- 重大な自動検査違反が 0 件である。
- 例外を残す場合は理由と対象ルールが明記されている。

### P2-2. 公開運用ドキュメントを追加する

#### 目的

本番公開後の運用、障害対応、リリース判断を属人化させない。

#### 想定対象

- 新規 `docs/operations.md`
- 新規 `docs/release-checklist.md`
- `README.md`

#### 実装方針

- Cloudflare Pages の設定項目を記載する。
- GitHub Secrets の一覧を記載する。
- デプロイ失敗時の確認手順を記載する。
- データ更新失敗時の対応を記載する。
- 本番公開前チェックリストを整備する。
- ロールバックまたは直前デプロイへの戻し方を記載する。

#### 完了条件

- 新規参加者が docs を読んで本番公開手順を理解できる。
- データ更新、デプロイ、障害時対応の最低限の手順がある。
- README から運用ドキュメントへ導線がある。

## 実装順序

推奨する実装順序は次の通り。

1. P0-1: Cloudflare Pages デプロイ workflow を追加する
2. P0-2: 開発・CI 依存関係を固定する
3. P0-3: 実ブラウザ検証を追加する
4. P0-4: Cloudflare Pages 向けセキュリティヘッダーを強化する
5. P1-1: 公開ページのメタ情報を整備する
6. P1-2: データ更新 workflow を整備する
7. P1-3: 公開 JSON の検証を拡張する
8. P2-1: アクセシビリティ検査を追加する
9. P2-2: 公開運用ドキュメントを追加する

## 共通の完了条件

各項目の実装後は、少なくとも次を満たす。

- `python3 scripts/check_quality.py` が成功する。
- 対象変更に対応するテストまたは検証手順がある。
- README または関連 docs が必要に応じて更新されている。
- Cloudflare Pages の production deploy を壊さない。
- 秘密情報をリポジトリに含めない。

## 今後の参照方法

今後の実装では、まず本仕様書の対象項目を選び、該当項目の目的、想定対象、実装方針、完了条件を確認してから作業する。

作業中に方針変更が必要になった場合は、先に本仕様書を更新し、その後に実装を変更する。
