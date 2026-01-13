from flask import Flask, render_template, request, send_file, abort
import os, shutil, docx, pdfplumber, warnings

warnings.filterwarnings("ignore", category=UserWarning)

app = Flask(__name__)

def copy_by_extension(source_folder, dest_folder, exts):
    if not os.path.exists(source_folder):
        return f"フォルダが存在しません：{source_folder}"
    if not os.path.exists(dest_folder):
        os.makedirs(dest_folder)
    for root, dirs, files in os.walk(source_folder):
        for file in files:
            name, ex = os.path.splitext(file)
            if ex in exts:
                src = os.path.join(root, file)
                dst_dir = os.path.join(dest_folder, os.path.relpath(root, source_folder))
                os.makedirs(dst_dir, exist_ok=True)
                shutil.copy(src, dst_dir)
    return "✅ コピー完了"

def search_files(folder_path, keywords):
    results = []
    if not os.path.exists(folder_path):
        return results
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            name, ex = os.path.splitext(file)
            text_content = ""
            try:
                if ex.lower() == ".pdf":
                    with pdfplumber.open(file_path) as pdf:
                        for page in pdf.pages:
                            txt = page.extract_text()
                            if txt:
                                text_content += txt
                elif ex.lower() == ".docx":
                    document = docx.Document(file_path)
                    for para in document.paragraphs:
                        text_content += para.text
                elif ex.lower() in [".txt", ".py", ".md", ".log"]:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        text_content = f.read()
                if all(word in text_content for word in keywords):
                    results.append({"name": file, "path": file_path})
            except:
                pass
    return results

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/search", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        folder = request.form.get("folder_path")
        keywords = request.form.get("keywords").split()
        results = search_files(folder, keywords)
        return render_template("results.html", results=results, folder_path=folder, keywords=keywords)
    return render_template("index.html")

@app.route("/extension_sort", methods=["GET", "POST"])
def extension_sort():
    message = ""
    if request.method == "POST":
        src = request.form.get("src_folder")
        dst = request.form.get("dst_folder")
        exts = [e.strip() for e in request.form.get("extensions").split() if e.strip()]
        message = copy_by_extension(src, dst, exts)
    return render_template("extension_sort.html", message=message)

@app.route("/open")
def open_file():
    path = request.args.get("path")
    if not path or not os.path.exists(path):
        return abort(404)
    return send_file(path)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
