"""Testes automatizados para o Simulador de AFD.

Execução:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from src.automato import carregar_automato_arquivo, criar_afd_de_dict
from src.excecoes import (
    ArquivoInvalidoError,
    EspecificacaoInvalidaError,
    SimboloInvalidoError,
)
from src.simulador import simular

DIR_EXEMPLOS = Path(__file__).resolve().parent.parent / "exemplos"


class TestSimuladorAFD(unittest.TestCase):
    """Testa o funcionamento teórico do AFD."""

    def test_afd_termina_com_ab(self) -> None:
        afd = carregar_automato_arquivo(DIR_EXEMPLOS / "afd_termina_ab.json")

        for aceita in ("ab", "aab", "bab", "aabab", "bbab"):
            with self.subTest(entrada=aceita):
                res = simular(afd, aceita)
                self.assertTrue(res.aceita)
                self.assertEqual(res.passos[-1].estado_atual, "q2")

        for rejeita in ("", "a", "b", "ba", "aba", "abb", "bbb"):
            with self.subTest(entrada=rejeita):
                self.assertFalse(simular(afd, rejeita).aceita)

    def test_afd_par_de_zeros_e_cadeia_vazia(self) -> None:
        afd = carregar_automato_arquivo(DIR_EXEMPLOS / "afd_par_de_zeros.json")

        res_vazio = simular(afd, "")
        self.assertTrue(res_vazio.aceita)
        self.assertEqual(len(res_vazio.passos), 1)
        self.assertEqual(res_vazio.passos[0].estado_atual, "q_par")

        self.assertTrue(simular(afd, "111").aceita)
        self.assertTrue(simular(afd, "10101").aceita)
        self.assertFalse(simular(afd, "0").aceita)
        self.assertFalse(simular(afd, "0100").aceita)

    def test_afd_parcial_rejeita_sem_transicao(self) -> None:
        afd = criar_afd_de_dict(
            {
                "estados": ["q0", "q1"],
                "alfabeto": ["a", "b"],
                "estado_inicial": "q0",
                "estados_finais": ["q1"],
                "transicoes": {"q0": {"a": "q1"}},
            }
        )
        res = simular(afd, "ab")
        self.assertFalse(res.aceita)
        self.assertIsNone(res.passos[-1].estado_atual)


class TestRobustezEValidacoes(unittest.TestCase):
    """Testa o tratamento de arquivos malformados e entradas inválidas."""

    def test_simbolo_fora_do_alfabeto(self) -> None:
        afd = carregar_automato_arquivo(DIR_EXEMPLOS / "afd_termina_ab.json")
        with self.assertRaises(SimboloInvalidoError) as ctx:
            simular(afd, "abc")
        self.assertEqual(ctx.exception.simbolo, "c")
        self.assertEqual(ctx.exception.posicao, 2)

    def test_arquivo_inexistente(self) -> None:
        with self.assertRaises(ArquivoInvalidoError):
            carregar_automato_arquivo(DIR_EXEMPLOS / "nao_existe.json")

    def test_arquivo_json_corrompido_ou_vazio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            arq_quebrado = Path(tmp) / "quebrado.json"
            arq_quebrado.write_text("{invalido", encoding="utf-8")
            with self.assertRaises(ArquivoInvalidoError):
                carregar_automato_arquivo(arq_quebrado)

            arq_vazio = Path(tmp) / "vazio.json"
            arq_vazio.write_text("   ", encoding="utf-8")
            with self.assertRaises(ArquivoInvalidoError):
                carregar_automato_arquivo(arq_vazio)

    def test_exemplo_invalido_estado_inexistente(self) -> None:
        with self.assertRaises(EspecificacaoInvalidaError):
            carregar_automato_arquivo(DIR_EXEMPLOS / "invalido_exemplo.json")

    def test_rejeita_nao_determinismo(self) -> None:
        with self.assertRaises(EspecificacaoInvalidaError):
            criar_afd_de_dict(
                {
                    "estados": ["q0", "q1"],
                    "alfabeto": ["a"],
                    "estado_inicial": "q0",
                    "estados_finais": ["q1"],
                    "transicoes": {"q0": {"a": ["q0", "q1"]}},
                }
            )

    def test_campos_obrigatorios_ausentes(self) -> None:
        with self.assertRaises(EspecificacaoInvalidaError):
            criar_afd_de_dict({"estados": ["q0"]})


if __name__ == "__main__":
    unittest.main()
