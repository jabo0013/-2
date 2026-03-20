# Free Claude Code

Claude Code風のCLIコーディングアシスタント。Anthropic APIで動作。

## セットアップ

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
```

## 使い方

```bash
python main.py
```

```
Free Claude Code - powered by claude-haiku-4-5
Type /help for commands, Ctrl+C or /quit to exit.

You: Hello Worldを表示するPythonスクリプトを作って
  [Tool: write_file(path='hello.py')]
  [Tool: run_command(command='python hello.py')]

Claude: hello.pyを作成して実行しました。出力: Hello, World!

You: /quit
Goodbye.
```

## コマンド

| コマンド | 説明 |
|---|---|
| `/clear` | 会話履歴をリセット |
| `/history` | メッセージ数を表示 |
| `/help` | ヘルプ表示 |
| `/quit` | 終了 |

## ツール

アシスタントは以下のツールを使えます:

- `read_file` - ファイル読み込み
- `write_file` - ファイル書き込み（ディレクトリ自動作成）
- `run_command` - シェルコマンド実行（タイムアウト30秒）
- `list_files` - ディレクトリ一覧

## APIキーの取得

[Anthropic Console](https://console.anthropic.com/) でAPIキーを取得。
新規登録で無料クレジットあり。
