import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

W1 = ["The", "cat", "sat", "on", "the", "mat", "because", "it", "was", "hungry"]
W2 = W1[:-1] + ["warm"]
N = len(W1)
QX, KX = -3.2, -0.3
YS = np.linspace(2.05, -2.35, N)
IT = 7
SWAP = 6.0                                     # the last word changes here


def weights(version):
    w = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            w[i, j] = 0.35 * np.exp(-abs(i - j) / 1.2)
    links = {(2, 1): 1.2, (3, 5): 1.0, (5, 3): 0.6, (6, 9): 0.6, (8, 7): 0.9, (9, 7): 1.0, (1, 2): 0.6, (4, 5): 0.9, (0, 1): 0.8}
    for (i, j), v in links.items():
        w[i, j] += v
    w[IT, 1 if version == 1 else 5] += 2.4
    w[9, 1 if version == 1 else 5] += 0.9
    return w / w.sum(1, keepdims=True)


A1, A2 = weights(1), weights(2)
HX0, HY0, HC = 1.55, 0.95, 0.23               # heatmap top-left and cell size
Q0, QD = 11.6, 0.9


def query(t):
    if t < Q0:
        return IT
    k = int((t - Q0) / QD)
    return k if k < N else IT


def att(t):
    a = stage(t, SWAP, 0.8)
    return A1 * (1 - a) + A2 * a


class P208Attention(WonderLoop2):
    SUBJECT = "AI"
    TOPIC = "Attention in AI"
    HOOK = ("How does an AI know what 'it' means in a sentence? Attention. For every word, the model scores how relevant "
            "each other word is, then blends in their meaning by those scores. In 'the cat sat on the mat because it was "
            "hungry', 'it' looks at the cat. Change one word to 'warm' and 'it' looks at the mat instead.")
    CAPS = [("to understand 'it', the model scores every other word", WHITE, 0.3, 5.5),
            ("change one word and 'it' looks somewhere else", AMBER, 5.6, 11.4),
            ("every word does this at once: that's attention", GREEN, 11.5, 99)]
    FACTS = [("the T in GPT stands for transformer, built on attention", WHITE),
             ("models run dozens of attention 'heads' in parallel", CYAN),
             ("self-driving software uses attention across camera views", AMBER)]

    def build(self):
        t = self.t
        self.reveal(VGroup(L("reading", 16, WHITE).move_to([QX, 2.5, 0]), L("looks at", 16, WHITE).move_to([KX, 2.5, 0])), 0.1)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.1, 0.5)
            A = att(tt); q = query(tt)
            sw = stage(tt, SWAP, 0.8)
            words = lambda j: (W1[j] if sw < 0.5 else W2[j])
            # attention lines from the current word
            kl = stage(tt, 0.8, 0.6)
            for j in range(N):
                w = A[q, j]
                g.add(Line([QX + 0.68, YS[q], 0], [KX - 0.68, YS[j], 0], stroke_color=AMBER, stroke_width=1 + 16 * w,
                           stroke_opacity=kl * (0.12 + 0.88 * min(1, w * 2.2))))
            # word columns
            for j in range(N):
                last = j == N - 1
                for x, side in ((QX, 0), (KX, 1)):
                    col = WHITE
                    if side == 0 and j == q:
                        col = AMBER
                    if side == 1:
                        col = interpolate_color(ManimColor(WHITE), ManimColor(GREEN), min(1, A[q, j] * 2.2) * kl)
                    if last and 0 < sw < 1:
                        g.add(L(W1[j], 19, PINK, BOLD).move_to([x, YS[j] + 0.3 * sw, 0]).set_opacity(a * (1 - sw) ** 2))
                        g.add(L(W2[j], 19, PINK, BOLD).move_to([x, YS[j] - 0.3 * (1 - sw), 0]).set_opacity(a * sw ** 2))
                    else:
                        c2 = PINK if (last and tt > SWAP - 0.3 and tt < SWAP + 3.5) else col
                        g.add(L(words(j), 19, c2, BOLD if (side == 0 and j == q) or (side == 1 and A[q, j] > 0.3) else NORMAL).move_to([x, YS[j], 0]).set_opacity(a))
            g.add(fo(SurroundingRectangle(L(words(q), 19, AMBER, BOLD).move_to([QX, YS[q], 0]), buff=0.08, color=AMBER, stroke_width=2.5, corner_radius=0.06), a))
            # strongest link readout
            j = int(np.argmax(A[q] * (np.arange(N) != q)))
            g.add(fo(VGroup(VGroup(L(f"'{words(q)}'", 19, AMBER, BOLD), L("→", 19, WHITE), L(f"'{words(j)}'", 19, GREEN, BOLD)).arrange(RIGHT, buff=0.14),
                            L(f"{A[q, j] * 100:.0f}% of its attention", 16, WHITE)).arrange(DOWN, buff=0.12).move_to([2.7, 1.75, 0]), stage(tt, 1.2, 0.5)))
            # heatmap of all words at once
            kh = stage(tt, Q0 - 0.2, 0.5)
            if kh > 1e-3:
                done = min(N, int((tt - Q0) / QD) + 1) if tt >= Q0 else 0
                for r in range(N):
                    for c in range(N):
                        on = r < done
                        g.add(Square(HC, stroke_color=WHITE, stroke_width=0.6, stroke_opacity=0.25 * kh)
                              .set_fill(GREEN, (0.04 + 0.96 * min(1, A[r, c] * 2.2)) * kh if on else 0.0)
                              .move_to([HX0 + (c + 0.5) * HC, HY0 - (r + 0.5) * HC, 0]))
                if q < N and tt >= Q0:
                    g.add(Rectangle(width=N * HC, height=HC, stroke_color=AMBER, stroke_width=2.5).move_to([HX0 + N * HC / 2, HY0 - (q + 0.5) * HC, 0]).set_stroke(opacity=kh))
                g.add(fo(L("every word × every word", 15, WHITE).move_to([HX0 + N * HC / 2, HY0 - N * HC - 0.3, 0]), kh))
            return g
        self.add(fast_redraw(scene))
