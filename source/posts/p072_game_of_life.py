import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template import *

NC, NR, CS = 46, 26, 0.162
X0, Y0 = -NC * CS / 2, 2.95                 # top-left
T_RUN, GEN_DT = 4.2, 0.1
D = 19.0
rng = np.random.default_rng(17)
G0 = (rng.random((NR, NC)) < 0.3).astype(np.uint8)
glider = np.array([[0, 1, 0], [0, 0, 1], [1, 1, 1]], np.uint8)
G0[1:4, 1:4] = glider


def step(g):
    n = sum(np.roll(np.roll(g, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))
    return ((n == 3) | ((g == 1) & (n == 2))).astype(np.uint8)


GENS = [G0]
for _ in range(int((D - T_RUN) / GEN_DT) + 2):
    GENS.append(step(GENS[-1]))
GC = np.array(ManimColor(GREEN).to_rgb()) * 255; CC = np.array(ManimColor(CYAN).to_rgb()) * 255


class P072GameOfLife(WonderLoop):
    SUBJECT = "Computer Science"
    TOPIC = "Game of Life"
    DURATION = D
    HOOK = ("A grid of cells and two rules: a live cell with 2 or 3 neighbours survives, an empty cell with "
            "exactly 3 comes alive. That's it. Yet out of it crawl gliders, oscillators and endless complexity.")

    def build(self):
        t = self.t

        def board():
            tt = t.get_value(); fk = self.kf()
            gen = int(max(tt - T_RUN, 0) / GEN_DT)
            g = GENS[min(gen, len(GENS) - 1)]; prev = GENS[max(min(gen, len(GENS) - 1) - 1, 0)]
            a = stage(tt, 1.2, 1.2)
            img = np.zeros((NR, NC, 4), np.uint8)
            born = (g == 1) & (prev == 0) & (gen > 0)
            img[g == 1, :3] = GC.astype(np.uint8); img[born, :3] = CC.astype(np.uint8)
            img[g == 1, 3] = int(235 * a * fk)
            im = ImageMobject(img); im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
            im.stretch_to_fit_width(NC * CS).stretch_to_fit_height(NR * CS)
            return Group(im.move_to([0, Y0 - NR * CS / 2, 0]))
        self.add(redraw_group(board))
        grid = VGroup(*[Line([X0 + i * CS, Y0, 0], [X0 + i * CS, Y0 - NR * CS, 0]) for i in range(NC + 1)],
                      *[Line([X0, Y0 - j * CS, 0], [X0 + NC * CS, Y0 - j * CS, 0]) for j in range(NR + 1)]).set_stroke(WHITE, 0.6, opacity=0.12)
        self.reveal(grid, 0.3, 0.8)

        def ro():
            tt = t.get_value(); fk = self.k(T_RUN)
            gen = min(int(max(tt - T_RUN, 0) / GEN_DT), len(GENS) - 1)
            return VGroup(T("generation", size=15, opacity=0.7), Integer(gen, font_size=34, color=GREEN),
                          T("alive", size=15, opacity=0.7), Integer(int(GENS[gen].sum()), font_size=34, color=GREEN)).arrange(RIGHT, buff=0.18).move_to([0, -1.75, 0]).set_opacity(fk)
        self.add(always_redraw(ro))
        rules = VGroup(VGroup(T("survive", size=17, color=GREEN, weight=BOLD), T("2 or 3 live neighbours", size=14, opacity=0.75)).arrange(DOWN, buff=0.05),
                       VGroup(T("born", size=17, color=CYAN, weight=BOLD), T("exactly 3 live neighbours", size=14, opacity=0.75)).arrange(DOWN, buff=0.05),
                       VGroup(T("die", size=17, color=PINK, weight=BOLD), T("any other number", size=14, opacity=0.75)).arrange(DOWN, buff=0.05)).arrange(RIGHT, buff=0.7)
        rules.move_to([0, -2.6, 0])
        for i, r in enumerate(rules): self.reveal(r, 2.2 + 0.5 * i)
        self.reveal(T("John Conway · 1970", size=15, color=AMBER).move_to([0, -3.4, 0]), T_RUN + 5.0)
