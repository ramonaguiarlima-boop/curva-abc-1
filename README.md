# Curva ABC — Adorlan + Palexis

Aplicação web para iPad/Edge. O usuário seleciona diretamente um arquivo `.xlsb` pelo app Arquivos/iCloud Drive.

## Rodar localmente
1. `python -m venv .venv`
2. Ative o ambiente virtual.
3. `pip install -r requirements.txt`
4. `python app.py`
5. Abra `http://localhost:5000`

## Publicar
Pode ser publicada em Render, Railway ou outro serviço que execute Python. O navegador continuará permitindo selecionar o `.xlsb` pelo botão de upload.

## Funcionalidades
- Upload XLSB
- Leitura das abas Adorlan e Palexis
- Período da Linha 1
- Curva ABC
- Filtros Categoria, Setor CRM, Setor Brick, Marca e Médico/CRM
- Prescrições por marca
- Market Share
- Clique no médico para detalhar; clique novamente para voltar ao total
