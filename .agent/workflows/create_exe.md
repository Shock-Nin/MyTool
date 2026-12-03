---
description: EXEファイルを作成し、プロジェクト直下とGoogleドライブへコピーするワークフロー
---

1. `pyinstaller mytool_exe.spec --clean` を実行して、`dist` フォルダに `mytool.exe` を作成する。
2. 作成された `dist\mytool.exe` をプロジェクトルート `C:\Users\Administrator\Documents\MyTool\mytool.exe` にコピー（上書き）する。
3. 作成された `dist\mytool.exe` を `G:\マイドライブ\受け渡し\` にコピー（上書き）する。
