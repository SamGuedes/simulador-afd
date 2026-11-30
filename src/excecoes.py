"""Exceções personalizadas para validação e execução de autômatos finitos."""


class ErroAutomato(Exception):
    """Classe base para todos os erros do simulador de autômatos."""


class ArquivoInvalidoError(ErroAutomato):
    """Erro ao ler ou interpretar o arquivo JSON de especificação do autômato."""


class EspecificacaoInvalidaError(ErroAutomato):
    """Erro na definição formal do autômato (estados, alfabeto ou transições inválidas)."""


class SimboloInvalidoError(ErroAutomato):
    """Erro quando a fita de entrada contém um símbolo que não pertence ao alfabeto."""

    def __init__(self, simbolo: str, posicao: int, alfabeto: list[str]) -> None:
        self.simbolo = simbolo
        self.posicao = posicao
        self.alfabeto = alfabeto
        alfabeto_fmt = ", ".join(f"'{s}'" for s in alfabeto)
        mensagem = (
            f"Símbolo inválido '{simbolo}' na posição {posicao} da fita. "
            f"Alfabeto aceito: {{{alfabeto_fmt}}}."
        )
        super().__init__(mensagem)
