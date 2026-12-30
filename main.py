import random as gen
import math
import tkinter as tk
import re

class Jogo:
    def __init__(self, minimo=1, maximo=20):
        self.minimo = minimo
        self.maximo = maximo
        self.pontos = 0
        self.fatias_verdes = 0     # quantas fatias verdes
        self.fatias_vermelhas = 0  # quantas fatias vermelhas
        self.total_fatias = 24

    def gen_nums(self):
        n1 = gen.randint(self.minimo, self.maximo)
        n2 = n1
        while n1 == n2:
            n2 = gen.randint(self.minimo, self.maximo)
        return n1, n2

    def nova_pergunta(self):
        n1, n2 = self.gen_nums()
        opr = gen.choice(["+", "-", "*", "//"])
        if opr == "//":
            n2 = gen.randint(2, 10)
            n1 = n2 * gen.randint(2, 20)
        elif opr == "*":
            n1 = gen.randint(self.minimo, min(self.maximo, 20))
            n2 = gen.randint(2, 12)
        expr = f"{n1} {opr} {n2}"
        res = eval(expr)
        return expr, res

    def responder(self, palpite, correto):
        if palpite == correto:
            self.pontos += 1
            # verde avança 1 fatia, vermelho recua 1 (se tiver)
            if self.fatias_vermelhas > 0:
                self.fatias_vermelhas -= 1
            else:
                self.fatias_verdes = min(self.total_fatias, self.fatias_verdes + 1)
            return True
        else:
            self.pontos = max(0, self.pontos - 1)
            # vermelho avança 1, verde recua 1 (se tiver)
            if self.fatias_verdes > 0:
                self.fatias_verdes -= 1
            else:
                self.fatias_vermelhas = min(self.total_fatias, self.fatias_vermelhas + 1)
            return False

    def cheio(self):
        return self.fatias_verdes + self.fatias_vermelhas >= self.total_fatias


class App:
    def __init__(self, jogo, largura=600, altura=600):
        self.jogo = jogo
        self.root = tk.Tk()
        self.root.title("Math Orbit")
        self.root.geometry(f"{largura}x{altura}")
        self.root.configure(bg="#1a1a2e")

        self.canvas = tk.Canvas(
            self.root, bg="#1a1a2e", highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        # Entry embaixo
        self.entry = tk.Entry(
            self.root, font=("Courier", 20), justify="center",
            bg="#0f0f1a", fg="#00ffcc", insertbackground="#00ffcc",
            relief="flat"
        )
        self.entry.pack(pady=20, ipadx=10, ipady=5)
        self.entry.bind("<Return>", self.enviar)

        # só dígitos e sinal negativo
        vcmd = (self.root.register(self.validar), "%P")
        self.entry.config(validate="key", validatecommand=vcmd)

        self.angulo_orbit = 0
        self.orbitos = []          # lista de (texto, angulo) pra desenhar
        self.animando = False
        self.briga = False
        self.briga_fase = 0

        self.root.bind("<Configure>", self.on_resize)
        self.nova_pergunta()

    # ---- validação: ignora letras ----
    def validar(self, texto):
        return re.fullmatch(r"-?\d*", texto) is not None

    # ---- geometria ----
    def get_centro_raio(self):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        cx, cy = w / 2, h / 2 - 40
        raio = min(w, h) * 0.25
        return cx, cy, raio

    def on_resize(self, event):
        self.desenhar()

    # ---- estado ----
    def nova_pergunta(self):
        self.expr, self.res = self.jogo.nova_pergunta()
        self.entry.delete(0, tk.END)
        self.entry.focus_set()
        self.desenhar()

    def enviar(self, event=None):
        txt = self.entry.get().strip()
        if not txt or txt == "-":
            return
        palpite = int(txt)
        acertou = self.jogo.responder(palpite, self.res)

        if acertou:
            # limpa órbitas ao acertar? ou mantém? vou limpar se acertar muito
            pass
        else:
            # adiciona a resposta certa orbitando
            self.orbitos.append({"texto": f"= {self.res}", "angulo": 0})
            if len(self.orbitos) > 6:
                self.orbitos.pop(0)

        # checa briga
        if self.jogo.cheio() and self.jogo.fatias_verdes > 0 and self.jogo.fatias_vermelhas > 0:
            self.briga = True
            self.briga_fase = 0

        self.nova_pergunta()
        self.iniciar_animacao()

    # ---- animação ----
    def iniciar_animacao(self):
        if not self.animando:
            self.animando = True
            self.animar()

    def animar(self):
        self.angulo_orbit = (self.angulo_orbit + 3) % 360
        for o in self.orbitos:
            o["angulo"] = (o["angulo"] + 2) % 360

        if self.briga:
            self.briga_fase = (self.briga_fase + 1) % 20

        self.desenhar()
        self.root.after(50, self.animar)

    # ---- desenho ----
    def desenhar(self):
        c = self.canvas
        c.delete("all")
        cx, cy, raio = self.get_centro_raio()
        r_int = raio - 18

        total = self.jogo.total_fatias
        step = 360 / total

        # fatias verdes (a partir do topo, horário)
        for i in range(self.jogo.fatias_verdes):
            a1 = -90 + i * step
            a2 = a1 + step
            cor = "#00c853"
            if self.briga:
                # pisca na zona de conflito
                if i >= self.jogo.fatias_verdes - 2:
                    cor = "#00c853" if self.briga_fase % 2 == 0 else "#ff1744"
            c.create_arc(
                cx - raio, cy - raio, cx + raio, cy + raio,
                start=a1, extent=step, style="arc",
                outline=cor, width=8
            )

        # fatias vermelhas (a partir do fim, anti-horário)
        for i in range(self.jogo.fatias_vermelhas):
            a2 = -90 - i * step
            a1 = a2 - step
            cor = "#ff1744"
            if self.briga:
                if i >= self.jogo.fatias_vermelhas - 2:
                    cor = "#ff1744" if self.briga_fase % 2 == 0 else "#00c853"
            c.create_arc(
                cx - raio, cy - raio, cx + raio, cy + raio,
                start=a1, extent=step, style="arc",
                outline=cor, width=8
            )

        # círculo interno (fundo da pergunta)
        c.create_oval(
            cx - r_int, cy - r_int, cx + r_int, cy + r_int,
            fill="#16213e", outline="#00ffcc", width=2
        )

        # pergunta no centro
        c.create_text(
            cx, cy, text=self.expr,
            fill="#00ffcc", font=("Courier", 28, "bold")
        )

        # pontos embaixo do círculo
        c.create_text(
            cx, cy + raio + 25,
            text=f"pontos: {self.jogo.pontos}",
            fill="#8888aa", font=("Courier", 12)
        )

        # órbitas
        for o in self.orbitos:
            ang = math.radians(o["angulo"])
            ox = cx + (raio + 30) * math.cos(ang)
            oy = cy + (raio + 30) * math.sin(ang)
            c.create_text(
                ox, oy, text=o["texto"],
                fill="#ff1744", font=("Courier", 12, "bold")
            )


def run():
    # aqui você pode pedir min/max ou deixar fixo
    jogo = Jogo(minimo=1, maximo=10)
    app = App(jogo, largura=400, altura=450)
    app.root.mainloop()


if __name__ == "__main__":
    run()
