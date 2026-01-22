# ChatGPT to HTML Converter

ChatGPTの共有会話URLをシンプルなHTMLまたはMarkdownファイルに変換するツールです。

## 特徴

- **複数フォーマット対応** - HTML、Markdown、または両方を出力
- **JavaScriptを含まない** - 純粋なHTML + CSSのみ（HTML出力時）
- **クリーンな出力** - 会話のテキストコンテンツのみを抽出
- **リンク保持** - リンクは`[*]`として表示され、URLは保持

## 必要な環境

- Python 3.7以上
- Playwright

## インストール

```bash
python3 -mvenv venv
. venv/bin/activate
pip install playwright
playwright install chromium
```

## 使い方

### 基本的な使い方（HTMLとMarkdown両方を出力）

```bash
python chatgpt2html.py <ChatGPT共有URL>
```

デフォルトで `chatgpt_conversation.html` と `chatgpt_conversation.md` の2つのファイルが保存されます。

### 出力ファイル名を指定する

```bash
python chatgpt2html.py <ChatGPT共有URL> output
```

この場合、`output.html` と `output.md` が生成されます。

### フォーマットを指定する

```bash
# HTMLのみ出力
python chatgpt2html.py <ChatGPT共有URL> --format html

# Markdownのみ出力
python chatgpt2html.py <ChatGPT共有URL> --format markdown

# 両方出力（デフォルト）
python chatgpt2html.py <ChatGPT共有URL> --format both
```

### 待機時間を調整する

ページの読み込みに時間がかかる場合は、`--wait` オプションで待機時間を増やせます。

```bash
python chatgpt2html.py <ChatGPT共有URL> output --wait 10
```

## 使用例

```bash
# 基本的な変換（HTMLとMarkdown両方）
python chatgpt2html.py https://chatgpt.com/share/69709b7f-f600-8000-9df0-6f1d9da16ca2

# ファイル名を指定（my_chat.html と my_chat.md が生成される）
python chatgpt2html.py https://chatgpt.com/share/abc123 my_chat

# HTMLのみ出力
python chatgpt2html.py https://chatgpt.com/share/abc123 --format html

# Markdownのみ出力
python chatgpt2html.py https://chatgpt.com/share/abc123 --format markdown

# 待機時間を10秒に設定
python chatgpt2html.py https://chatgpt.com/share/abc123 --wait 10
```

## オプション

- `url` (必須): ChatGPTの共有URL
- `output` (オプション): 出力ファイル名のベース（拡張子なし、デフォルト: `chatgpt_conversation`）
- `-f, --format` (オプション): 出力フォーマット（`html`, `markdown`, `both`、デフォルト: `both`）
- `-w, --wait` (オプション): ページ読み込み後の待機時間（秒単位、デフォルト: 5）
- `-h, --help`: ヘルプメッセージを表示

## ヘルプの表示

```bash
python chatgpt2html.py --help
```

## 動作の仕組み

1. Playwrightを使用してHeadlessブラウザ（Chromium）を起動
2. 指定されたURLにアクセス
3. ページの読み込みを待機
4. 会話メッセージを抽出（ユーザーとアシスタントのメッセージを区別）
5. リンクを`[*]`に変換しつつURLを保持
6. 不要な要素（JavaScriptポップアップ、引用リンクなど）を削除
7. 指定されたフォーマット（HTML/Markdown/両方）で保存

## 出力ファイルの特徴

### HTML出力

生成されるHTMLファイルは：

- **JavaScriptなし**: 純粋なHTML + CSSのみ
- **レスポンシブ**: モバイルでも見やすいデザイン
- **印刷対応**: 印刷時に最適化されたスタイル
- **メッセージごとに色分け**: ユーザーは緑、ChatGPTは青で区別
- **マークダウン対応**: 見出し、リスト、コードブロックなどを保持
- **リンク保持**: すべてのリンクは`[*]`として表示され、URLは保持

### Markdown出力

生成されるMarkdownファイルは：

- **標準的なMarkdown形式**: GitHub、Obsidian、Notionなど、あらゆるMarkdownエディタで利用可能
- **見出しで区切り**: 各メッセージは`## ユーザー`または`## ChatGPT`で区切られる
- **コードブロック保持**: `` ```言語 `` 形式のコードブロックを維持
- **リンク保持**: リンクは`[*](URL)`形式で保持
- **リスト対応**: 箇条書きリスト（`-`）と番号付きリスト（`1.`）に対応
- **テーブル対応**: Markdown標準のテーブル記法（`| 列1 | 列2 |`）で出力

## トラブルシューティング

### タイムアウトエラーが発生する場合

ネットワークが遅い場合やページの読み込みに時間がかかる場合は、`--wait` オプションで待機時間を増やしてください。

```bash
python chatgpt2html.py <URL> --wait 15
```

### Playwrightがインストールされていない場合

```bash
python3 -mvenv venv
. venv/bin/activate
pip install playwright
playwright install chromium
```

### HTMLやMarkdownが空または一部しか保存されない場合

`--wait` オプションで待機時間を増やしてください。長い会話の場合は10秒以上推奨します。



## Webアプリ版（ブックマークレット）

サーバー不要でブラウザだけで動作するブックマークレット版もあります。

詳細は [webapp/README.md](webapp/README.md) をご覧ください。

**特徴:**
- サーバー不要、完全にブラウザ上で動作
- ワンクリックで変換
- HTMLとMarkdownを同時にダウンロード
- インストールは`webapp/install.html`をブラウザで開くだけ

## ライセンス

MIT License
