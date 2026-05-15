🚀 Como Criar um Comando Global no Termux
Ideal para:
• análise de projetos
• geração de contexto para IA
• documentação automática
• scanners de código
• automação no Termux

Esse tutorial mostra como transformar um script em um comando global, funcionando em qualquer pasta do sistema.

Exemplo:

scan-ai

---

📁 1. Criar a pasta do projeto

mkdir -p ~/mdprojeto

---

📄 2. Criar o script Python

nano ~/mdprojeto/mdnatocompleto.py

Cole seu código Python dentro do arquivo e salve.

---

⚡ 3. Criar o comando global

Agora crie o comando global:

nano $PREFIX/bin/scan-ai

Cole isso:

#!/data/data/com.termux/files/usr/bin/bash

python ~/mdprojeto/mdnatocompleto.py .

echo ""
echo "Arquivo gerado:"
ls *_scan.md 2>/dev/null || echo "Nenhum scan encontrado"

---

🔓 4. Dar permissão de execução

chmod +x $PREFIX/bin/scan-ai

---

🔄 5. Atualizar o cache do shell

hash -r

---

✅ 6. Usar em qualquer pasta

Entre na pasta do projeto:

cd ~/BotBv1

Execute:

scan-ai

---

📦 Como funciona?

O Termux procura comandos globais dentro de:

$PREFIX/bin

Tudo que estiver lá e tiver permissão "+x" vira um comando executável do sistema.

---

🧠 Explicando o script

Shebang

#!/data/data/com.termux/files/usr/bin/bash

Define que o comando será executado usando Bash.

---

Executar o Python

python ~/mdprojeto/mdnatocompleto.py .

Executa o scanner na pasta atual (".").

---

Mostrar arquivo gerado

ls *_scan.md

Lista os arquivos de scan gerados.

---

🔍 Descobrir onde o comando está instalado

type scan-ai

Exemplo:

scan-ai is /data/data/com.termux/files/usr/bin/scan-ai

---

🚀 Resultado Final

Agora você possui um comando global funcionando em qualquer pasta:

scan-ai
