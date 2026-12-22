import tkinter as tk
from datetime import datetime, timedelta
import math
import random

class BinaryWeekdayTrainerClock:
    def __init__(self, root):
        self.root = root
        self.root.title("4-Segment Binary Weekday Trainer")
        self.root.configure(bg="#1c1f24")
        self.root.resizable(False, False)

        self.clock_bg = "#121519"
        self.time_on = "#52e396"
        self.time_off = "#1d242a"

        self.day_dark_bg = "#14171b"
        self.day_preview_bg = "#1b222c"
        self.day_lit_bg = "#1d2b24"
        self.day_err_bg = "#32181c"

        self.day_on = "#ffd166"
        self.day_preview = "#61afef"
        self.day_err = "#ef4444"
        self.day_off = "#1b2026"

        self.cijfer_matrix = {
            '0': ('S1',),
            '1': ('S4',),
            '2': ('S1', 'S3'),
            '3': ('S1', 'S3', 'S4'),
            '4': ('S2', 'S4'),
            '5': ('S1', 'S2', 'S3'),
            '6': ('S1', 'S2'),
            '7': ('S3', 'S4'),
            '8': ('S1', 'S2', 'S3', 'S4'),
            '9': ('S2', 'S3', 'S4')
        }

        self.score = 0
        self.dag_geraden = False
        self.fout_knipper = False
        self.oefen_modus = False
        self.huidige_datum = datetime.now()
        self.bits = {'S3': 0, 'S2': 0, 'S1': 0}

        wall_frame = tk.Frame(root, bg="#252930", bd=4, relief="ridge", padx=18, pady=16)
        wall_frame.pack(padx=16, pady=(16, 10), fill="x")

        self.time_canvas = tk.Canvas(
            wall_frame, width=440, height=115, bg=self.clock_bg,
            highlightthickness=2, highlightbackground="#3a404a"
        )
        self.time_canvas.pack(pady=(0, 12))

        self.day_canvas = tk.Canvas(
            wall_frame, width=440, height=110, bg=self.day_dark_bg,
            highlightthickness=2, highlightbackground="#3a404a"
        )
        self.day_canvas.pack()

        remote_frame = tk.Frame(root, bg="#2d323b", bd=3, relief="raised", padx=18, pady=14)
        remote_frame.pack(padx=16, pady=(0, 14), fill="x")

        btn_grid = tk.Frame(remote_frame, bg="#2d323b")
        btn_grid.pack()

        self.knop_widgets = {}
        knop_defs = (
            ("S2", 0, 0),
            ("S3", 0, 1),
            ("S1", 1, 0),
            ("S4", 1, 1),
        )
        for seg, r, c in knop_defs:
            btn = tk.Button(
                btn_grid,
                text="",
                font=("Helvetica", 18, "bold"),
                width=10,
                height=2,
                bg="#3b4252",
                fg="#f8fafc",
                relief="raised",
                bd=3,
                cursor="hand2",
                command=lambda s=seg: self.druk_knop(s)
            )
            btn.grid(row=r, column=c, padx=10, pady=8)
            self.knop_widgets[seg] = btn

        # Dubbelklik op het dagvenster kiest een willekeurige oefendag (1-7), rechtsklik zet terug naar vandaag
        self.day_canvas.bind("<Double-Button-1>", lambda e: self.nieuwe_oefendag())
        self.day_canvas.bind("<Button-3>", lambda e: self.zet_vandaag())

        self.root.bind("3", lambda e: self.druk_knop("S3"))
        self.root.bind("2", lambda e: self.druk_knop("S2"))
        self.root.bind("1", lambda e: self.druk_knop("S1"))
        self.root.bind("<Return>", lambda e: self.druk_knop("S4"))

        self.update_knoppen_ui()
        self.update_klok()

    def binaire_waarde(self):
        return (self.bits['S3'] * 4) + (self.bits['S2'] * 2) + self.bits['S1']

    def huidige_weekdag_nummer(self):
        return self.huidige_datum.weekday() + 1

    def update_knoppen_ui(self):
        # Uitsluitend binaire cijfers/symbolen op de knoppen (geen tekst)
        labels = {
            'S3': f"4 : {self.bits['S3']}",
            'S2': f"2 : {self.bits['S2']}",
            'S1': f"1 : {self.bits['S1']}",
            'S4': "↵"
        }
        for seg, btn in self.knop_widgets.items():
            if seg == 'S4':
                btn.configure(text=labels[seg], bg="#2e5a44", fg="#f8fafc", relief="raised")
            else:
                actief = self.bits[seg] == 1
                btn.configure(
                    text=labels[seg],
                    bg="#5e81ac" if actief else "#3b4252",
                    fg="#ffffff" if actief else "#cbd5e1",
                    relief="sunken" if actief else "raised"
                )

    def druk_knop(self, seg):
        if seg in ('S3', 'S2', 'S1'):
            if self.dag_geraden:
                return
            self.fout_knipper = False
            self.bits[seg] = 1 - self.bits[seg]
            self.update_knoppen_ui()
            self.teken_weekdag_venster()
            return

        if seg == 'S4':
            if self.dag_geraden:
                return
            gekozen = self.binaire_waarde()
            juist = self.huidige_weekdag_nummer()

            if gekozen == juist and 1 <= gekozen <= 7:
                self.dag_geraden = True
                self.fout_knipper = False
                self.score = (self.score + 1) % 100
                self.teken_weekdag_venster()
            else:
                self.fout_knipper = True
                self.teken_weekdag_venster()
                self.root.after(700, self.herstel_fout)

    def herstel_fout(self):
        self.fout_knipper = False
        self.teken_weekdag_venster()

    def transformeer_punt(self, x, y, cy, schuinte=0.20, schaal=0.45, ox=0, oy=0):
        nieuw_x = x + schuinte * (cy - y)
        return ox + nieuw_x * schaal, oy + y * schaal

    def teken_lijn(self, canvas, x1, y1, x2, y2, kleur, dikte, cy, schaal, ox, oy):
        tx1, ty1 = self.transformeer_punt(x1, y1, cy, 0.20, schaal, ox, oy)
        tx2, ty2 = self.transformeer_punt(x2, y2, cy, 0.20, schaal, ox, oy)
        canvas.create_line(tx1, ty1, tx2, ty2, fill=kleur, width=dikte * schaal, capstyle="round")

    def teken_boog(self, canvas, cx, cy_arc, rx, ry, start_g, extent_g, kleur, dikte, cy, schaal, ox, oy):
        punten = []
        stappen = 24
        for i in range(stappen + 1):
            rad = math.radians(start_g + (extent_g * i / stappen))
            px = cx + rx * math.cos(rad)
            py = cy_arc - ry * math.sin(rad)
            punten.append(self.transformeer_punt(px, py, cy, 0.20, schaal, ox, oy))
        for i in range(len(punten) - 1):
            canvas.create_line(punten[i], punten[i+1], fill=kleur, width=dikte * schaal, capstyle="round")

    def teken_4seg_cijfer(self, canvas, teken, aan_kleur, uit_kleur, schaal, ox, oy):
        segs = self.cijfer_matrix.get(teken, ())
        s1, s2, s3, s4 = 'S1' in segs, 'S2' in segs, 'S3' in segs, 'S4' in segs
        w, h, cy = 100, 200, 150

        k1, d1 = (aan_kleur, 16) if s1 else (uit_kleur, 1.5)
        self.teken_boog(canvas, 34 + (w - 25)/2, cy + (h/2)/2, (w - 10)/2, (h/2)/2, 194, 126, k1, d1, cy, schaal, ox, oy)
        self.teken_lijn(canvas, 28, cy + 88 - 0.6*h/4, w - 68, cy + 78 - 0.3*h/2, k1, d1, cy, schaal, ox, oy)
        self.teken_lijn(canvas, 58, cy + 30 - 0.6*h/4, w - 40, cy + 30 - 0.3*h/2, k1, d1, cy, schaal, ox, oy)

        k2, d2 = (aan_kleur, 16) if s2 else (uit_kleur, 1.5)
        self.teken_boog(canvas, 25 + (w - 25)/2, (cy + 20 - h/2) + ((cy + 20) - (cy + 20 - h/2))/2, (w - 25)/2, ((cy + 20) - (cy + 20 - h/2))/2, 135, 70, k2, d2, cy, schaal, ox, oy)
        self.teken_lijn(canvas, 40, cy + 28 - 0.6*h/4, w - 62, cy + 28 - 0.3*h/2, k2, d2, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w + 8, cy - h/2 + 150, w + 4, cy + h/2 - 65, k2, d2, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w - 1, cy - h/2 + 120, w + 1, cy + h/2 - 75, k2, d2, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w + 8, cy - h/2 + 158, 8 + w, cy + h/2 - 26, k2, d2, cy, schaal, ox, oy)

        k3, d3 = (aan_kleur, 16) if s3 else (uit_kleur, 1.5)
        self.teken_lijn(canvas, 48, cy + 10 - h/2, w - 5, cy + 10 - h/2, k3, d3, cy, schaal, ox, oy)
        self.teken_lijn(canvas, 40, cy - 60 - 0.6*h/4, w - 65, cy - 55 - 0.3*h/2, k3, d3, cy, schaal, ox, oy)
        self.teken_lijn(canvas, 105, cy - 22 - 0.6*h/4, w + 5, cy - 30 - 0.3*h/2, k3, d3, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w + 2, cy - h/2 + 28, w, cy + h/2 - 180, k3, d3, cy, schaal, ox, oy)

        k4, d4 = (aan_kleur, 16) if s4 else (uit_kleur, 1.5)
        self.teken_lijn(canvas, w + 2, cy - h/2 + 28, w, cy + h/2 - 180, k4, d4, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w - 1, cy - h/2 + 62, w - 9, cy + h/2 - 136, k4, d4, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w + 8, cy - h/2 + 158, 8 + w, cy + h/2 - 26, k4, d4, cy, schaal, ox, oy)
        self.teken_lijn(canvas, 70, cy + 10 - 0.6*h/4, w - 22, cy - 1 - 0.3*h/2, k4, d4, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w + 8, cy - h/2 + 150, w + 4, cy + h/2 - 65, k4, d4, cy, schaal, ox, oy)
        self.teken_lijn(canvas, w - 1, cy - h/2 + 120, w + 1, cy + h/2 - 75, k4, d4, cy, schaal, ox, oy)
        self.teken_lijn(canvas, 105, cy - 22 - 0.6*h/4, w + 5, cy - 30 - 0.3*h/2, k4, d4, cy, schaal, ox, oy)

    def teken_tijd_en_score(self, nu):
        self.time_canvas.delete("all")
        tijd_str = nu.strftime("%H%M%S")

        # Uren & Minuten (4 grote cijfers) + Seconden (2 middelgrote cijfers)
        pos_hm = (10, 62, 134, 186)
        for idx in range(4):
            self.teken_4seg_cijfer(self.time_canvas, tijd_str[idx], self.time_on, self.time_off, 0.36, pos_hm[idx], 2)

        # Dubbele punt
        self.time_canvas.create_oval(122, 42, 127, 47, fill=self.time_on, outline="")
        self.time_canvas.create_oval(118, 64, 123, 69, fill=self.time_on, outline="")

        # Lopende seconden (SS)
        self.teken_4seg_cijfer(self.time_canvas, tijd_str[4], self.time_on, self.time_off, 0.25, 252, 20)
        self.teken_4seg_cijfer(self.time_canvas, tijd_str[5], self.time_on, self.time_off, 0.25, 290, 20)

        # Compacte 2-cijferige score rechtsboven
        score_str = f"{self.score:02d}"
        self.teken_4seg_cijfer(self.time_canvas, score_str[0], self.day_on, self.time_off, 0.20, 360, -4)
        self.teken_4seg_cijfer(self.time_canvas, score_str[1], self.day_on, self.time_off, 0.20, 392, -4)

    def teken_weekdag_venster(self):
        self.day_canvas.delete("all")
        val = self.binaire_waarde()

        if self.dag_geraden:
            self.day_canvas.configure(bg=self.day_lit_bg)
            self.teken_4seg_cijfer(
                self.day_canvas, str(self.huidige_weekdag_nummer()),
                self.day_on, self.day_off, 0.44, 185, -12
            )
        elif self.fout_knipper:
            self.day_canvas.configure(bg=self.day_err_bg)
            self.teken_4seg_cijfer(
                self.day_canvas, str(val),
                self.day_err, self.day_off, 0.44, 185, -12
            )
        elif val > 0:
            self.day_canvas.configure(bg=self.day_preview_bg)
            self.teken_4seg_cijfer(
                self.day_canvas, str(val),
                self.day_preview, self.day_off, 0.44, 185, -12
            )
        else:
            self.day_canvas.configure(bg=self.day_dark_bg)
            self.teken_4seg_cijfer(
                self.day_canvas, '',
                self.day_on, self.day_off, 0.44, 185, -12
            )

    def nieuwe_oefendag(self):
        self.oefen_modus = True
        self.dag_geraden = False
        self.fout_knipper = False
        self.bits = {'S3': 0, 'S2': 0, 'S1': 0}
        offset = random.randint(1, 6)
        self.huidige_datum = self.huidige_datum + timedelta(days=offset)
        self.update_knoppen_ui()
        self.teken_weekdag_venster()

    def zet_vandaag(self):
        self.oefen_modus = False
        self.dag_geraden = False
        self.fout_knipper = False
        self.bits = {'S3': 0, 'S2': 0, 'S1': 0}
        self.huidige_datum = datetime.now()
        self.update_knoppen_ui()
        self.teken_weekdag_venster()

    def update_klok(self):
        nu = datetime.now()
        if not self.oefen_modus and nu.day != self.huidige_datum.day:
            self.huidige_datum = nu
            self.dag_geraden = False
            self.bits = {'S3': 0, 'S2': 0, 'S1': 0}
            self.update_knoppen_ui()

        self.teken_tijd_en_score(nu)
        self.teken_weekdag_venster()
        self.root.after(200, self.update_klok)

if __name__ == "__main__":
    root = tk.Tk()
    app = BinaryWeekdayTrainerClock(root)
    root.mainloop()
