import os
import shutil
import threading
import sys
import docx
import pdfplumber
import webview
import subprocess
from flask import Flask, render_template, request, send_file, abort
import warnings

warnings.filterwarnings("ignore", category=UserWarning)
app = Flask(__name__)

# ========================================
# 🔹 ユーティリティ
# ========================================
def make_dir(base, name):
    path = os.path.join(base, name)
    if not os.path.exists(path):
        os.makedirs(path)
    return path

# ========================================
# 🔹 機能①：拡張子選別コピー
# ========================================
def copy_by_extension(src, dst, exts):
    if not os.path.exists(src):
        return f"指定フォルダが存在しません：{src}"
    os.makedirs(dst, exist_ok=True)
    for root, dirs, files in os.walk(src):
        for d in dirs:
            os.makedirs(os.path.join(dst, os.path.relpath(os.path.join(root, d), src)), exist_ok=True)
        for file in files:
            name, ex = os.path.splitext(file)
            if ex in exts:
                src_file = os.path.join(root, file)
                dst_dir = os.path.join(dst, os.path.relpath(root, src))
                os.makedirs(dst_dir, exist_ok=True)
                shutil.copy(src_file, dst_dir)
    return "✅ コピーが完了しました。"

# ========================================
# 🔹 機能②：全文検索
# ========================================
def search_files(folder, words):
    results = []
    if not os.path.exists(folder):
        return results
    for root, _, files in os.walk(folder):
        for file in files:
            fpath = os.path.join(root, file)
            name, ex = os.path.splitext(file)
            content = ""
            try:
                if ex.lower() == ".pdf":
                    with pdfplumber.open(fpath) as pdf:
                        for p in pdf.pages:
                            t = p.extract_text()
                            if t: content += t
                elif ex.lower() == ".docx":
                    doc = docx.Document(fpath)
                    for p in doc.paragraphs: content += p.text
                elif ex.lower() in [".txt", ".py", ".md", ".log"]:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f: content = f.read()
                if all(w in content for w in words):
                    results.append({
                        "name": file,
                        "path": fpath,
                        "rel_path": os.path.relpath(fpath, folder),
                        "preview": content[:300].replace("\n", " ")
                    })
            except Exception as e:
                print("Read Error:", e)
    return results

# ========================================
# 🔹 機能③：科目フォルダ作成 + エクスプローラーで開く
# ========================================
def make_kamoku_folders(base_path, term, subjects):
    try:
        base_term_path = os.path.join(base_path, term)
        os.makedirs(base_term_path, exist_ok=True)
        for name in subjects:
            if name.strip():
                os.makedirs(os.path.join(base_term_path, name.strip()), exist_ok=True)
        return base_term_path, "✅ フォルダ作成が完了しました。"
    except Exception as e:
        return None, f"⚠️ エラー: {e}"

@app.route("/open_folder")
def open_folder():
    path = request.args.get("path")
    if path and os.path.exists(path):
        subprocess.Popen(f'explorer "{path}"')
    return render_template("mkdir_kamoku.html", message=f"📂 フォルダを開きました：{path}")

# ========================================
# 🔹 Flaskルート
# ========================================
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/search", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        folder = request.form.get("folder_path")
        words = [w.strip() for w in request.form.get("keywords").split() if w.strip()]
        res = search_files(folder, words)
        return render_template("results.html", results=res, folder_path=folder, keywords=words)
    return render_template("index.html")

@app.route("/open")
def open_file():
    p = request.args.get("path")
    if not p or not os.path.exists(p): return abort(404)
    return send_file(p)

@app.route("/view")
def view_file():
    p = request.args.get("path")
    if not p or not os.path.exists(p): return "ファイルが存在しません。"
    ext = os.path.splitext(p)[1].lower()
    return render_template("view.html", path=p, file_type=ext)

@app.route("/extension_sort", methods=["GET", "POST"])
def extension_sort():
    msg = ""
    if request.method == "POST":
        src = request.form.get("src_folder")
        dst = request.form.get("dst_folder")
        exts = [e.strip() for e in request.form.get("extensions").split() if e.strip()]
        msg = copy_by_extension(src, dst, exts)
    return render_template("extension_sort.html", message=msg)

@app.route("/mkdir_kamoku", methods=["GET", "POST"])
def mkdir_kamoku():
    msg = ""
    newpath = None
    if request.method == "POST":
        term = request.form.get("term")
        base = request.form.get("base_path")
        subjects = [s.strip() for s in request.form.get("subjects").split("\n") if s.strip()]
        newpath, msg = make_kamoku_folders(base, term, subjects)
    return render_template("mkdir_kamoku.html", message=msg, newpath=newpath)

# ========================================
# 🔹 PyWebView
# ========================================
def start_flask():
    app.run(debug=False, port=5000, use_reloader=False)

if __name__ == "__main__":
    t = threading.Thread(target=start_flask, daemon=True)
    t.start()
    try:
        webview.create_window("上位互換エクスプローラー β", "http://127.0.0.1:5000", width=1200, height=800)
        webview.start()
    finally:
        sys.exit()
