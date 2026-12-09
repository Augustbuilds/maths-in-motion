import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from template2 import *

EC, ER = np.array([1.3, -0.05]), 1.7           # eyeball
AY = EC[1]                                     # optical axis
XL = EC[0] - 1.08                              # lens position
H_OBJ = 1.0
U_FAR, U_NEAR = 3.65, 2.35


def obj_u(t):
    if t < 10.0:
        return U_FAR
    return U_FAR + (U_NEAR - U_FAR) * (0.5 - 0.5 * np.cos(0.55 * (t - 10.0)))


def retina_x(y):
    return EC[0] + np.sqrt(max(ER ** 2 - (y - AY) ** 2, 0)) - 0.06


V = retina_x(AY) - XL
F_FAR, F_NEAR = U_FAR * V / (U_FAR + V), U_NEAR * V / (U_NEAR + V)


class P156Eye(WonderLoop2):
    SUBJECT = "Biology"
    TOPIC = "How the Eye Sees"
    HOOK = ("How the eye sees: light from an object passes through the clear cornea and the lens, which bend it to a "
            "sharp point on the retina at the back of the eye, upside down. When you look at something closer, tiny "
            "muscles make the lens fatter so the image stays sharp. Your brain flips it the right way up.")
    CAPS = [("light from an object enters the eye", WHITE, 0.3, 4.6),
            ("the lens focuses it, upside down, on the retina", CYAN, 4.7, 9.6),
            ("closer things: the lens thickens to stay sharp", GREEN, 9.7, 99)]
    FACTS = [("your brain flips the image the right way up", WHITE),
             ("the retina has about 120 million light-sensing rods", AMBER),
             ("the cornea does most of the bending; the lens fine-tunes", CYAN)]

    def build(self):
        t = self.t
        # eyeball, cornea, retina, optic nerve
        eye = VGroup(Circle(ER, stroke_color=WHITE, stroke_width=4).move_to([*EC, 0]),
                     Arc(radius=0.95, start_angle=np.radians(125), angle=np.radians(110), stroke_color=CYAN, stroke_width=5)
                     .move_to([EC[0] - ER - 0.14, AY, 0]),
                     Arc(radius=ER - 0.06, start_angle=np.radians(-62), angle=np.radians(124), stroke_color=PINK, stroke_width=9)
                     .shift([*EC, 0]),
                     VMobject(stroke_color=PINK, stroke_width=6).set_points_as_corners(
                         [[EC[0] + ER - 0.1, AY - 0.18, 0], [EC[0] + ER + 0.55, AY - 0.55, 0]]),
                     VMobject(stroke_color=PINK, stroke_width=6).set_points_as_corners(
                         [[EC[0] + ER - 0.1, AY - 0.42, 0], [EC[0] + ER + 0.5, AY - 0.8, 0]]))
        self.reveal(eye, 0.2)
        for txt, col, pos, st in (("cornea", CYAN, [EC[0] - ER - 0.35, AY + 1.25], 0.6), ("lens", WHITE, [XL, AY + 2.05], 0.8),
                                  ("retina", PINK, [EC[0] + ER - 0.1, AY + 1.75], 1.0), ("to brain", PINK, [EC[0] + ER + 0.35, AY - 1.15], 1.2)):
            self.reveal(L(txt, 18, col, BOLD).move_to([*pos, 0]), st)
        self.reveal(Line([XL, AY + 0.75, 0], [XL, AY + 1.88, 0], stroke_color=WHITE, stroke_width=2, stroke_opacity=0.6), 0.8)

        def scene():
            tt = t.get_value(); g = VGroup(); a = stage(tt, 0.3, 0.6)
            u = obj_u(tt); xo = XL - u
            f = u * V / (u + V)
            thick = 0.28 + 0.3 * (1 / f - 1 / F_FAR) / (1 / F_NEAR - 1 / F_FAR)
            g.add(Ellipse(width=thick, height=1.3, stroke_color=WHITE, stroke_width=3).set_fill(CYAN, 0.45).move_to([XL, AY, 0]).set_stroke(opacity=a).set_fill(opacity=0.45 * a))
            # the object: an upright arrow
            g.add(fo(Arrow([xo, AY, 0], [xo, AY + H_OBJ, 0], buff=0, stroke_width=9, color=GREEN, max_tip_length_to_length_ratio=0.3), a))
            # rays from the tip, through three points of the lens, to the image on the retina
            yi = AY - H_OBJ * V / u
            img = np.array([retina_x(yi), yi])
            tip = np.array([xo, AY + H_OBJ])
            p1 = stage(tt, 1.0, 2.6); p2 = stage(tt, 4.8, 1.4)
            for hy, col in ((0.48, AMBER), (0.0, WHITE), (-0.48, AMBER)):
                lp = np.array([XL, AY + hy])
                if p1 > 1e-3:
                    end = tip + (lp - tip) * p1
                    g.add(Line([*tip, 0], [*end, 0], stroke_color=col, stroke_width=3, stroke_opacity=0.9))
                if p2 > 1e-3:
                    end = lp + (img - lp) * p2
                    g.add(Line([*lp, 0], [*end, 0], stroke_color=col, stroke_width=3, stroke_opacity=0.9))
            # the upside-down image on the retina
            ki = stage(tt, 6.1, 0.5)
            if ki > 1e-3:
                g.add(fo(Arrow([retina_x(AY) - 0.08, AY, 0], [img[0] - 0.08, img[1], 0], buff=0, stroke_width=7, color=GREEN,
                               max_tip_length_to_length_ratio=0.35), ki))
                g.add(fo(L("upside down!", 19, GREEN, BOLD).move_to([EC[0] + 0.2, AY - 2.05, 0]), ki * (1 - stage(tt, 9.4, 0.4))))
            # lens thickness readout
            kr = stage(tt, 10.0, 0.5)
            if kr > 1e-3:
                near = (1 / f - 1 / F_FAR) / (1 / F_NEAR - 1 / F_FAR)
                g.add(fo(VGroup(L("lens:", 20, WHITE), L("fatter" if near > 0.5 else "thinner", 20, CYAN, BOLD),
                                L("· object:", 20, WHITE), L("near" if near > 0.5 else "far", 20, GREEN, BOLD))
                         .arrange(RIGHT, buff=0.15).move_to([0, -2.75, 0]), kr))
            return g
        self.add(fast_redraw(scene))
