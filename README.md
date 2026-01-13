ローカルPC上のファイル整理・全文検索を目的とした  
学生向けユーティリティツールみたいなもんをつくった。

Flask を用いた中二病満載の Web UI と、ローカル用途を想定した設計になっている。

---

## 主な機能

- 全文検索（Word / PDF / txt）
  - Word（.docx）、PDF、テキストファイルに対応
  - キーワード一致したファイルを一覧表示

- 拡張子ごとのファイルコピー
  - 指定フォルダ以下を再帰的に探索
  - 拡張子別に自動で振り分け

- 科目フォルダ自動作成
  - 授業名ごとのフォルダを一括作成
  - 作成後、そのフォルダをエクスプローラで開く

---

## 使用

- Python
- Flask
- HTML / CSS
- pdfplumber
- python-docx
- Docker（任意）

---

## フォルダ構成

smart-explorer/
├─ app.py # Web版（Flask）
├─ app_pywebview.py # デスクトップ版（pywebview）
├─ Dockerfile
├─ requirements.txt
├─ templates/
│ ├─ home.html
│ ├─ index.html
│ ├─ extension_sort.html
│ └─ mkdir_kamoku.html


