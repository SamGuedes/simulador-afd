"""Interface gráfica limpa e didática (Tkinter) para o Simulador de AFD."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .automato import AutomatoAFD, carregar_automato_arquivo
from .excecoes import ErroAutomato
from .simulador import PassoSimulacao, ResultadoSimulacao, simular

# Paleta minimalista e suave
COR_FUNDO = "#F4F6F9"
COR_CARD = "#FFFFFF"
COR_BORDA = "#E2E8F0"
COR_HEADER = "#0F172A"
COR_TEXTO = "#0F172A"
COR_SUAVE = "#64748B"
COR_PRIMARIA = "#2563EB"
COR_PRIMARIA_HOVER = "#1D4ED8"
COR_TRANSICAO = "#94A3B8"
COR_TRANSICAO_ATIVA = "#EA580C"
COR_SUCESSO_BG = "#DCFCE7"
COR_SUCESSO_FG = "#166534"
COR_SUCESSO = "#16A34A"
COR_ERRO_BG = "#FEE2E2"
COR_ERRO_FG = "#991B1B"
COR_ERRO = "#DC2626"
COR_INFO_BG = "#EFF6FF"
COR_INFO_FG = "#1D4ED8"

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
DIRETORIO_EXEMPLOS = BASE_DIR / "exemplos"


class SimuladorGUI:
    """Janela principal limpa e minimalista do Simulador de AFD."""

    def __init__(self, root: tk.Tk, arquivo_inicial: str | None = None) -> None:
        self.root = root
        self.root.title("Simulador de AFD")
        self.root.configure(bg=COR_FUNDO)
        self.root.minsize(920, 600)

        self.automato: AutomatoAFD | None = None
        self.resultado: ResultadoSimulacao | None = None
        self.indice_passo: int = 0
        self.animacao_id: str | None = None
        self.mapa_exemplos: dict[str, Path] = {}

        self._configurar_estilo()
        self._construir_interface()
        self._centralizar_janela(1020, 660)
        self._listar_exemplos()

        if arquivo_inicial:
            self._carregar_arquivo(Path(arquivo_inicial))
        else:
            self._carregar_exemplo_padrao()

    def _centralizar_janela(self, largura: int, altura: int) -> None:
        self.root.update_idletasks()
        x = max(20, (self.root.winfo_screenwidth() - largura) // 2)
        y = max(20, (self.root.winfo_screenheight() - altura) // 2 - 20)
        self.root.geometry(f"{largura}x{altura}+{x}+{y}")

    def _configurar_estilo(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=4, font=("Segoe UI", 9))

    def _construir_interface(self) -> None:
        # 1. Cabeçalho compacto
        header = tk.Frame(self.root, bg=COR_HEADER, padx=20, pady=12)
        header.pack(fill="x")

        esquerda_h = tk.Frame(header, bg=COR_HEADER)
        esquerda_h.pack(side="left")
        tk.Label(
            esquerda_h,
            text="Simulador de AFD",
            bg=COR_HEADER,
            fg="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left")
        tk.Label(
            esquerda_h,
            text="  |  Samuel Mota Guedes & João Pedro Schaurisch Schuck",
            bg=COR_HEADER,
            fg="#94A3B8",
            font=("Segoe UI", 9),
        ).pack(side="left", pady=(2, 0))

        direita_h = tk.Frame(header, bg=COR_HEADER)
        direita_h.pack(side="right")
        self.var_exemplo = tk.StringVar()
        self.combo_exemplos = ttk.Combobox(
            direita_h,
            textvariable=self.var_exemplo,
            state="readonly",
            width=24,
        )
        self.combo_exemplos.pack(side="left", padx=(0, 8))
        self.combo_exemplos.bind("<<ComboboxSelected>>", self._ao_selecionar_exemplo)

        self._criar_botao(
            direita_h, "Abrir JSON", self._abrir_dialogo_arquivo,
            bg="#334155", fg="#FFFFFF", hover="#475569",
        ).pack(side="left")

        # 2. Área principal
        corpo = tk.Frame(self.root, bg=COR_FUNDO, padx=20, pady=16)
        corpo.pack(fill="both", expand=True)

        # Barra de controle limpa (sem caixa pesada)
        barra = tk.Frame(corpo, bg=COR_FUNDO)
        barra.pack(fill="x", pady=(0, 6))

        tk.Label(
            barra,
            text="Entrada (vazio = ε):",
            bg=COR_FUNDO,
            fg=COR_TEXTO,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(0, 8))

        self.var_entrada = tk.StringVar()
        self.entry_entrada = tk.Entry(
            barra,
            textvariable=self.var_entrada,
            font=("Consolas", 12),
            width=22,
            bg=COR_CARD,
            fg=COR_TEXTO,
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            highlightcolor=COR_PRIMARIA,
        )
        self.entry_entrada.pack(side="left", ipady=4, padx=(0, 10))
        self.entry_entrada.bind("<Return>", lambda _e: self._iniciar_simulacao())

        self.btn_simular = self._criar_botao(
            barra, "Simular", self._iniciar_simulacao,
            bg=COR_PRIMARIA, fg="#FFFFFF", hover=COR_PRIMARIA_HOVER,
        )
        self.btn_simular.pack(side="left", padx=(0, 6))

        self.btn_anterior = self._criar_botao(
            barra, "◀", self._passo_anterior,
            bg="#E2E8F0", fg=COR_TEXTO, hover="#CBD5E1", padx=10,
        )
        self.btn_anterior.pack(side="left", padx=(0, 4))

        self.btn_proximo = self._criar_botao(
            barra, "▶", self._proximo_passo,
            bg="#E2E8F0", fg=COR_TEXTO, hover="#CBD5E1", padx=10,
        )
        self.btn_proximo.pack(side="left", padx=(0, 8))

        self.btn_animar = self._criar_botao(
            barra, "▶▶ Animar", self._animar,
            bg="#0F766E", fg="#FFFFFF", hover="#115E59",
        )
        self.btn_animar.pack(side="left")

        # Linha única discreta com nome e resumo formal do AFD
        self.lbl_info_afd = tk.Label(
            corpo,
            text="",
            bg=COR_FUNDO,
            fg=COR_SUAVE,
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.lbl_info_afd.pack(fill="x", pady=(0, 12))

        # 3. Dois blocos limpos lado a lado (Visualização | Resultado e Passos)
        grade = tk.Frame(corpo, bg=COR_FUNDO)
        grade.pack(fill="both", expand=True)
        grade.columnconfigure(0, weight=13)
        grade.columnconfigure(1, weight=7)
        grade.rowconfigure(0, weight=1)

        # Bloco Esquerdo: Fita + Diagrama juntos num único card
        card_esq = tk.Frame(
            grade, bg=COR_CARD, highlightbackground=COR_BORDA, highlightthickness=1
        )
        card_esq.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        self.canvas_fita = tk.Canvas(card_esq, height=72, bg=COR_CARD, highlightthickness=0)
        self.canvas_fita.pack(fill="x", padx=14, pady=(10, 4))
        self.canvas_fita.bind("<Configure>", lambda _e: self._desenhar_fita())

        tk.Frame(card_esq, bg=COR_BORDA, height=1).pack(fill="x", padx=14)

        self.canvas_grafo = tk.Canvas(card_esq, bg=COR_CARD, highlightthickness=0)
        self.canvas_grafo.pack(fill="both", expand=True, padx=10, pady=10)
        self.canvas_grafo.bind("<Configure>", lambda _e: self._desenhar_grafo())

        # Bloco Direito: Banner de status + Lista simples de passos
        card_dir = tk.Frame(
            grade, bg=COR_CARD, highlightbackground=COR_BORDA, highlightthickness=1
        )
        card_dir.grid(row=0, column=1, sticky="nsew")

        self.frame_status = tk.Frame(card_dir, bg="#F1F5F9", padx=14, pady=12)
        self.frame_status.pack(fill="x", padx=14, pady=(14, 12))

        self.lbl_status = tk.Label(
            self.frame_status,
            text="AGUARDANDO",
            bg="#F1F5F9",
            fg=COR_TEXTO,
            font=("Segoe UI", 12, "bold"),
        )
        self.lbl_status.pack(anchor="w")

        self.lbl_motivo = tk.Label(
            self.frame_status,
            text="Digite uma sentença e clique em Simular.",
            bg="#F1F5F9",
            fg=COR_SUAVE,
            font=("Segoe UI", 9),
            wraplength=280,
            justify="left",
        )
        self.lbl_motivo.pack(anchor="w", pady=(2, 0))

        tk.Label(
            card_dir,
            text="Passo a passo",
            bg=COR_CARD,
            fg=COR_SUAVE,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=16, pady=(0, 6))

        frame_lista = tk.Frame(card_dir, bg=COR_CARD)
        frame_lista.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self.lista_passos = tk.Listbox(
            frame_lista,
            font=("Consolas", 10),
            bg=COR_CARD,
            fg=COR_TEXTO,
            selectbackground="#DBEAFE",
            selectforeground="#1E3A8A",
            activestyle="none",
            bd=0,
            highlightthickness=0,
            relief="flat",
        )
        scroll = ttk.Scrollbar(frame_lista, orient="vertical", command=self.lista_passos.yview)
        self.lista_passos.configure(yscrollcommand=scroll.set)
        self.lista_passos.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.lista_passos.bind("<<ListboxSelect>>", self._ao_clicar_passo)

        self._atualizar_botoes()

    def _criar_botao(
        self,
        parent: tk.Widget,
        texto: str,
        comando,
        bg: str,
        fg: str,
        hover: str,
        padx: int = 14,
    ) -> tk.Button:
        btn = tk.Button(
            parent,
            text=texto,
            command=comando,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=padx,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover) if btn["state"] == "normal" else None)
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg) if btn["state"] == "normal" else None)
        return btn

    # --- Carregamento de Arquivos ---

    def _listar_exemplos(self) -> None:
        self.mapa_exemplos.clear()
        if DIRETORIO_EXEMPLOS.exists():
            for arq in sorted(DIRETORIO_EXEMPLOS.glob("*.json")):
                self.mapa_exemplos[arq.name] = arq
        self.combo_exemplos["values"] = list(self.mapa_exemplos.keys())

    def _carregar_exemplo_padrao(self) -> None:
        # Prioriza o exemplo clássico 'afd_termina_ab.json'
        preferido = "afd_termina_ab.json"
        if preferido in self.mapa_exemplos:
            self.var_exemplo.set(preferido)
            self._carregar_arquivo(self.mapa_exemplos[preferido], silencioso=True)
            return
        for nome, caminho in self.mapa_exemplos.items():
            if "invalido" not in nome.lower():
                self.var_exemplo.set(nome)
                self._carregar_arquivo(caminho, silencioso=True)
                return

    def _ao_selecionar_exemplo(self, _event=None) -> None:
        caminho = self.mapa_exemplos.get(self.var_exemplo.get())
        if caminho:
            self._carregar_arquivo(caminho)

    def _abrir_dialogo_arquivo(self) -> None:
        inicial = str(DIRETORIO_EXEMPLOS) if DIRETORIO_EXEMPLOS.exists() else str(Path.cwd())
        caminho = filedialog.askopenfilename(
            title="Selecionar arquivo JSON do AFD",
            initialdir=inicial,
            filetypes=[("Arquivos JSON", "*.json"), ("Todos os arquivos", "*.*")],
        )
        if caminho:
            self.var_exemplo.set("")
            self._carregar_arquivo(Path(caminho))

    def _carregar_arquivo(self, caminho: Path, silencioso: bool = False) -> None:
        self._cancelar_animacao()
        try:
            automato = carregar_automato_arquivo(caminho)
        except ErroAutomato as exc:
            self._definir_status("ERRO NO ARQUIVO", str(exc), COR_ERRO_BG, COR_ERRO_FG)
            if not silencioso:
                messagebox.showerror("Arquivo Inválido", str(exc))
            return

        self.automato = automato
        self.resultado = None
        self.indice_passo = 0
        self.lista_passos.delete(0, "end")

        info = f"{automato.nome}  —  {automato.resumo_formal()}"
        if automato.descricao:
            info = f"{automato.nome}: {automato.descricao}   ({automato.resumo_formal()})"
        self.lbl_info_afd.configure(text=info)

        self._definir_status(
            "PRONTO",
            "Digite uma sentença e pressione Enter ou clique em Simular.",
            COR_INFO_BG,
            COR_INFO_FG,
        )
        self._atualizar_botoes()
        self._desenhar_fita()
        self._desenhar_grafo()

    # --- Controle da Simulação ---

    def _iniciar_simulacao(self) -> None:
        self._cancelar_animacao()
        if self.automato is None:
            return

        try:
            self.resultado = simular(self.automato, self.var_entrada.get())
        except ErroAutomato as exc:
            self.resultado = None
            self.lista_passos.delete(0, "end")
            self._definir_status("ENTRADA INVÁLIDA", str(exc), COR_ERRO_BG, COR_ERRO_FG)
            self._atualizar_botoes()
            self._desenhar_fita()
            self._desenhar_grafo()
            return

        self.indice_passo = 0
        self.lista_passos.delete(0, "end")
        for passo in self.resultado.passos:
            self.lista_passos.insert("end", "  " + passo.resumo_curto)
        self._atualizar_passo()

    def _passo_anterior(self) -> None:
        self._cancelar_animacao()
        if self.resultado and self.indice_passo > 0:
            self.indice_passo -= 1
            self._atualizar_passo()

    def _proximo_passo(self) -> None:
        self._cancelar_animacao()
        if self.resultado and self.indice_passo < len(self.resultado.passos) - 1:
            self.indice_passo += 1
            self._atualizar_passo()

    def _animar(self) -> None:
        self._cancelar_animacao()
        if self.automato is None:
            return
        if self.resultado is None or self.resultado.entrada != self.var_entrada.get():
            self._iniciar_simulacao()
            if self.resultado is None:
                return
        if self.indice_passo >= len(self.resultado.passos) - 1:
            self.indice_passo = 0
            self._atualizar_passo()
        self._tick_animacao()

    def _tick_animacao(self) -> None:
        if self.resultado and self.indice_passo < len(self.resultado.passos) - 1:
            self.indice_passo += 1
            self._atualizar_passo()
            self.animacao_id = self.root.after(480, self._tick_animacao)
        else:
            self.animacao_id = None

    def _cancelar_animacao(self) -> None:
        if self.animacao_id is not None:
            self.root.after_cancel(self.animacao_id)
            self.animacao_id = None

    def _ao_clicar_passo(self, _event=None) -> None:
        sel = self.lista_passos.curselection()
        if sel and self.resultado:
            novo = int(sel[0])
            if novo != self.indice_passo:
                self._cancelar_animacao()
                self.indice_passo = novo
                self._atualizar_passo(selecionar=False)

    def _atualizar_passo(self, selecionar: bool = True) -> None:
        if not self.resultado:
            return
        passo = self.resultado.passos[self.indice_passo]
        total = len(self.resultado.passos) - 1
        ultimo = self.indice_passo == total

        if selecionar:
            self.lista_passos.selection_clear(0, "end")
            self.lista_passos.selection_set(self.indice_passo)
            self.lista_passos.see(self.indice_passo)

        if ultimo:
            if self.resultado.aceita:
                self._definir_status("✓  ACEITA", self.resultado.motivo, COR_SUCESSO_BG, COR_SUCESSO_FG)
            else:
                self._definir_status("✕  REJEITADA", self.resultado.motivo, COR_ERRO_BG, COR_ERRO_FG)
        else:
            self._definir_status(
                f"PASSO {self.indice_passo} DE {total}",
                passo.descricao,
                COR_INFO_BG,
                COR_INFO_FG,
            )

        self._atualizar_botoes()
        self._desenhar_fita()
        self._desenhar_grafo()

    def _definir_status(self, titulo: str, motivo: str, bg: str, fg: str) -> None:
        self.frame_status.configure(bg=bg)
        self.lbl_status.configure(text=titulo, bg=bg, fg=fg)
        self.lbl_motivo.configure(text=motivo, bg=bg, fg=fg)

    def _atualizar_botoes(self) -> None:
        tem_afd = self.automato is not None
        tem_res = self.resultado is not None
        self.btn_simular.configure(state="normal" if tem_afd else "disabled")
        self.btn_animar.configure(state="normal" if tem_afd else "disabled")
        self.btn_anterior.configure(state="normal" if tem_res and self.indice_passo > 0 else "disabled")
        self.btn_proximo.configure(
            state="normal" if tem_res and self.indice_passo < len(self.resultado.passos) - 1 else "disabled"
        )

    # --- Desenho da Fita ---

    def _desenhar_fita(self) -> None:
        c = self.canvas_fita
        c.delete("all")
        w = max(c.winfo_width(), 400)

        entrada = self.resultado.entrada if self.resultado else self.var_entrada.get()
        pos_lida = self.resultado.passos[self.indice_passo].posicao_fita if self.resultado else -1

        simbolos = list(entrada) if entrada else ["ε"]
        eh_vazia = not entrada

        cell_w, cell_h, gap = 38, 34, 6
        total_w = len(simbolos) * cell_w + (len(simbolos) - 1) * gap
        start_x = max(12, (w - total_w) // 2)
        y_top = 22

        for idx, ch in enumerate(simbolos):
            x0 = start_x + idx * (cell_w + gap)
            x1 = x0 + cell_w
            y1 = y_top + cell_h

            if not eh_vazia and idx == pos_lida:
                fill, outline, fg, lw = "#DBEAFE", COR_PRIMARIA, "#1E3A8A", 2.2
                cx = (x0 + x1) / 2
                c.create_polygon(cx - 5, y_top - 11, cx + 5, y_top - 11, cx, y_top - 3, fill=COR_PRIMARIA, outline="")
            elif not eh_vazia and pos_lida >= 0 and idx < pos_lida:
                fill, outline, fg, lw = "#F8FAFC", "#E2E8F0", "#94A3B8", 1
            else:
                fill, outline, fg, lw = "#FFFFFF", "#CBD5E1", COR_TEXTO, 1.4

            c.create_rectangle(x0, y_top, x1, y1, fill=fill, outline=outline, width=lw)
            c.create_text((x0 + x1) / 2, (y_top + y1) / 2, text=ch, fill=fg, font=("Consolas", 13, "bold"))

    # --- Desenho do Diagrama de Estados ---

    def _calcular_posicoes(self, estados: tuple[str, ...], w: int, h: int) -> dict[str, tuple[float, float]]:
        n = len(estados)
        cx, cy = w / 2, h / 2 + 6
        pos: dict[str, tuple[float, float]] = {}

        if n == 1:
            pos[estados[0]] = (cx, cy)
        elif n <= 3:
            espaco = min(180, (w - 180) / max(1, n - 1))
            x_ini = cx - espaco * (n - 1) / 2
            for i, e in enumerate(estados):
                pos[e] = (x_ini + i * espaco, cy)
        else:
            rx = max(95, min(w * 0.34, 210))
            ry = max(75, min(h * 0.32, 140))
            for i, e in enumerate(estados):
                ang = math.pi + (2 * math.pi * i / n)
                pos[e] = (cx + rx * math.cos(ang), cy + ry * math.sin(ang))
        return pos

    def _desenhar_grafo(self) -> None:
        c = self.canvas_grafo
        c.delete("all")
        if self.automato is None:
            return

        w = max(c.winfo_width(), 480)
        h = max(c.winfo_height(), 300)
        raio = 28
        posicoes = self._calcular_posicoes(self.automato.estados, w, h)

        passo: PassoSimulacao | None = (
            self.resultado.passos[self.indice_passo] if self.resultado else None
        )
        ativo = passo.estado_atual if passo else None
        aresta_ativa = (
            (passo.estado_origem, passo.estado_atual)
            if passo and passo.estado_origem and passo.estado_atual
            else None
        )
        ultimo = self.resultado is not None and self.indice_passo == len(self.resultado.passos) - 1

        # Agrupa símbolos com mesma (origem, destino)
        arestas: dict[tuple[str, str], list[str]] = {}
        for origem, mapa in self.automato.transicoes.items():
            for simbolo, destino in mapa.items():
                arestas.setdefault((origem, destino), []).append(simbolo)

        # Seta do estado inicial
        x0, y0 = posicoes[self.automato.estado_inicial]
        c.create_line(
            x0 - raio - 36, y0, x0 - raio - 3, y0,
            arrow=tk.LAST, arrowshape=(10, 12, 5), width=2.4, fill=COR_PRIMARIA,
        )

        # Desenha transições
        for (origem, destino), simbolos in arestas.items():
            rotulo = ", ".join(simbolos)
            destaque = (origem, destino) == aresta_ativa
            cor = COR_TRANSICAO_ATIVA if destaque else COR_TRANSICAO
            lw = 3.0 if destaque else 1.8
            ox, oy = posicoes[origem]
            dx, dy = posicoes[destino]

            if origem == destino:
                self._desenhar_loop(c, ox, oy, raio, rotulo, cor, lw)
            else:
                reversa = (destino, origem) in arestas
                pula_no = abs(oy - dy) < 5 and abs(ox - dx) > 200
                curv = -68 if pula_no else (26 if reversa else 0)
                self._desenhar_aresta(c, ox, oy, dx, dy, raio, rotulo, cor, lw, curv)

        # Desenha estados
        for estado in self.automato.estados:
            x, y = posicoes[estado]
            eh_final = estado in self.automato.estados_finais
            eh_ativo = estado == ativo

            if eh_ativo and ultimo and self.resultado is not None:
                if self.resultado.aceita:
                    fill, outline, fg = COR_SUCESSO, "#14532D", "#FFFFFF"
                else:
                    fill, outline, fg = COR_ERRO, "#7F1D1D", "#FFFFFF"
            elif eh_ativo:
                fill, outline, fg = COR_PRIMARIA, "#1E3A8A", "#FFFFFF"
            else:
                fill, outline, fg = "#FFFFFF", "#334155", COR_TEXTO

            if eh_ativo:
                c.create_oval(
                    x - raio - 5, y - raio - 5, x + raio + 5, y + raio + 5,
                    outline="#93C5FD" if not ultimo else fill, width=2,
                )

            c.create_oval(x - raio, y - raio, x + raio, y + raio, fill=fill, outline=outline, width=2.4)
            if eh_final:
                r2 = raio - 5
                c.create_oval(
                    x - r2, y - r2, x + r2, y + r2,
                    outline="#FFFFFF" if eh_ativo else outline, width=1.6,
                )
            c.create_text(x, y, text=estado, fill=fg, font=("Segoe UI", 11, "bold"))

        # Legenda sutil no canto inferior direito
        c.create_text(
            w - 14, h - 12,
            text="→ inicial   ◎ final",
            anchor="se",
            fill="#94A3B8",
            font=("Segoe UI", 8),
        )

    def _desenhar_loop(
        self, c: tk.Canvas, x: float, y: float, r: float, rotulo: str, cor: str, lw: float
    ) -> None:
        c.create_line(
            x - 12, y - r + 2, x - 24, y - r - 38, x + 24, y - r - 38, x + 12, y - r + 2,
            smooth=True, splinesteps=24, fill=cor, width=lw, arrow=tk.LAST, arrowshape=(9, 11, 4),
        )
        self._desenhar_rotulo(c, x, y - r - 34, rotulo, cor)

    def _desenhar_aresta(
        self, c: tk.Canvas, ox: float, oy: float, dx: float, dy: float,
        r: float, rotulo: str, cor: str, lw: float, curvatura: float,
    ) -> None:
        vx, vy = dx - ox, dy - oy
        dist = math.hypot(vx, vy) or 1.0
        ux, uy = vx / dist, vy / dist
        px, py = -uy, ux

        if curvatura == 0:
            sx, sy = ox + ux * (r + 2), oy + uy * (r + 2)
            ex, ey = dx - ux * (r + 3), dy - uy * (r + 3)
            c.create_line(sx, sy, ex, ey, fill=cor, width=lw, arrow=tk.LAST, arrowshape=(9, 11, 4))
            self._desenhar_rotulo(c, (sx + ex) / 2 + px * 13, (sy + ey) / 2 + py * 13, rotulo, cor)
        else:
            mx = (ox + dx) / 2 + px * curvatura * 1.6
            my = (oy + dy) / 2 + py * curvatura * 1.6
            a1 = math.atan2(my - oy, mx - ox)
            a2 = math.atan2(my - dy, mx - dx)
            sx, sy = ox + math.cos(a1) * (r + 2), oy + math.sin(a1) * (r + 2)
            ex, ey = dx + math.cos(a2) * (r + 3), dy + math.sin(a2) * (r + 3)
            c.create_line(
                sx, sy, mx, my, ex, ey,
                smooth=True, splinesteps=24, fill=cor, width=lw, arrow=tk.LAST, arrowshape=(9, 11, 4),
            )
            sinal = 1 if curvatura >= 0 else -1
            lx = 0.25 * sx + 0.5 * mx + 0.25 * ex + px * 12 * sinal
            ly = 0.25 * sy + 0.5 * my + 0.25 * ey + py * 12 * sinal
            self._desenhar_rotulo(c, lx, ly, rotulo, cor)

    def _desenhar_rotulo(self, c: tk.Canvas, x: float, y: float, texto: str, cor: str) -> None:
        tid = c.create_text(x, y, text=texto, fill=cor, font=("Consolas", 10, "bold"))
        bbox = c.bbox(tid)
        if bbox:
            rid = c.create_rectangle(
                bbox[0] - 4, bbox[1] - 1, bbox[2] + 4, bbox[3] + 1, fill=COR_CARD, outline=""
            )
            c.tag_lower(rid, tid)


def iniciar_gui(arquivo_inicial: str | None = None) -> None:
    """Inicia a interface gráfica do Simulador de AFD."""
    root = tk.Tk()
    SimuladorGUI(root, arquivo_inicial=arquivo_inicial)
    root.mainloop()
