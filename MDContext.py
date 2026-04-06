import os
import sys
from datetime import datetime

TEXT_EXTENSIONS = {
'.py','.js','.css','.html','.json','.txt','.md','.sh','.php','.java','.c','.cpp','.h'
}

IGNORE_DIRS = {
'.git','node_modules','__pycache__','venv','env','.idea'
}

def is_text_file(file):
    _, ext = os.path.splitext(file)
    return ext.lower() in TEXT_EXTENSIONS


def build_tree(root):
    tree = []
    root_name = os.path.basename(os.path.abspath(root))

    tree.append(f"📁 {root_name}/")

    for dirpath, dirnames, filenames in os.walk(root):

        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        level = os.path.relpath(dirpath, root).count(os.sep)
        indent = "│   " * level

        for f in filenames:
            if is_text_file(f):
                tree.append(f"{indent}├── {f}")

    return "\n".join(tree)


def extract_files(root):

    content = []
    count = 0

    for dirpath, dirnames, filenames in os.walk(root):

        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        for file in filenames:

            if not is_text_file(file):
                continue

            count += 1
            path = os.path.join(dirpath,file)
            rel = os.path.relpath(path,root)

            content.append(f"\n### 📄 `{rel}`\n")
            content.append("```")

            try:
                with open(path,"r",encoding="utf-8",errors="ignore") as f:
                    content.append(f.read())
            except:
                content.append("Erro ao ler arquivo")

            content.append("\n```\n")

    return "\n".join(content), count


def generate_markdown(project):

    name = os.path.basename(os.path.abspath(project))

    md = []

    md.append(f"# 📦 Project Scan: {name}")
    md.append(f"\nGenerated: {datetime.now()}\n")

    md.append("## 🌳 Project Structure\n")
    md.append("```")
    md.append(build_tree(project))
    md.append("```")

    md.append("\n---\n")

    files, count = extract_files(project)

    md.append(f"## 📜 Files ({count} arquivos)\n")
    md.append(files)

    return "\n".join(md), name


def main():

    project = sys.argv[1] if len(sys.argv) > 1 else "."

    if not os.path.exists(project):
        print("❌ Caminho não existe")
        return

    print("🔍 Escaneando projeto...")

    md, name = generate_markdown(project)

    output = f"{name}_scan.md"

    with open(output,"w",encoding="utf-8") as f:
        f.write(md)

    print(f"✔ Markdown gerado: {output}")


if __name__ == "__main__":
    main()
