from common import *


class Measurement(Scene):
    def bars(self, labels, probs, colors, origin):
        """Theory bars (outlined) plus observed-frequency bars that fill as shots come in."""
        self.counts = [ValueTracker(0) for _ in labels]; self.total = ValueTracker(0)
        W, Hh, gap = 0.9, 2.6, 1.0
        g = VGroup()
        for i, (l, p, c) in enumerate(zip(labels, probs, colors)):
            x = origin[0] + i * 1.9
            base = np.array([x, origin[1], 0])
            g.add(Rectangle(width=W, height=Hh * p, color=c, stroke_width=3).move_to(base + [0, Hh * p / 2, 0]))
            g.add(txt(l, 24, c).next_to(base, DOWN, buff=0.15))
            g.add(txt(f"P = {p:.3f}".rstrip("0").rstrip("."), 22, INK).next_to(base + [0, Hh * p, 0], UP, buff=0.1))
        fill = always_redraw(lambda: VGroup(*[
            Rectangle(width=0.9, height=max(1e-3, 2.6 * self.counts[i].get_value() / max(1, self.total.get_value())),
                      fill_color=colors[i], fill_opacity=0.55, stroke_width=0)
            .move_to([origin[0] + i * 1.9, origin[1] + 1.3 * self.counts[i].get_value() / max(1, self.total.get_value()), 0])
            for i in range(len(labels))]))
        tally = always_redraw(lambda: txt("shots   " + "     ".join(f"{labels[i]}: {int(self.counts[i].get_value())}" for i in range(len(labels))),
                                          22, MUT).move_to([origin[0] + 0.95, origin[1] - 0.85, 0]))
        return g, fill, tally

    def shots(self, outcomes):
        for o in outcomes:
            self.play(self.counts[o].animate.increment_value(1), self.total.animate.increment_value(1), run_time=0.09, rate_func=linear)

    def construct(self):
        title = txt("Measurement: a shadow on a diameter", 36).to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=1)
        B = Bloch(c=[-3.4, -0.35, 0], r=2.4)
        frame = B.frame(); self.play(FadeIn(frame), run_time=0.8)
        th = np.pi / 3
        psi = state(th, 0); b = bloch(psi)
        arrow = B.arrow(b); self.play(GrowArrow(arrow))
        st = txt("|ψ⟩ = (√3/2)|0⟩ + (1/2)|1⟩,  60° from |0⟩", 24, BLUE).move_to([2.9, 2.55, 0])
        self.play(FadeIn(st))
        rng = np.random.default_rng(11)

        # ---- Z basis
        zd = B.diameter([0, 0, 1], BLUE, 5)
        foot = B.P([0, 0, b[2]])
        proj = DashedLine(B.P(b), foot, color=INK, stroke_width=3)
        cap = VGroup(txt("Measure in the Z basis (the z diameter).", 24),
                     txt("Shadow on the z-axis: z = cos 60° = 0.5", 24, AMB),
                     txt("P(0) = (1 + z)/2 = 0.75,  P(1) = 0.25", 24, AMB)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        cap.move_to([2.9, 1.55, 0])
        self.play(Create(zd), FadeIn(cap[0])); self.play(Create(proj), FadeIn(Dot(foot, color=AMB)), FadeIn(cap[1])); self.play(FadeIn(cap[2]))
        p0 = abs(psi[0]) ** 2; assert np.isclose(p0, 0.75)
        g, fill, tally = self.bars(["0", "1"], [p0, 1 - p0], [BLUE, MAG], np.array([1.6, -2.4, 0]))
        self.play(FadeIn(g)); self.add(fill, tally)
        outs = list((rng.random(40) > p0).astype(int)); self.shots(outs)
        self.wait(0.6)
        last = outs[-1]
        col = txt(f"After the last shot (outcome {last}) the state IS |{last}⟩: it collapses.", 22, GRN).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(col), Transform(arrow, B.arrow([0, 0, 1 - 2 * last], GRN)), run_time=1.2)
        self.wait(2)
        self.play(*[FadeOut(m) for m in [zd, proj, cap, g, fill, tally, col, arrow]] + [FadeOut(m) for m in self.mobjects if isinstance(m, Dot)], run_time=0.8)
        self.remove(fill, tally)

        # ---- X basis, then the hardware way: H, then Z
        vt = VecTracker(b); arr = always_redraw(lambda: B.arrow(vt.get()))
        self.add(arr)
        xt = VecTracker([1, 0, 0]); xd = always_redraw(lambda: B.diameter(xt.get(), MAG, 5))
        foot = B.P([b[0], 0, 0])
        proj = DashedLine(B.P(b), foot, color=INK, stroke_width=3)
        pp = (1 + b[0]) / 2; assert np.isclose(pp, abs(np.vdot(KP, psi)) ** 2)
        cap = VGroup(txt("Same state, X basis (the x diameter).", 24),
                     txt("Shadow on the x-axis: x = sin 60° ≈ 0.866", 24, AMB),
                     txt(f"P(+) = (1 + x)/2 ≈ {pp:.3f},  P(−) ≈ {1 - pp:.3f}", 24, AMB)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        cap.move_to([2.9, 1.55, 0])
        self.play(Create(xd), FadeIn(cap[0])); d = Dot(foot, color=AMB); self.play(Create(proj), FadeIn(d), FadeIn(cap[1])); self.play(FadeIn(cap[2]))
        self.wait(1.5)
        hw = VGroup(txt("Hardware only measures Z.", 24, INK), txt("So apply H first: it turns the x diameter onto z.", 24, INK)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        hw.move_to([2.9, 1.55, 0])
        hn, hg, _, _ = axis_angle(H)
        vt.reset(b, hn); xt.reset([1, 0, 0], hn)
        hax = B.diameter(hn * 1.1, AMB, 3)
        self.play(FadeOut(cap), FadeOut(proj), FadeOut(d), FadeIn(hw), Create(hax))
        self.play(vt.t.animate.set_value(hg), xt.t.animate.set_value(hg), run_time=2.5, rate_func=smooth)
        bh = bloch(H @ psi); assert np.allclose(vt.get(), bh) and np.isclose((1 + bh[2]) / 2, pp)
        foot2 = B.P([0, 0, bh[2]]); proj2 = DashedLine(B.P(bh), foot2, color=INK, stroke_width=3)
        res = txt(f"Now measure Z:  P(0) ≈ {pp:.3f} = the old P(+)", 24, AMB).move_to([2.9, 0.85, 0])
        self.play(FadeOut(hax), Create(proj2), FadeIn(Dot(foot2, color=AMB)), FadeIn(res))
        g, fill, tally = self.bars(["0 (+)", "1 (−)"], [pp, 1 - pp], [MAG, BLUE], np.array([1.6, -2.4, 0]))
        self.play(FadeIn(g)); self.add(fill, tally)
        self.shots(list((rng.random(40) > pp).astype(int)))
        end = txt("Same state, different basis, different odds: relative phase and direction matter.", 22, GRN).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(end)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1)
