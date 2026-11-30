"""Interface de linha de comando (CLI) para o Simulador de AFD."""

from __future__ import annotations

from pathlib import Path
import sys

from .automato import AutomatoAFD, carregar_automato_arquivo
from .excecoes import ErroAutomato
from .simulador import ResultadoSimulacao, simular


def _formatar_fita(entrada: str, posicao_atual: int) -> str:
    if not entrada:
        return "[ ε ]"
    celulas = [f"<{ch}>" if i == posicao_atual else f" {ch} " for i, ch in enumerate(entrada)]
    return "|" + "|".join(celulas) + "|"


def imprimir_automato(automato: AutomatoAFD) -> None:
    linha = "=" * 60
    print(linha)
    print(f" {automato.nome}")
    if automato.descricao:
        print(f" {automato.descricao}")
    print(linha)
    print(f" {automato.resumo_formal()}")
    print(" Transições:")
    for estado in automato.estados:
        mapa = automato.transicoes.get(estado, {})
        if not mapa:
            print(f"   {estado}: (sem transições)")
            continue
        pares = [f"'{s}' -> {d}" for s, d in mapa.items()]
        print(f"   {estado}: " + " | ".join(pares))
    print(linha)


def imprimir_resultado(resultado: ResultadoSimulacao) -> None:
    entrada_txt = f"'{resultado.entrada}'" if resultado.entrada else "ε (vazia)"
    print(f"\nEntrada: {entrada_txt}")
    print("-" * 60)
    for passo in resultado.passos:
        fita_txt = _formatar_fita(resultado.entrada, passo.posicao_fita)
        print(f" {passo.resumo_curto:<24} | Fita: {fita_txt}")
    print("-" * 60)
    marcador = "[ACEITA]" if resultado.aceita else "[REJEITADA]"
    print(f" RESULTADO: {marcador} {resultado.motivo}\n")


def executar_cli(caminho_arquivo: str | None = None, entrada: str | None = None) -> int:
    if caminho_arquivo is None:
        print("=== Simulador de AFD (CLI) ===")
        caminho_arquivo = input("Caminho do arquivo JSON do AFD: ").strip().strip('"')

    try:
        automato = carregar_automato_arquivo(Path(caminho_arquivo))
    except ErroAutomato as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    imprimir_automato(automato)

    if entrada is not None:
        try:
            resultado = simular(automato, entrada)
        except ErroAutomato as exc:
            print(f"[ERRO] {exc}", file=sys.stderr)
            return 1
        imprimir_resultado(resultado)
        return 0 if resultado.aceita else 2

    print("Digite uma sentença (Enter vazio = ε, ou 'sair' para encerrar).")
    while True:
        try:
            texto = input("\nEntrada > ")
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando.")
            return 0

        if texto.strip().lower() == "sair":
            print("Encerrando.")
            return 0

        try:
            imprimir_resultado(simular(automato, texto))
        except ErroAutomato as exc:
            print(f"[ERRO DE ENTRADA] {exc}")
