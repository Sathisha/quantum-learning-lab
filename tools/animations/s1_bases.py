from common import *


class BasesAreDiameters(Scene):
    def construct(self):
        title = txt("Bases are diameters", 40).to_edge(UP, buff=0.35)
        self.play(Write(title), run_time=1)

        # ---- part 1: why θ/2 — left: the vector in C² (real amplitudes); right: the Bloch sphere
        B = Bloch(c=[3.1, -0.15, 0], r=2.0)
        sph = B.frame()
        o = np.array([-5.6, -2.2, 0]); L = 3.4
        axes = VGroup(Arrow(o, o + [L + 0.4, 0, 0], buff=0, color=LINE, stroke_width=3),
                      Arrow(o, o + [0, L + 0.4, 0], buff=0, color=LINE, stroke_width=3),
                      Arc(radius=L, start_angle=0, angle=PI / 2, arc_center=o, color=LINE, stroke_width=2))
        ax_lab = VGroup(txt("amplitude of |0⟩", 20, MUT).next_to(o + [L, 0, 0], DOWN, buff=0.15),
                        txt("amplitude of |1⟩", 20, MUT).rotate(PI / 2).next_to(o + [0, L / 2, 0], LEFT, buff=0.15),
                        txt("|0⟩", 22, MUT).next_to(o + [L, 0, 0], UR, buff=0.05),
                        txt("|1⟩", 22, MUT).next_to(o + [0, L, 0], UL, buff=0.05))
        panel_t = VGroup()
        sph_t = VGroup()
        th = ValueTracker(0)
        vec = always_redraw(lambda: Arrow(o, o + L * np.array([np.cos(th.get_value() / 2), np.sin(th.get_value() / 2), 0]),
                                          buff=0, color=BLUE, stroke_width=7, max_tip_length_to_length_ratio=0.1))
        arc_l = always_redraw(lambda: Arc(radius=0.9, start_angle=0, angle=max(th.get_value() / 2, 1e-3), arc_center=o, color=AMB, stroke_width=4))
        pt = always_redraw(lambda: B.arrow([np.sin(th.get_value()), 0, np.cos(th.get_value())]))
        arc_r = always_redraw(lambda: ParametricFunction(lambda t: B.P(0.42 * np.array([np.sin(t), 0, np.cos(t)])),
                                                         t_range=[0, max(th.get_value(), 1e-3)], color=AMB, stroke_width=4))
        read_l = always_redraw(lambda: txt(f"the vector in ℂ²:  θ/2 = {np.degrees(th.get_value()) / 2:5.1f}°", 26, AMB).move_to([-3.9, 2.55, 0]))
        read_r = always_redraw(lambda: txt(f"the point on the sphere:  θ = {np.degrees(th.get_value()):5.1f}°", 26, AMB).move_to([3.1, 2.55, 0]))
        amp = always_redraw(lambda: txt(f"cos(θ/2)|0⟩ + sin(θ/2)|1⟩   →   P(0) = cos²(θ/2) = {np.cos(th.get_value() / 2) ** 2:.2f}",
                                        24, INK).to_edge(DOWN, buff=0.35))
        self.play(FadeIn(sph), FadeIn(axes), FadeIn(ax_lab), FadeIn(panel_t), FadeIn(sph_t), run_time=1.2)
        self.add(arc_l, arc_r, vec, pt, read_l, read_r, amp)
        self.wait(1.2)
        self.play(th.animate.set_value(PI / 2), run_time=3, rate_func=smooth)
        note = txt("|+⟩: 45° between the vectors, 90° on the sphere", 24, GRN).move_to([0, -2.85, 0]).set_z_index(2)
        self.play(FadeIn(note)); self.wait(1.8); self.play(FadeOut(note))
        self.play(th.animate.set_value(PI), run_time=3, rate_func=smooth)
        key = txt("|1⟩ is 90° from |0⟩ as a vector, but 180° away on the sphere", 24, GRN).move_to([0, -2.85, 0]).set_z_index(2)
        self.play(FadeIn(key)); self.wait(2.2)
        rule = txt("Opposite points on the sphere = orthogonal vectors. That is why the formula uses θ/2.", 26, INK).scale_to_fit_width(12.6).to_edge(DOWN, buff=0.35)
        self.play(FadeOut(key), FadeOut(amp), FadeIn(rule)); self.wait(3)

        # ---- part 2: the three standard bases as three diameters
        left = VGroup(axes, ax_lab, panel_t, vec, arc_l, read_l)
        self.remove(arc_r, pt, read_r)
        self.play(FadeOut(left), FadeOut(sph_t), FadeOut(rule), run_time=1)
        B2 = Bloch(c=[-2.2, -0.35, 0], r=2.4)
        self.play(sph.animate.move_to(B2.c).scale(2.4 / 2.25), run_time=1.2)
        self.remove(sph); sph2 = B2.frame(); self.add(sph2)
        rows = [("Z basis", "|0⟩, |1⟩", "e₁, e₂", [0, 0, 1], BLUE),
                ("X basis", "|+⟩, |−⟩", "h₊, h₋", [1, 0, 0], MAG),
                ("Y basis", "|+i⟩, |−i⟩", "c₊, c₋", [0, 1, 0], GRN)]
        table = VGroup()
        for i, (name, kets, lin, v, col) in enumerate(rows):
            d = B2.diameter(v, col)
            row = VGroup(txt(name, 28, col), txt(kets, 26, INK), txt(f"bold: {lin}", 20, MUT)).arrange(RIGHT, buff=0.35)
            row.scale_to_fit_width(min(row.width, 5.4)).move_to([3.95, 1.6 - 1.05 * i, 0]).align_to([1.25, 0, 0], LEFT)
            self.play(Create(d), FadeIn(row, shift=LEFT * 0.3), run_time=1.3)
            table.add(row); self.wait(0.8)
        msg = VGroup(txt("Each diameter is an orthonormal basis:", 24, INK),
                     txt("two opposite points, ⟨b₁|b₂⟩ = 0.", 24, INK),
                     txt("Each one is a possible measurement.", 24, INK)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        msg.scale_to_fit_width(5.4).move_to([3.95, -1.75, 0])
        self.play(FadeIn(msg)); self.wait(2.5)

        # ---- part 3: a quarter turn apart -> overlap 1/2
        self.play(FadeOut(msg))
        a0, ap = B2.arrow([0, 0, 1], BLUE), B2.arrow([1, 0, 0], MAG)
        q = ParametricFunction(lambda t: B2.P(0.6 * np.array([np.sin(t), 0, np.cos(t)])), t_range=[0, PI / 2], color=AMB, stroke_width=5)
        ov = VGroup(txt("A quarter turn apart:", 24, INK),
                    txt("|⟨0|+⟩|² = cos²(90°/2) = ½", 26, AMB),
                    txt("In general |⟨χ|ψ⟩|² = (1 + n·m)/2", 22, MUT)).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        ov.move_to([3.95, -1.75, 0])
        self.play(GrowArrow(a0), GrowArrow(ap), Create(q), FadeIn(ov), run_time=1.5)
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1)
