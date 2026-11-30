"""Modelo formal e validação de Autômato Finito Determinístico (AFD).

Representa a 5-tupla formal M = (Q, Σ, δ, q0, F), onde:
- Q  (estados): conjunto finito de estados
- Σ  (alfabeto): conjunto finito de símbolos de entrada
- δ  (transicoes): função de transição determinística (Q × Σ → Q)
- q0 (estado_inicial): estado inicial (q0 ∈ Q)
- F  (estados_finais): conjunto de estados de aceitação (F ⊆ Q)
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from .excecoes import ArquivoInvalidoError, EspecificacaoInvalidaError


@dataclass(frozen=True)
class AutomatoAFD:
    """Representação imutável e validada de um AFD."""

    nome: str
    descricao: str
    estados: tuple[str, ...]
    alfabeto: tuple[str, ...]
    estado_inicial: str
    estados_finais: frozenset[str]
    # Mapeamento: estado_origem -> {simbolo: estado_destino}
    transicoes: dict[str, dict[str, str]]

    def proximo_estado(self, estado: str, simbolo: str) -> str | None:
        """Retorna o próximo estado δ(estado, simbolo), ou None se indefinido."""
        return self.transicoes.get(estado, {}).get(simbolo)

    def resumo_formal(self) -> str:
        """Retorna a 5-tupla resumida para exibição."""
        q_fmt = ", ".join(self.estados)
        sigma_fmt = ", ".join(self.alfabeto)
        finais_ord = [e for e in self.estados if e in self.estados_finais]
        f_fmt = ", ".join(finais_ord) or "∅"
        return f"Q = {{{q_fmt}}}   •   Σ = {{{sigma_fmt}}}   •   q₀ = {self.estado_inicial}   •   F = {{{f_fmt}}}"


def carregar_automato_arquivo(caminho: str | Path) -> AutomatoAFD:
    """Lê um arquivo JSON do disco e retorna um AutomatoAFD validado."""
    path = Path(caminho)
    if not path.exists():
        raise ArquivoInvalidoError(f"Arquivo não encontrado: '{path}'.")
    if not path.is_file():
        raise ArquivoInvalidoError(f"O caminho informado não é um arquivo: '{path}'.")

    try:
        conteudo = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ArquivoInvalidoError(
            f"Não foi possível ler '{path.name}' como texto UTF-8 válido."
        ) from exc
    except OSError as exc:
        raise ArquivoInvalidoError(f"Erro ao acessar '{path.name}': {exc}") from exc

    if not conteudo.strip():
        raise ArquivoInvalidoError(f"O arquivo '{path.name}' está vazio.")

    try:
        dados = json.loads(conteudo)
    except json.JSONDecodeError as exc:
        raise ArquivoInvalidoError(
            f"JSON malformado em '{path.name}' (linha {exc.lineno}, coluna {exc.colno}): {exc.msg}"
        ) from exc

    return criar_afd_de_dict(dados, nome_padrao=path.stem)


def criar_afd_de_dict(dados: Any, nome_padrao: str = "AFD") -> AutomatoAFD:
    """Valida um dicionário JSON e constrói um AutomatoAFD."""
    if not isinstance(dados, dict):
        raise EspecificacaoInvalidaError(
            "A especificação do AFD deve ser um objeto JSON (dicionário)."
        )

    campos_obrigatorios = (
        "estados",
        "alfabeto",
        "transicoes",
        "estado_inicial",
        "estados_finais",
    )
    ausentes = [c for c in campos_obrigatorios if c not in dados]
    if ausentes:
        raise EspecificacaoInvalidaError(
            f"Campos obrigatórios ausentes: {', '.join(ausentes)}."
        )

    nome = str(dados.get("nome", nome_padrao)).strip() or nome_padrao
    descricao = str(dados.get("descricao", "")).strip()

    # Validação de Q (estados)
    estados_raw = dados["estados"]
    if not isinstance(estados_raw, list) or not estados_raw:
        raise EspecificacaoInvalidaError(
            "O campo 'estados' deve ser uma lista não vazia de nomes de estados."
        )
    estados: list[str] = []
    for item in estados_raw:
        if not isinstance(item, str) or not item.strip():
            raise EspecificacaoInvalidaError(
                f"Estado inválido em 'estados': {item!r}. Use textos não vazios."
            )
        estado = item.strip()
        if estado in estados:
            raise EspecificacaoInvalidaError(f"Estado duplicado em 'estados': '{estado}'.")
        estados.append(estado)
    conjunto_estados = set(estados)

    # Validação de Σ (alfabeto)
    alfabeto_raw = dados["alfabeto"]
    if not isinstance(alfabeto_raw, list) or not alfabeto_raw:
        raise EspecificacaoInvalidaError(
            "O campo 'alfabeto' deve ser uma lista não vazia de símbolos."
        )
    alfabeto: list[str] = []
    for item in alfabeto_raw:
        if not isinstance(item, str) or len(item) != 1:
            raise EspecificacaoInvalidaError(
                f"Símbolo inválido no alfabeto: {item!r}. Cada símbolo deve ter 1 caractere."
            )
        if item in alfabeto:
            raise EspecificacaoInvalidaError(f"Símbolo duplicado no alfabeto: '{item}'.")
        alfabeto.append(item)
    conjunto_alfabeto = set(alfabeto)

    # Validação de q0 (estado inicial)
    estado_inicial = dados["estado_inicial"]
    if not isinstance(estado_inicial, str) or estado_inicial not in conjunto_estados:
        raise EspecificacaoInvalidaError(
            f"Estado inicial '{estado_inicial}' não pertence ao conjunto de estados."
        )

    # Validação de F (estados finais)
    finais_raw = dados["estados_finais"]
    if not isinstance(finais_raw, list):
        raise EspecificacaoInvalidaError("O campo 'estados_finais' deve ser uma lista.")
    estados_finais: set[str] = set()
    for item in finais_raw:
        if not isinstance(item, str) or item not in conjunto_estados:
            raise EspecificacaoInvalidaError(
                f"Estado final '{item}' não pertence ao conjunto de estados."
            )
        estados_finais.add(item)

    # Validação de δ (função de transição determinística)
    transicoes_raw = dados["transicoes"]
    if not isinstance(transicoes_raw, dict):
        raise EspecificacaoInvalidaError(
            "O campo 'transicoes' deve ser um objeto JSON no formato {estado: {simbolo: destino}}."
        )

    transicoes: dict[str, dict[str, str]] = {e: {} for e in estados}
    for origem, mapa_simbolos in transicoes_raw.items():
        if origem not in conjunto_estados:
            raise EspecificacaoInvalidaError(
                f"Estado de origem '{origem}' em 'transicoes' não existe em 'estados'."
            )
        if not isinstance(mapa_simbolos, dict):
            raise EspecificacaoInvalidaError(
                f"As transições de '{origem}' devem ser um objeto {{simbolo: destino}}."
            )

        for simbolo, destino in mapa_simbolos.items():
            if simbolo not in conjunto_alfabeto:
                raise EspecificacaoInvalidaError(
                    f"Símbolo '{simbolo}' na transição de '{origem}' não pertence ao alfabeto."
                )
            if not isinstance(destino, str):
                raise EspecificacaoInvalidaError(
                    f"Destino inválido em ({origem}, '{simbolo}'): em um AFD cada transição leva a apenas 1 estado (texto)."
                )
            if destino not in conjunto_estados:
                raise EspecificacaoInvalidaError(
                    f"Estado de destino '{destino}' em ({origem}, '{simbolo}') não existe em 'estados'."
                )
            transicoes[origem][simbolo] = destino

    return AutomatoAFD(
        nome=nome,
        descricao=descricao,
        estados=tuple(estados),
        alfabeto=tuple(alfabeto),
        estado_inicial=estado_inicial,
        estados_finais=frozenset(estados_finais),
        transicoes=transicoes,
    )
