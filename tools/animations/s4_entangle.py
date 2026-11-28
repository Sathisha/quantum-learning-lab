from common import *

CNOT = np.kron(np.diag([1, 0]), I2) + np.kron(np.diag([0, 1]), X)
LBL = ["00", "01", "10", "11"]


class Entanglement(Scene):
    def construct(self):
        title = txt("Entanglement: building |Φ⁺⟩ and measuring it", 34).to_edge(UP, buff=0.3)
        self.play(Write(title), run_time=1)
        # circuit (top wire = first qubit = left label)
        y0, y1, xa, xb = 1.9, 0.9, -6.4, -1.0
        wires = VGroup(Line([xa, y0, 0], [xb, y0, 0], color=MUT), Line([xa, y1, 0], [xb, y1, 0], color=MUT),
                       txt("q₀ |0⟩", 24, MUT).next_to([xa, y0, 0], LEFT, buff=0.1),
                       txt("q₁ |0⟩", 24, MUT).next_to([xa, y1, 0], LEFT, buff=0.1))
        wires.shift(RIGHT * 0.8)
        hbox = VGroup(Square(0.6, color=AMB, fill_color=BG, fill_opacity=1), txt("H", 28, AMB)).move_to([-4.0, y0, 0])
        cx = -2.4
        cnot = VGroup(Line([cx, y0, 0], [cx, y1 - 0.25, 0], color=AMB, stroke_width=3), Dot([cx, y0, 0], color=AMB, radius=0.1),
                      Circle(0.25, color=AMB, stroke_width=3).move_to([cx, y1, 0]), Line([cx - 0.25, y1, 0], [cx + 0.25, y1, 0], color=AMB, stroke_width=3))
        self.play(FadeIn(wires), FadeIn(hbox), FadeIn(cnot))
        marker = Line([-5.0, 2.35, 0], [-5.0, 0.45, 0], color=GRN, stroke_width=3)
        self.add(marker)

        # amplitude bars
        amps = ValueTracker(0)  # unused tracker keeps API simple
        cur = {"v": np.array([1, 0, 0, 0], complex)}
        bx, by, W = 1.2, 0.9, 0.85
        def bar_group():
            g = VGroup()
            for i, a in enumerate(cur["v"]):
                h = 1.6 * a.real
                x = bx + i * 1.35
                g.add(Rectangle(width=W, height=max(abs(h), 1e-3), fill_color=BLUE if h >= 0 else MAG, fill_opacity=0.75, stroke_width=0)
                      .move_to([x, by + h / 2, 0]))
                g.add(txt(f"|{LBL[i]}⟩", 22, MUT).move_to([x, by - 0.35 - (0.0 if h >= 0 else abs(h)), 0]))
                g.add(txt(fmt(a, 3), 20, INK).move_to([x, by + h + (0.22 if h >= 0 else -0.22), 0]) if abs(a) > 1e-9 else VMobject())
            g.add(Line([bx - 0.6, by, 0], [bx + 3 * 1.35 + 0.6, by, 0], color=LINE))
            return g
        bars = always_redraw(bar_group)
        self.add(bars)
        grid_t = txt("test: a, b, c, d = the four amplitudes", 20, MUT).move_to([3.9, -0.55, 0])
        self.add(grid_t)
        def test_text(v, name):
            a, b, c, d = v
            det = a * d - b * c
            ok = abs(det) < 1e-9
            return VGroup(txt(f"ad − bc = {fmt(det, 3)}", 26, AMB),
                          txt(("product: " if ok else "ENTANGLED: ") + name, 26, GRN if ok else RED)).arrange(DOWN, buff=0.12).move_to([3.9, -1.35, 0])
        verdict = test_text(cur["v"], "|0⟩|0⟩"); self.play(FadeIn(verdict)); self.wait(1.5)

        for gate, xpos, newv, name, cap in [
                (np.kron(H, I2), -4.0, None, "|+⟩|0⟩", "H on q₀: (|00⟩ + |10⟩)/√2"),
                (CNOT, cx, None, "no |a⟩|b⟩ fits", "CNOT: (|00⟩ + |11⟩)/√2 = |Φ⁺⟩")]:
            v = gate @ cur["v"]
            c = txt(cap, 26, INK).move_to([-3.4, -0.4, 0])
            self.play(marker.animate.set_x(xpos + 0.55), FadeIn(c), run_time=1)
            cur["v"] = v
            nv = test_text(v, name)
            self.play(Transform(verdict, nv), run_time=1); self.wait(2.2); self.play(FadeOut(c))
        phi = cur["v"]; assert np.allclose(phi, [1 / S2, 0, 0, 1 / S2])
        why = VGroup(txt("H alone keeps a product.", 22, MUT), txt("Only the CNOT creates entanglement.", 22, MUT)).arrange(DOWN, aligned_edge=LEFT).move_to([-3.4, -0.5, 0])
        self.play(FadeIn(why)); self.wait(2.5); self.play(FadeOut(why))

        # ---- shots in two bases
        rng = np.random.default_rng(5)
        def run(probs, labels, header):
            hdr = txt(header, 24, INK).move_to([-3.4, -0.45, 0])
            cnt = [0] * 4; row = VGroup()
            self.play(FadeIn(hdr))
            outs = rng.choice(4, size=24, p=probs)
            for k, o in enumerate(outs):
                cnt[o] += 1
                s = txt(labels[o], 22, BLUE if labels[o][0] == labels[o][1] else RED)
                s.move_to([-6.2 + (k % 12) * 0.66, -1.3 - 0.5 * (k // 12), 0]); row.add(s)
                self.play(FadeIn(s), run_time=0.11)
            tal = txt("   ".join(f"{labels[i]}: {cnt[i]}" for i in range(4)), 22, AMB).move_to([-3.4, -2.55, 0])
            self.play(FadeIn(tal)); self.wait(1.5)
            return VGroup(hdr, row, tal), cnt
        pz = np.abs(phi) ** 2
        g1, cz = run(pz, ["00", "01", "10", "11"], "Measure both in Z, 24 times:")
        assert cz[1] == cz[2] == 0
        same = txt("Each qubit alone: a fair coin.  Together: they always agree.", 24, GRN).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(same)); self.wait(2.5); self.play(FadeOut(g1), FadeOut(same))
        px = np.abs(np.kron(H, H) @ phi) ** 2      # H on both wires = measuring both in X
        assert np.allclose(px, [0.5, 0, 0, 0.5])
        g2, cx_ = run(px, ["++", "+−", "−+", "−−"], "Now both in X (H on each wire first):")
        assert cx_[1] == cx_[2] == 0
        end = VGroup(txt("They agree in the X basis too. No 'pre-agreed coins' story fits every basis,", 22, GRN),
                     txt("yet neither qubit alone shows anything but 50/50, so no message is sent.", 22, GRN)).arrange(DOWN, buff=0.08).to_edge(DOWN, buff=0.2)
        self.play(FadeIn(end)); self.wait(4)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1)
