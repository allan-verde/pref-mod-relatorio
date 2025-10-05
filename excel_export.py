# excel_export.py
from __future__ import annotations
from pathlib import Path
import json
from typing import Any, Dict, List, Optional
import logging

log = logging.getLogger(__name__)

# import dos seus modelos (ajuste o caminho se necessário)
from model import (
    MovimentoEconomicoModel,
    PeriodoModel,
    PeriodosModel,
    NotaModel,
    PrestadorModel,
    TomadorModel,
    EnderecoModel,
)

# ---------- Flatten helpers ----------
def _safe(v: Any) -> Optional[Any]:
  if v is None:
    return None
  return v

def _prefix_dict(prefix: str, d: Optional[Dict[str, Any]]) -> Dict[str, Any]:
  out: Dict[str, Any] = {}
  if not d:
    return out
  for k, v in d.items():
    out[f"{prefix}{k}"] = v
  return out

def _endereco_to_flat(prefix: str, end: Optional[EnderecoModel]) -> Dict[str, Any]:
    if not end:
        return {f"{prefix}{k}": None for k in ("logradouro","numero","cep","bairro","edificio","apto_loja","ibge_cidade","cidade","uf")}
    return {
        f"{prefix}logradouro": _safe(end.logradouro),
        f"{prefix}numero": _safe(end.numero),
        f"{prefix}cep": _safe(end.cep),
        f"{prefix}bairro": _safe(end.bairro),
        f"{prefix}edificio": _safe(end.edificio),
        f"{prefix}apto_loja": _safe(end.apto_loja),
        f"{prefix}ibge_cidade": _safe(end.ibge_cidade),
        f"{prefix}cidade": _safe(end.cidade),
        f"{prefix}uf": _safe(end.uf),
    }

def _pessoa_to_flat(prefix: str, p: Optional[PrestadorModel|TomadorModel]) -> Dict[str, Any]:
    # prefix ex: 'prestador_' ou 'tomador_'
    if not p:
        keys = ("tipo_pessoa","nome","razao_social","cmc","inscricao_estadual","cpf_cnpj","email","telefone")
        return {f"{prefix}{k}": None for k in keys} | _endereco_to_flat(f"{prefix}endereco_", None)
    base = {
        f"{prefix}tipo_pessoa": _safe(p.tipo_pessoa),
        f"{prefix}nome": _safe(p.nome),
        f"{prefix}razao_social": _safe(p.razao_social),
        f"{prefix}cmc": _safe(p.cmc),
        f"{prefix}inscricao_estadual": _safe(p.inscricao_estadual),
        f"{prefix}cpf_cnpj": _safe(p.cpf_cnpj),
        f"{prefix}email": _safe(p.email),
        f"{prefix}telefone": _safe(p.telefone),
    }
    return base | _endereco_to_flat(f"{prefix}endereco_", p.endereco)

# ---------- Row builder ----------
def build_rows_from_movimento(mov: MovimentoEconomicoModel, file_name: Optional[str]=None) -> List[Dict[str, Any]]:
    """
    Retorna uma lista de dicionários (uma linha por nota) a partir do movimento.
    Inclui campos de movimento, prestador, periodo (ano/mes), nota (todos os campos) e tomador.
    """
    rows: List[Dict[str, Any]] = []
    mov_base = {
        "arquivo": file_name,
        "filtro": _safe(mov.filtro),
        "usuario_geracao": _safe(mov.usuario_geracao),
        "data_geracao": _safe(mov.data_geracao),
        "prefeitura": _safe(mov.prefeitura),
    }
    prest_flat = _pessoa_to_flat("prestador_", mov.prestador)

    # percorrer periodos/periodo/nota
    for periodo in mov.periodos.periodo:
        ano = _safe(periodo.ano)
        mes = _safe(periodo.mes)
        for nota in periodo.nota:
            # nota é instância de Nota
            nota_base = {
                "periodo_ano": ano,
                "periodo_mes": mes,
                "@numero": _safe(nota.numero),
                "@serie": _safe(nota.serie),
                "rps": _safe(nota.rps),
                "tipo_nota": _safe(nota.tipo_nota),
                "data_emissao": _safe(nota.data_emissao),
                "isento": _safe(nota.isento),
                "simples_nacional": _safe(nota.simples_nacional),
                "codigo_atividade": _safe(nota.codigo_atividade),
                "cnae_atividade": _safe(nota.cnae_atividade),
                "nome_atividade": _safe(nota.nome_atividade),
                "ibge_cidade_prestacao": _safe(nota.ibge_cidade_prestacao),
                "cidade_prestacao": _safe(nota.cidade_prestacao),
                "base_calculo": _safe(nota.base_calculo),
                "valor_aliquota": _safe(nota.valor_aliquota),
                "valor_nota": _safe(nota.valor_nota),
                "valor_iss": _safe(nota.valor_iss),
                "valor_ir": _safe(nota.valor_ir),
                "valor_pis": _safe(nota.valor_pis),
                "valor_cofins": _safe(nota.valor_cofins),
                "valor_inss": _safe(nota.valor_inss),
                "valor_csll": _safe(nota.valor_csll),
                "valor_deducoes": _safe(nota.valor_deducoes),
                "valor_outras_deducoes": _safe(nota.valor_outras_deducoes),
                "valor_desconto_condicionado": _safe(nota.valor_desconto_condicionado),
                "valor_desconto_incondicionado": _safe(nota.valor_desconto_incondicionado),
                "valor_taxa_turismo": _safe(nota.valor_taxa_turismo),
                "valor_deducao_salao_parceiro": _safe(nota.valor_deducao_salao_parceiro),
                "valor_liquido": _safe(nota.valor_liquido),
            }
            tom_flat = _pessoa_to_flat("tomador_", nota.tomador if nota.tomador is not None else None)
            # nota raw (para referência) - usar as_dict para confiança
            try:
                nota_raw = nota.as_dict()
            except Exception:
                nota_raw = None

            row = mov_base | prest_flat | nota_base | tom_flat | {"nota_raw": json.dumps(nota_raw, ensure_ascii=False)}
            rows.append(row)
    return rows

# ---------- Load from JSON (opcional) ----------
def movements_from_file_items(file_items: List[Dict[str, Any]]) -> List[MovimentoEconomicoModel]:
    """
    Recebe a lista gerada pelo main.py (cada item = um arquivo object).
    Tenta extrair o dict raiz e converter via MovimentoEconomicoModel.from_dict.
    Retorna lista de movimentos instanciados (ignora arquivos que não puder converter).
    """
    out: List[MovimentoEconomicoModel] = []
    for item in file_items:
        try:
            # identificar chave raiz (excluindo _file_meta)
            candidate_keys = [k for k in item.keys() if not k.startswith("_")]
            if not candidate_keys:
                log.warning("item sem chave de root, pulando")
                continue
            root_key = candidate_keys[0]
            root_dict = item.get(root_key)
            mov = MovimentoEconomicoModel.from_dict(root_dict)
            out.append(mov)
        except Exception as e:
            log.warning("falha convertendo arquivo a MovimentoEconomicoModel: %s", e)
    return out

# ---------- Excel / CSV export ----------
def to_excel(rows: List[Dict[str, Any]], out_path: Path) -> None:
    """
    Exporta rows para Excel; usa pandas if available, senão exporta CSV.
    """
    try:
        import pandas as pd
    except Exception:
        # fallback CSV
        log.warning("pandas não disponível — exportando CSV como fallback")
        import csv
        out_csv = out_path.with_suffix(".csv")
        if not rows:
            # criar arquivo vazio
            out_csv.write_text("")
            return
        keys = list(rows[0].keys())
        with out_csv.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            for r in rows:
                w.writerow({k: ("" if v is None else v) for k, v in r.items()})
        log.info("CSV salvo: %s", out_csv)
        return

    df = pd.DataFrame.from_records(rows)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(out_path, index=False)
    log.info("Excel salvo: %s (linhas=%d colunas=%d)", out_path, len(df.index), len(df.columns))

def build_selected_rows(movements: List[MovimentoEconomicoModel],
                        file_name_per_mov: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    Retorna uma linha por nota com somente os campos solicitados,
    usando exatamente os nomes de coluna conforme sua lista.
    """
    def _safe(v): 
        return None if v is None else v

    rows: List[Dict[str, Any]] = []
    for i, mov in enumerate(movements):
        file_name = file_name_per_mov[i] if file_name_per_mov and i < len(file_name_per_mov) else None
        prest = mov.prestador if mov and hasattr(mov, "prestador") else None
        for periodo in (mov.periodos.periodo if mov.periodos and mov.periodos.periodo else []):
            for nota in (periodo.nota if periodo and periodo.nota else []):
                tomador = nota.tomador if hasattr(nota, "tomador") else None

                row = {
                    # movimento_economico.prestador
                    "Prestador": _safe(prest.razao_social if prest else None),
                    "Prestador CNPJ/CPF": _safe(prest.cpf_cnpj if prest else None),

                    # movimento_economico.periodos.periodo.tomador
                    "Tomador": _safe(getattr(tomador, "razao_social", None)),
                    "Tomador CNPJ/CPF": _safe(getattr(tomador, "cpf_cnpj", None)),

                    # campos da nota (periodo/nota)
                    "Tipo Nota": _safe(getattr(nota, "tipo_nota", None)),
                    "Data Emissão": _safe(getattr(nota, "data_emissao", None)),
                    "CNAE": _safe(getattr(nota, "cnae_atividade", None)),
                    "Valor Nota": _safe(getattr(nota, "valor_nota", None)),
                    "Base Cálc.": _safe(getattr(nota, "base_calculo", None)),
                    "Valor Ali.": _safe(getattr(nota, "valor_aliquota", None)),
                    "Valor ISS": _safe(getattr(nota, "valor_iss", None)),
                    "Valor IR": _safe(getattr(nota, "valor_ir", None)),
                    "Valor Pis": _safe(getattr(nota, "valor_pis", None)),
                    "Valor Cofins": _safe(getattr(nota, "valor_cofins", None)),
                    "Valor INSS": _safe(getattr(nota, "valor_inss", None)),
                    "Valor CSLL": _safe(getattr(nota, "valor_csll", None)),
                    "Valor Líquido": _safe(getattr(nota, "valor_liquido", None))
                }
                rows.append(row)
    return rows

def export_movements_to_excel(movements: List[MovimentoEconomicoModel], out_path: Path, file_name_per_mov: Optional[List[str]] = None) -> None:
  all_rows: List[Dict[str, Any]] = []

  for idx, mov in enumerate(movements):
    fname = file_name_per_mov[idx] if file_name_per_mov and idx < len(file_name_per_mov) else None
    rows = build_rows_from_movimento(mov, file_name=fname)
    all_rows.extend(rows)
  to_excel(all_rows, out_path)
