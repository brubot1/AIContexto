import os
import re
import sys
from datetime import datetime

# =========================
# CONFIG
# =========================

TEXT_EXTENSIONS = {
    '.py', '.js', '.ts', '.jsx', '.tsx',
    '.css', '.html', '.json', '.yml', '.yaml',
    '.md', '.sh', '.php', '.java'
}

LANG_MAP = {
    '.py': 'python',
    '.js': 'js',
    '.ts': 'ts',
    '.jsx': 'jsx',
    '.tsx': 'tsx',
    '.json': 'json',
    '.html': 'html',
    '.css': 'css',
    '.sh': 'bash',
    '.md': 'md',
    '.php': 'php',
    '.java': 'java',
    '.yml': 'yaml',
    '.yaml': 'yaml'
}

IGNORE_DIRS = {
    '.git',
    'node_modules',
    '__pycache__',
    'venv',
    'env',
    '.idea',
    'auth',
    'sessions',
    'dist',
    'build',
    '.next'
}

IGNORE_FILES = {
    'package-lock.json',
    'yarn.lock',
    'pnpm-lock.yaml'
}

IMPORTANT_FILES = {
    'package.json',
    'index.js',
    'main.py',
    'config.js',
    '.env.example'
}

MAX_FILE_SIZE = 1024 * 1024  # 1MB

# =========================
# HELPERS
# =========================


def get_project_name(path):
    path = os.path.abspath(path)
    name = os.path.basename(os.path.normpath(path))

    if not name or name == '.':
        return 'project'

    return name


# =========================
# PROJECT TYPE
# =========================


def detect_project_type(root):
    if os.path.exists(os.path.join(root, 'package.json')):
        return 'Node.js'

    if os.path.exists(os.path.join(root, 'requirements.txt')):
        return 'Python'

    if os.path.exists(os.path.join(root, 'composer.json')):
        return 'PHP'

    return 'Unknown'


# =========================
# DETECT LIBRARIES
# =========================


def detect_libraries(root):
    libs = []

    package_json = os.path.join(root, 'package.json')

    if os.path.exists(package_json):
        try:
            with open(package_json, 'r', encoding='utf-8') as f:
                content = f.read()

            patterns = {
                'Baileys': '@whiskeysockets/baileys',
                'Axios': 'axios',
                'Sharp': 'sharp',
                'Express': 'express',
                'Gemini': 'google-generativeai'
            }

            for label, token in patterns.items():
                if token in content:
                    libs.append(label)

        except:
            pass

    return libs


# =========================
# TREE STRUCTURE
# =========================


def build_tree(root_path):
    lines = []

    def walk(dir_path, prefix=''):
        try:
            items = sorted(os.listdir(dir_path))
        except:
            return

        items = [
            i for i in items
            if i not in IGNORE_DIRS
            and i not in IGNORE_FILES
            and not i.endswith('_scan.md')
        ]

        folders = []
        files = []

        for item in items:
            full = os.path.join(dir_path, item)

            if os.path.isdir(full):
                folders.append(item)
            else:
                files.append(item)

        for folder in folders:
            full = os.path.join(dir_path, folder)
            lines.append(f'{prefix}📁 {folder}/')
            walk(full, prefix + '│   ')

        for file in files:
            lines.append(f'{prefix}├── {file}')

    root_name = get_project_name(root_path)
    lines.append(f'📁 {root_name}/')

    walk(root_path)

    return '\n'.join(lines)


# =========================
# DETECT COMMANDS
# =========================


def detect_commands(content):
    commands = set()

    patterns = [
        r"case ['\"](.*?)['\"]",
        r"cmd:\s*\[(.*?)\]",
        r"commands?:\s*\[(.*?)\]"
    ]

    for pattern in patterns:
        matches = re.findall(pattern, content)

        for match in matches:
            commands.add(match)

    return list(commands)


# =========================
# IMPORT MAP
# =========================


def detect_imports(content):
    imports = []

    patterns = [
        r"import .* from ['\"](.*?)['\"]",
        r"require\(['\"](.*?)['\"]\)"
    ]

    for pattern in patterns:
        matches = re.findall(pattern, content)
        imports.extend(matches)

    return imports


# =========================
# FILE COLLECTION
# =========================


def collect_files(root_path):
    files_data = []

    for root, dirs, files in os.walk(root_path):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for file in files:
            if file in IGNORE_FILES:
                continue

            if file.endswith('_scan.md'):
                continue

            ext = os.path.splitext(file)[1]

            if ext not in TEXT_EXTENSIONS:
                continue

            full_path = os.path.join(root, file)

            try:
                size = os.path.getsize(full_path)

                if size > MAX_FILE_SIZE:
                    continue

            except:
                continue

            try:
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

            except:
                content = '[ERRO AO LER ARQUIVO]'

            rel_path = os.path.relpath(full_path, root_path)
            imports = detect_imports(content)
            commands = detect_commands(content)

            files_data.append({
                'path': rel_path,
                'content': content,
                'imports': imports,
                'commands': commands,
                'ext': ext,
                'size': len(content)
            })

    return files_data


# =========================
# STATS
# =========================


def generate_stats(files):
    stats = {}

    for file in files:
        ext = file['ext']
        stats[ext] = stats.get(ext, 0) + 1

    return stats


# =========================
# GENERATE MARKDOWN
# =========================


def generate_md(root_path):
    now = datetime.now()

    project_name = get_project_name(root_path)
    project_type = detect_project_type(root_path)
    libraries = detect_libraries(root_path)

    tree = build_tree(root_path)
    files = collect_files(root_path)
    stats = generate_stats(files)

    md = []

    md.append(f'# 📦 Project Scan: {project_name}\n')
    md.append(f'Generated: {now}\n')

    md.append(f'## 🧠 Project Type\n\n{project_type}\n')

    if libraries:
        md.append('## 📚 Libraries\n')

        for lib in libraries:
            md.append(f'- {lib}')

        md.append('')

    md.append('## 🌳 Project Structure\n')
    md.append('```')
    md.append(tree)
    md.append('```\n')

    important_found = []

    for file in files:
        base = os.path.basename(file['path'])

        if base in IMPORTANT_FILES:
            important_found.append(file['path'])

    if important_found:
        md.append('## ⭐ Important Files\n')

        for item in important_found:
            md.append(f'- {item}')

        md.append('')

    all_commands = []

    for file in files:
        all_commands.extend(file['commands'])

    all_commands = list(set(all_commands))

    if all_commands:
        md.append('## 🎮 Commands Detected\n')

        for cmd in all_commands:
            md.append(f'- {cmd}')

        md.append('')

    md.append('## 📊 Statistics\n')

    for ext, count in stats.items():
        md.append(f'- {ext}: {count} arquivos')

    md.append('')

    md.append(f'## 📜 Files ({len(files)} arquivos)\n')

    for file in files:
        path = file['path']
        content = file['content']
        imports = file['imports']
        ext = file['ext']

        lang = LANG_MAP.get(ext, '')

        md.append(f'\n### 📄 `{path}`\n')

        md.append(f'- Size: {file["size"]} chars')

        if imports:
            md.append('- Imports:')

            for imp in imports[:10]:
                md.append(f'  - {imp}')

        md.append('')

        md.append(f'```{lang}')

        if len(content) > 200000:
            md.append(content[:200000])
            md.append('\n\n[... ARQUIVO MUITO GRANDE TRUNCADO ...]')
        else:
            md.append(content)

        md.append('```')

    output_file = f'{project_name}_scan.md'

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))

    print(f'✔ Markdown gerado: {output_file}')


# =========================
# MAIN
# =========================


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else '.'

    print('🔍 Escaneando projeto...')

    generate_md(path)
