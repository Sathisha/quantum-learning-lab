from common import *

GATES = [
    ("X", X, "[[0, 1], [1, 0]]", "|+⟩ (λ = +1),  |−⟩ (λ = −1)", "x-axis"),
    ("Z", Z, "[[1, 0], [0, −1]]", "|0⟩ (λ = +1),  |1⟩ (λ = −1)", "z-axis"),
    ("H", H, "(1/√2)[[1, 1], [1, −1]]", "at 22.5° in the plane (λ = ±1)", "halfway between x and z"),
    ("S", S, "[[1, 0], [0, i]]", "|0⟩ (λ = 1),  |1⟩ (λ = i)", "z-axis"),
    ("T", T, "[[1, 0], [0, e^(iπ/4)]]", "|0⟩ (λ = 1),  |1⟩ (λ = e^(iπ/4))", "z-axis"),
]


class GatesAreRotations(Scene):
    def construct(self):
        title = txt("Gates are rotations of the sphere", 38).to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=1)
        B = Bloch(c=[-3.2, -0.35, 0], r=2.45)
        self.play(FadeIn(B.frame()), run_time=0.8)
        intro = VGroup(txt("A gate turns the whole sphere.", 26),
                       txt("Its eigenvectors are the two ends", 26),
                       txt("of the axis: they stay put.", 26),
                       txt("The turn = the phase between", 26),
                       txt("its two eigenvalues, arg(λ₂/λ₁).", 26, AMB)).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        intro.move_to([3.6, 0.2, 0])
        self.play(FadeIn(intro)); self.wait(3.5); self.play(FadeOut(intro))

        psi0 = state(np.pi / 3, 2 * np.pi / 3)
        b0 = bloch(psi0)
        vt = VecTracker(b0)
        arrow = always_redraw(lambda: B.arrow(vt.get()))
        start_dot = Dot(B.P(b0), radius=0.07, color=BLUE).set_opacity(0.5)
        lab = txt("|ψ⟩", 24, BLUE).next_to(B.P(b0), UR, buff=0.08)
        self.play(FadeIn(arrow), FadeIn(start_dot), FadeIn(lab), run_time=0.6)
        for name, U, mat, eig, axis_name in GATES:
            n, g, w, V = axis_angle(U)
            end = rod(b0, n, g)
            assert np.allclose(end, bloch(U @ psi0)), name          # the picture matches the algebra
            vt.reset(b0, n)
            ax = B.diameter(n * 1.12, AMB, 5)
            ev = B.arrow(n, GRN, 5)
            panel = VGroup(txt(f"Gate {name}", 40, AMB),
                           txt(mat, 24, INK),
                           txt("eigenvectors:", 22, MUT), txt(eig, 24, GRN),
                           txt(f"axis: {axis_name}", 24, INK),
                           txt(f"turn: {round(np.degrees(g))}°", 30, AMB)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
            panel.scale_to_fit_width(min(panel.width, 5.6)).move_to([3.6, 0.1, 0])
            self.play(FadeIn(panel), Create(ax), GrowArrow(ev), run_time=1.2)
            trail = TracedPath(lambda: B.P(vt.get()), stroke_color=BLUE, stroke_width=3, dissipating_time=None)
            self.add(trail)
            self.play(vt.t.animate.set_value(g), run_time=2.6, rate_func=smooth)
            note = txt("green: on the axis, did not move", 22, GRN).next_to(panel, DOWN, buff=0.35, aligned_edge=LEFT)
            self.play(FadeIn(note), run_time=0.5); self.wait(1.6)
            self.play(FadeOut(panel), FadeOut(ax), FadeOut(ev), FadeOut(note), FadeOut(trail), vt.t.animate.set_value(0), run_time=1)
            self.remove(trail)

        # conjugation: H carries Z's axis onto X's axis, so HZH = X
        self.play(FadeOut(arrow), FadeOut(start_dot), FadeOut(lab), run_time=0.5)
        hn, hg, _, _ = axis_angle(H)
        lt = VecTracker([0, 0, 1]); lt.reset([0, 0, 1], hn)
        zline = always_redraw(lambda: B.diameter(lt.get() * 1.12, BLUE, 6))
        hax = B.diameter(hn * 1.12, AMB, 4)
        panel = VGroup(txt("HZH = X", 40, AMB), txt("Z turns about the z-axis.", 24),
                       txt("H swaps the z and x axes,", 24), txt("so H Z H turns about x: it is X.", 24),
                       txt("Conjugating moves the axis and", 22, MUT), txt("keeps the eigenvalues.", 22, MUT)).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        panel.move_to([3.6, 0.1, 0])
        self.add(zline); self.play(FadeIn(panel), Create(hax), run_time=1)
        self.play(lt.t.animate.set_value(hg), run_time=2.5, rate_func=smooth)
        assert np.allclose(rod(np.array([0, 0, 1.0]), hn, hg), [1, 0, 0])
        xl = txt("Z's axis is now the x-axis", 22, BLUE).next_to(B.P([1.1, 0, 0]), DOWN, buff=0.25)
        self.play(FadeIn(xl)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1)
