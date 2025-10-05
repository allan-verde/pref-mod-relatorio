from __future__ import annotations
from pathlib import Path
import xml.etree.ElementTree as ET
import json
import logging
from typing import Any, Dict, List, Optional
from model import PrestadorModel
from excel_export import movements_from_file_items, build_selected_rows, to_excel

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger(__name__)

def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag

def element_to_value(elem: ET.Element) -> Optional[Any]:
    """
    Converte Element -> dict | str | None
    - atributos -> '@name'
    - folhas com texto -> str
    - nós vazios -> None
    - filhos com mesma tag -> list (deslista quando único)
    """
    node: Dict[str, Any] = {}
    for k, v in elem.attrib.items():
        node[f"@{strip_ns(k)}"] = v

    children = list(elem)
    if children:
        bucket: Dict[str, List[Any]] = {}
        for c in children:
            key = strip_ns(c.tag)
            val = element_to_value(c)
            bucket.setdefault(key, []).append(val)
        for k, lst in bucket.items():
            node[k] = lst if len(lst) > 1 else lst[0]
        return node or None
    else:
        text = (elem.text or "").strip()
        return text if text else None

def find_xml_files(xml_dir: Path) -> List[Path]:
    return sorted(xml_dir.rglob("*.xml"))

def _attach_meta_to_note_obj(note_obj: Any) -> Any:
    """
    Garante que note_obj será um dict e adiciona chave '_meta' com avisos/erros vazios.
    - se note_obj for dict: injeta '_meta'
    - se for str/None/num: transforma em {'#text': <valor>, '_meta': {...}}
    Retorna o objeto atualizado (mutated or new).
    """
    meta = {"avisos": [], "erros": []}
    if isinstance(note_obj, dict):
        # inserir sem sobrescrever se existir
        if "_meta" not in note_obj:
            note_obj["_meta"] = meta
        else:
            # garantir chaves
            note_obj["_meta"].setdefault("avisos", [])
            note_obj["_meta"].setdefault("erros", [])
        return note_obj
    else:
        # transformar folha em dict mantendo valor original
        return {"#text": note_obj, "_meta": meta}

def _walk_and_attach_periodos(root_dict: Dict[str, Any], file_issues: Dict[str, List[str]]) -> None:
    """
    Procura por 'periodos' -> 'periodo' -> 'nota' dentro do root_dict (in-place).
    Para cada nota encontrada (cada elemento da lista 'nota'), anexa '_meta'.
    Registra avisos/erros em file_issues se a estrutura estiver fora do esperado.
    """
    if not isinstance(root_dict, dict):
        file_issues["erros"].append("root não é um dict; impossível procurar periodos")
        return

    # localizar a chave 'periodos' (pode estar diretamente no root)
    # Varre todas as chaves do root à procura da chave 'periodos' (case-sensitive conforme parser)
    if "periodos" not in root_dict:
        # aviso: sem periodos — registrar e sair
        file_issues["avisos"].append("chave 'periodos' não encontrada no root")
        return

    periodos_container = root_dict.get("periodos")
    if not isinstance(periodos_container, dict):
        file_issues["erros"].append("periodos presente mas não é um objeto/dict")
        return

    periodo_value = periodos_container.get("periodo")
    if periodo_value is None:
        file_issues["avisos"].append("'periodo' não encontrado dentro de 'periodos'")
        return

    if not isinstance(periodo_value, list):
        file_issues["erros"].append("'periodo' existe mas não é uma lista")
        return

    # iterar cada periodo (espera-se dict)
    for p_idx, periodo in enumerate(periodo_value):
        if not isinstance(periodo, dict):
            file_issues["erros"].append(f"periodo[{p_idx}] não é um dict; pulando")
            continue
        notas = periodo.get("nota")
        if notas is None:
            # sem notas neste periodo — apenas registrar aviso
            file_issues["avisos"].append(f"periodo[{p_idx}] não contém 'nota'")
            continue
        if not isinstance(notas, list):
            file_issues["erros"].append(f"periodo[{p_idx}].nota não é lista")
            continue
        # para cada nota na lista, anexar _meta (in-place)
        for n_idx, nota in enumerate(notas):
            try:
                notas[n_idx] = _attach_meta_to_note_obj(nota)
            except Exception as e:
                # registrar erro, mas continuar
                file_issues["erros"].append(f"erro anexando _meta em periodo[{p_idx}].nota[{n_idx}]: {e}")

def process_file(xml_file: Path) -> Dict[str, Any]:
    """
    Processa um arquivo XML e devolve UM objeto (dict) que será um item na lista final.
    O objeto contém a estrutura fiel do XML (root_tag -> conteúdo), com _meta adicionado em cada nota.
    Também inclui '_file_meta' com avisos/erros do arquivo.
    """
    file_obj: Dict[str, Any] = {}
    file_meta = {"avisos": [], "erros": []}
    try:
        tree = ET.parse(str(xml_file))
        root_el = tree.getroot()
    except Exception as e:
        log.error("falha parsing %s: %s", xml_file.name, e)
        return {
            "arquivo": xml_file.name,
            "_file_meta": {"avisos": [], "erros": [f"falha parsing: {e}"]},
        }

    root_tag = strip_ns(root_el.tag)
    root_value = element_to_value(root_el)
    # manter a estrutura fiel com a tag raiz
    file_obj[root_tag] = root_value

    # tentar validar prestador (opcional, sem sobrescrever dados) — registra problema se falhar
    prest_raw = None
    try:
        if isinstance(root_value, dict):
            prest_raw = root_value.get("prestador")
        if prest_raw is not None:
            try:
                # validação apenas — não altera prest_raw no file_obj
                PrestadorModel.from_dict(prest_raw)
            except Exception as ve:
                file_meta["erros"].append(f"validação prestador falhou: {ve}")
    except Exception as e:
        file_meta["erros"].append(f"erro verificando prestador: {e}")

    # anexar _meta em cada nota encontrado (in-place)
    try:
        # buscar periodos dentro do valor da raiz (in-place)
        if isinstance(file_obj[root_tag], dict):
            _walk_and_attach_periodos(file_obj[root_tag], file_meta)
        else:
            file_meta["avisos"].append("root_value não é dict; pulando procura por periodos")
    except Exception as e:
        file_meta["erros"].append(f"erro durante anexação de metas nas notas: {e}")

    # adicionar nome do arquivo para referência (não é 'origem_arquivo' pedida antes; é somente info)
    file_obj["_file_meta"] = {"avisos": file_meta["avisos"] or None, "erros": file_meta["erros"] or None, "arquivo": xml_file.name}

    return file_obj

def main(xml_dir: Optional[str] = None, out_file: Optional[str] = None) -> List[Dict[str, Any]]:
    try:
        root = Path(__file__).parent.resolve()
    except NameError:
        root = Path.cwd().resolve()
    xml_path = Path(xml_dir) if xml_dir else (root / "xml")
    out_path = Path(out_file) if out_file else (root / "saida" / "notas.json")

    log.info("Iniciando. XML dir=%s  ->  saída=%s", xml_path, out_path)

    if not xml_path.exists():
        log.error("pasta xml inexistente: %s", xml_path)
        return []

    files = find_xml_files(xml_path)
    log.info("Arquivos XML encontrados: %d", len(files))

    payload: List[Dict[str, Any]] = []
    for idx, f in enumerate(files, start=1):
        log.info("(%d/%d) %s", idx, len(files), f.name)
        obj = process_file(f)
        payload.append(obj)

    # salvar lista onde cada item é um arquivo
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    log.info("Concluído. JSON salvo em %s (arquivos processados=%d)", out_path, len(payload))

        # --- export Excel (opcional) ---
    try:
        # reconstrói instâncias MovimentoEconomicoModel a partir do payload (cada item = um arquivo)
        movs = movements_from_file_items(payload)

        # tenta extrair nomes dos arquivos para passar como metadata (opcional)
        file_names = []
        for it in payload:
            # procura _file_meta.arquivo se existir, senão tenta a primeira chave raiz
            fn = None
            if isinstance(it, dict):
                fm = it.get("_file_meta") or {}
                fn = fm.get("arquivo")
                if not fn:
                    # pegar a primeira chave não-underscore
                    for k in it.keys():
                        if not k.startswith("_"):
                            fn = f"{k}"
                            break
            file_names.append(fn)

        excel_path = out_path.parent / "notas_all.xlsx"

        rows = build_selected_rows(movs, file_name_per_mov=file_names)

        rows = build_selected_rows(movs, file_name_per_mov=file_names)
        to_excel(rows, Path("saida/relatorio_notas.xlsx"))

        # export_movements_to_excel(movs, excel_path, file_name_per_mov=file_names)
        log.info("Excel gerado: %s", excel_path)
    except Exception as e:
        log.exception("Falha ao gerar Excel: %s", e)

    return payload


if __name__ == "__main__":
    main()
