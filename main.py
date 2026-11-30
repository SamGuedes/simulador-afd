"""Ponto de entrada do Simulador de Autômato Finito Determinístico (AFD).

Uso:
    python main.py                                    -> Abre a interface gráfica (GUI)
    python main.py exemplos/afd_termina_ab.json       -> Abre a GUI com o arquivo carregado
    python main.py --cli exemplos/afd_termina_ab.json -> Executa no modo terminal interativo
    python main.py --cli exemplos/afd_termina_ab.json -e aabab -> Simula direto no terminal
"""

from __future__ import annotations

import argparse
import sys

from src.interface_cli import executar_cli


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Simulador de Autômato Finito Determinístico (AFD)."
    )
    parser.add_argument(
        "arquivo",
        nargs="?",
        help="Caminho opcional para um arquivo JSON com a definição do AFD.",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Executa no terminal em vez de abrir a interface gráfica.",
    )
    parser.add_argument(
        "-e",
        "--entrada",
        default=None,
        help="Sentença para testar diretamente no modo CLI (use \"\" para cadeia vazia).",
    )
    return parser


def main() -> int:
    args = criar_parser().parse_args()
    if args.cli or args.entrada is not None:
        return executar_cli(caminho_arquivo=args.arquivo, entrada=args.entrada)

    try:
        from src.interface_gui import iniciar_gui
    except ModuleNotFoundError:
        print("Tkinter nao encontrado neste sistema. Iniciando em modo terminal.")
        return executar_cli(caminho_arquivo=args.arquivo)

    iniciar_gui(arquivo_inicial=args.arquivo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
