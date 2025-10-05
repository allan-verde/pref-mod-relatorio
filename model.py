from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class EnderecoModel:
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    cep: Optional[str] = None
    bairro: Optional[str] = None
    edificio: Optional[str] = None
    apto_loja: Optional[str] = None
    ibge_cidade: Optional[str] = None
    cidade: Optional[str] = None
    uf: Optional[str] = None

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]):
        if not d:
            return cls()
        return cls(
            logradouro=d.get("logradouro"),
            numero=d.get("numero"),
            cep=d.get("cep"),
            bairro=d.get("bairro"),
            edificio=d.get("edificio"),
            apto_loja=d.get("apto_loja"),
            ibge_cidade=d.get("ibge_cidade"),
            cidade=d.get("cidade"),
            uf=d.get("uf"),
        )

    def as_dict(self):
        return {
            "logradouro": self.logradouro,
            "numero": self.numero,
            "cep": self.cep,
            "bairro": self.bairro,
            "edificio": self.edificio,
            "apto_loja": self.apto_loja,
            "ibge_cidade": self.ibge_cidade,
            "cidade": self.cidade,
            "uf": self.uf,
        }


@dataclass
class PessoaBaseModel:
    tipo_pessoa: Optional[str] = None
    nome: Optional[str] = None
    razao_social: Optional[str] = None
    cmc: Optional[str] = None
    inscricao_estadual: Optional[str] = None
    cpf_cnpj: Optional[str] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    endereco: Optional[EnderecoModel] = None

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]):
        if not d:
            return cls()
        return cls(
            tipo_pessoa=d.get("tipo_pessoa"),
            nome=d.get("nome"),
            razao_social=d.get("razao_social"),
            cmc=d.get("cmc"),
            inscricao_estadual=d.get("inscricao_estadual"),
            cpf_cnpj=d.get("cpf_cnpj"),
            email=d.get("email"),
            telefone=d.get("telefone"),
            endereco=EnderecoModel.from_dict(d.get("endereco"))
        )

    def as_dict(self):
        return {
            "tipo_pessoa": self.tipo_pessoa,
            "nome": self.nome,
            "razao_social": self.razao_social,
            "cmc": self.cmc,
            "inscricao_estadual": self.inscricao_estadual,
            "cpf_cnpj": self.cpf_cnpj,
            "email": self.email,
            "telefone": self.telefone,
            "endereco": self.endereco.as_dict() if self.endereco is not None else None
        }


@dataclass
class PrestadorModel(PessoaBaseModel):
    """Herda tudo de PessoaBase — extensível se quiser campos específicos."""
    pass


@dataclass
class TomadorModel(PessoaBaseModel):
    """Herda tudo de PessoaBase — extensível se quiser campos específicos."""
    pass


@dataclass
class NotaModel:
    numero: Optional[str] = None    # atributo @numero
    serie: Optional[str] = None     # atributo @serie
    rps: Optional[Any] = None
    tipo_nota: Optional[str] = None
    data_emissao: Optional[str] = None
    isento: Optional[str] = None
    simples_nacional: Optional[str] = None
    codigo_atividade: Optional[str] = None
    cnae_atividade: Optional[str] = None
    nome_atividade: Optional[str] = None
    ibge_cidade_prestacao: Optional[str] = None
    cidade_prestacao: Optional[str] = None
    base_calculo: Optional[str] = None
    valor_aliquota: Optional[str] = None
    valor_nota: Optional[str] = None
    valor_iss: Optional[str] = None
    valor_ir: Optional[str] = None
    valor_pis: Optional[str] = None
    valor_cofins: Optional[str] = None
    valor_inss: Optional[str] = None
    valor_csll: Optional[str] = None
    valor_deducoes: Optional[str] = None
    valor_outras_deducoes: Optional[str] = None
    valor_desconto_condicionado: Optional[str] = None
    valor_desconto_incondicionado: Optional[str] = None
    valor_taxa_turismo: Optional[str] = None
    valor_deducao_salao_parceiro: Optional[str] = None
    valor_liquido: Optional[str] = None
    tomador: Optional["TomadorModel"] = None

    @staticmethod
    def _unwrap_text(v: Any) -> Any:
        """Se o parser deixou {'#text': 'x'} retorna 'x'; senão retorna v."""
        if isinstance(v, dict) and "#text" in v and len(v) == 1:
            return v["#text"]
        return v

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]):
        if not d:
            return cls()
        # auxiliares para buscar chaves (atributos ou tags)
        def g(*keys):
            for k in keys:
                if k in d and d[k] is not None:
                    return cls._unwrap_text(d[k])
            return None

        numero = g("@numero", "numero")
        serie = g("@serie", "serie")
        rps = cls._unwrap_text(d.get("rps"))
        tipo_nota = g("tipo_nota", "tipo", "natureza")
        data_emissao = g("data_emissao", "emissao", "dhemi")
        isento = g("isento")
        simples_nacional = g("simples_nacional")
        codigo_atividade = g("codigo_atividade")
        cnae_atividade = g("cnae_atividade")
        nome_atividade = g("nome_atividade")
        ibge_cidade_prestacao = g("ibge_cidade_prestacao")
        cidade_prestacao = g("cidade_prestacao")
        base_calculo = g("base_calculo")
        valor_aliquota = g("valor_aliquota")
        valor_nota = g("valor_nota", "vNF", "valor_total")
        valor_iss = g("valor_iss")
        valor_ir = g("valor_ir")
        valor_pis = g("valor_pis")
        valor_cofins = g("valor_cofins")
        valor_inss = g("valor_inss")
        valor_csll = g("valor_csll")
        valor_deducoes = g("valor_deducoes")
        valor_outras_deducoes = g("valor_outras_deducoes")
        valor_desconto_condicionado = g("valor_desconto_condicionado")
        valor_desconto_incondicionado = g("valor_desconto_incondicionado")
        valor_taxa_turismo = g("valor_taxa_turismo")
        valor_deducao_salao_parceiro = g("valor_deducao_salao_parceiro")
        valor_liquido = g("valor_liquido")
        tomador = TomadorModel.from_dict(d.get("tomador"))

        return cls(
            numero=numero,
            serie=serie,
            rps=rps,
            tipo_nota=tipo_nota,
            data_emissao=data_emissao,
            isento=isento,
            simples_nacional=simples_nacional,
            codigo_atividade=codigo_atividade,
            cnae_atividade=cnae_atividade,
            nome_atividade=nome_atividade,
            ibge_cidade_prestacao=ibge_cidade_prestacao,
            cidade_prestacao=cidade_prestacao,
            base_calculo=base_calculo,
            valor_aliquota=valor_aliquota,
            valor_nota=valor_nota,
            valor_iss=valor_iss,
            valor_ir=valor_ir,
            valor_pis=valor_pis,
            valor_cofins=valor_cofins,
            valor_inss=valor_inss,
            valor_csll=valor_csll,
            valor_deducoes=valor_deducoes,
            valor_outras_deducoes=valor_outras_deducoes,
            valor_desconto_condicionado=valor_desconto_condicionado,
            valor_desconto_incondicionado=valor_desconto_incondicionado,
            valor_taxa_turismo=valor_taxa_turismo,
            valor_deducao_salao_parceiro=valor_deducao_salao_parceiro,
            valor_liquido=valor_liquido,
            tomador=tomador
        )

    def as_dict(self) -> Dict[str, Any]:
        return {
            "@numero": self.numero,
            "@serie": self.serie,
            "rps": self.rps if self.rps is not None else None,
            "tipo_nota": self.tipo_nota,
            "data_emissao": self.data_emissao,
            "isento": self.isento,
            "simples_nacional": self.simples_nacional,
            "codigo_atividade": self.codigo_atividade,
            "cnae_atividade": self.cnae_atividade,
            "nome_atividade": self.nome_atividade,
            "ibge_cidade_prestacao": self.ibge_cidade_prestacao,
            "cidade_prestacao": self.cidade_prestacao,
            "base_calculo": self.base_calculo,
            "valor_aliquota": self.valor_aliquota,
            "valor_nota": self.valor_nota,
            "valor_iss": self.valor_iss,
            "valor_ir": self.valor_ir,
            "valor_pis": self.valor_pis,
            "valor_cofins": self.valor_cofins,
            "valor_inss": self.valor_inss,
            "valor_csll": self.valor_csll,
            "valor_deducoes": self.valor_deducoes,
            "valor_outras_deducoes": self.valor_outras_deducoes,
            "valor_desconto_condicionado": self.valor_desconto_condicionado,
            "valor_desconto_incondicionado": self.valor_desconto_incondicionado,
            "valor_taxa_turismo": self.valor_taxa_turismo,
            "valor_deducao_salao_parceiro": self.valor_deducao_salao_parceiro,
            "valor_liquido": self.valor_liquido,
            "tomador": self.tomador.as_dict() if self.tomador is not None else None
        }


@dataclass
class PeriodoModel:
    ano: Optional[str] = None
    mes: Optional[str] = None
    nota: List[NotaModel] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]):
        if not d:
            return cls()  # retorna Periodo com lista de notas vazia
        # aceita atributos com ou sem '@'
        ano = d.get("@ano") or d.get("ano")
        mes = d.get("@mes") or d.get("mes")

        notas_raw = d.get("nota")
        if notas_raw is None:
            notas_list: List[NotaModel] = []
        elif isinstance(notas_raw, list):
            notas_list = [NotaModel.from_dict(n) for n in notas_raw]
        else:
            raise ValueError("PeriodoModel.from_dict: campo 'nota' deve ser uma lista")

        return cls(ano=ano, mes=mes, nota=notas_list)

    def as_dict(self):
        return {
            "@ano": self.ano,
            "@mes": self.mes,
            "nota": [n.as_dict() for n in self.nota] if self.nota is not None else []
        }


@dataclass
class PeriodosModel:
    periodo: List[PeriodoModel] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]):
        """
        Recebe o dicionário que representa o nó 'periodos' ou diretamente um container que tenha 'periodo'.
        Garante que `periodo` será sempre uma lista de Periodo.
        """
        if not d:
            return cls()
        
        if not isinstance(d, dict):
            raise ValueError("PeriodosModel.from_dict: esperado dict ou None")

        periodo_container = d["periodo"]

        if periodo_container is None:
            return cls()

        if isinstance(periodo_container, list):
            periodos_list = [PeriodoModel.from_dict(p) for p in periodo_container]
            return cls(periodo=periodos_list)

        # caso tolerante: único periodo representado como dict -> transformar em lista
        if isinstance(periodo_container, dict):
            return cls(periodo=[PeriodoModel.from_dict(periodo_container)])
        
        raise ValueError("PeriodosModel.from_dict: 'periodo' deve ser lista ou dict (único periodo)")


    def as_dict(self):
        return {
            "periodo": [p.as_dict() for p in self.periodo]
        }

@dataclass
class MovimentoEconomicoModel:
    filtro: Optional[str] = None
    usuario_geracao: Optional[str] = None
    data_geracao: Optional[str] = None
    prefeitura: Optional[str] = None
    prestador: PrestadorModel = field(default_factory=PrestadorModel)
    periodos: PeriodosModel = field(default_factory=PeriodosModel)

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]):
        """
        Constrói MovimentoEconomico a partir do dict do parser.
        - aceita keys simples: 'filtro', 'usuario_geracao', 'data_geracao', 'prefeitura'
        - mapeia 'prestador' -> Prestador.from_dict(...)
        - mapeia 'periodos' -> Periodos.from_dict(...) (MVP: pode lançar ValueError se formato incorreto)
        """
        if not d:
            return cls()

        if not isinstance(d, dict):
            raise ValueError("MovimentoEconomicoModel.from_dict: esperado dict")

        filtro = d.get("filtro")
        usuario_geracao = d.get("usuario_geracao")
        data_geracao = d.get("data_geracao")
        prefeitura = d.get("prefeitura")

        prestador_raw = d.get("prestador")
        prestador = PrestadorModel.from_dict(prestador_raw)

        periodos_raw = d.get("periodos") or d.get("periodo") or d.get("periodos_container")
        periodos = PeriodosModel.from_dict(periodos_raw if periodos_raw is not None else d.get("periodo") or d.get("periodos"))

        return cls(
            filtro=filtro,
            usuario_geracao=usuario_geracao,
            data_geracao=data_geracao,
            prefeitura=prefeitura,
            prestador=prestador,
            periodos=periodos
        )

    def as_dict(self):
        return {
            "filtro": self.filtro,
            "usuario_geracao": self.usuario_geracao,
            "data_geracao": self.data_geracao,
            "prefeitura": self.prefeitura,
            "prestador": self.prestador.as_dict() if self.prestador is not None else None,
            "periodos": self.periodos.as_dict() if self.periodos is not None else {"periodo": []}
        }
