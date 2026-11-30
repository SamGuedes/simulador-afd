"""Motor de simulação passo a passo para Autômato Finito Determinístico (AFD)."""

from __future__ import annotations

from dataclasses import dataclass

from .automato import AutomatoAFD
from .excecoes import SimboloInvalidoError


@dataclass(frozen=True)
class PassoSimulacao:
    """Representa um passo da execução do AFD."""

    indice: int  # 0 = início; 1..N = após cada símbolo lido
    posicao_fita: int  # Índice na fita (-1 no passo inicial)
    simbolo_lido: str | None  # None no passo inicial
    estado_origem: str | None
    estado_atual: str | None  # None se parou por transição indefinida
    resumo_curto: str  # Texto compacto para a lista de passos
    descricao: str  # Explicação detalhada do passo


@dataclass(frozen=True)
class ResultadoSimulacao:
    """Resultado completo de uma simulação de AFD sobre uma fita."""

    automato: AutomatoAFD
    entrada: str
    aceita: bool
    motivo: str
    passos: tuple[PassoSimulacao, ...]


def validar_entrada(automato: AutomatoAFD, entrada: str) -> None:
    """Garante que todos os símbolos da entrada pertencem ao alfabeto Σ."""
    alfabeto = set(automato.alfabeto)
    for idx, simbolo in enumerate(entrada):
        if simbolo not in alfabeto:
            raise SimboloInvalidoError(simbolo, idx, list(automato.alfabeto))


def simular(automato: AutomatoAFD, entrada: str) -> ResultadoSimulacao:
    """Executa o AFD sobre a sentença e retorna o histórico completo passo a passo."""
    validar_entrada(automato, entrada)

    estado_atual: str | None = automato.estado_inicial
    passos: list[PassoSimulacao] = [
        PassoSimulacao(
            indice=0,
            posicao_fita=-1,
            simbolo_lido=None,
            estado_origem=None,
            estado_atual=estado_atual,
            resumo_curto=f"0.  Início  →  {estado_atual}",
            descricao=f"Início no estado inicial {estado_atual}.",
        )
    ]

    parou_sem_transicao = False
    for pos, simbolo in enumerate(entrada):
        assert estado_atual is not None
        proximo = automato.proximo_estado(estado_atual, simbolo)

        if proximo is None:
            parou_sem_transicao = True
            passos.append(
                PassoSimulacao(
                    indice=pos + 1,
                    posicao_fita=pos,
                    simbolo_lido=simbolo,
                    estado_origem=estado_atual,
                    estado_atual=None,
                    resumo_curto=f"{pos + 1}.  '{simbolo}' :  {estado_atual} → ∅",
                    descricao=f"Sem transição definida para ({estado_atual}, '{simbolo}').",
                )
            )
            estado_atual = None
            break

        passos.append(
            PassoSimulacao(
                indice=pos + 1,
                posicao_fita=pos,
                simbolo_lido=simbolo,
                estado_origem=estado_atual,
                estado_atual=proximo,
                resumo_curto=f"{pos + 1}.  '{simbolo}' :  {estado_atual} → {proximo}",
                descricao=f"Leu '{simbolo}': δ({estado_atual}, '{simbolo}') = {proximo}.",
            )
        )
        estado_atual = proximo

    aceita = (estado_atual in automato.estados_finais) and not parou_sem_transicao
    entrada_fmt = f"'{entrada}'" if entrada else "ε (vazia)"

    if aceita:
        motivo = f"Sentença {entrada_fmt} aceita: terminou no estado final {estado_atual}."
    elif parou_sem_transicao:
        motivo = f"Sentença {entrada_fmt} rejeitada: transição indefinida durante a leitura."
    else:
        motivo = f"Sentença {entrada_fmt} rejeitada: terminou em {estado_atual} (não é final)."

    return ResultadoSimulacao(
        automato=automato,
        entrada=entrada,
        aceita=aceita,
        motivo=motivo,
        passos=tuple(passos),
    )
