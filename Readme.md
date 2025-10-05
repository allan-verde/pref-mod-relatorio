# prefmod-relatorio

Relatórios e extração de Notas Fiscais (XML → JSON / Excel) para **Prefeitura Moderna**.  
Ferramenta minimalista para transformar o XML de movimento econômico em JSON fiel à estrutura original e em planilha (uma linha por nota) para análise.

---

## Requisitos

- Python 3.10+  
- `requirements.txt` (já incluído):  
  ```
  pandas>=1.5
  openpyxl>=3.0
  ```

---

## Instalação (rápido)
```bash
python -m venv .venv;.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\Activate.ps1
python -m pip install --user -r requirements.txt
python main.py
```

---

## Uso

### Execução padrão (raiz do projeto)
Coloque seus XMLs em `./xml/` e execute:
```bash
python main.py
```
Saída:
- `./saida/notas.json` — JSON com um item por arquivo XML.
- `./saida/notas_all.xlsx` — Excel com 1 linha por nota (se `pandas`/`openpyxl` instalados).
