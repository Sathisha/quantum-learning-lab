/* Quantum Learning Lab: shared interactive library (no dependencies).
   Sections: utilities · page chrome (mode, theme, reveal) · quiz & flashcards · Fig (2D canvas)
   · Stepper (scene player) · Sim (state-vector simulator) · amplitude bars · circuit drawing
   · CircuitStepper widget · Bloch sphere widget · widget registry. */
(function () {
  "use strict";
  const QL = (window.QL = window.QL || {});
  const store = {
    get(k, d) { try { const v = localStorage.getItem("ql:" + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem("ql:" + k, JSON.stringify(v)); } catch (e) {} },
  };
  QL.store = store;

  /* ---------------- utilities ---------------- */
  const el = (tag, attrs, ...kids) => {
    const e = document.createElement(tag);
    if (attrs) for (const k in attrs) {
      if (k === "html") e.innerHTML = attrs[k];
      else if (k === "class") e.className = attrs[k];
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), attrs[k]);
      else if (attrs[k] !== false && attrs[k] != null) e.setAttribute(k, attrs[k]);
    }
    for (const c of kids.flat()) if (c != null) e.append(c.nodeType ? c : document.createTextNode(c));
    return e;
  };
  QL.el = el;
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  QL.css = css;
  QL.isDark = () => {
    const t = document.documentElement.dataset.theme;
    if (t === "dark") return true; if (t === "light") return false;
    return matchMedia("(prefers-color-scheme: dark)").matches;
  };
  // phase -> hue. 0 -> blue (222), pi -> amber (42)
  QL.phaseColor = (arg, light) => {
    let h = (222 + (arg * 180) / Math.PI) % 360; if (h < 0) h += 360;
    const dark = QL.isDark();
    return `hsl(${h.toFixed(0)} ${dark ? 80 : 72}% ${light ? (dark ? 70 : 62) : dark ? 62 : 47}%)`;
  };
  const TAU = Math.PI * 2;
  QL.TAU = TAU;
  // complex numbers as [re, im]
  const C = (QL.C = {
    add: (a, b) => [a[0] + b[0], a[1] + b[1]],
    sub: (a, b) => [a[0] - b[0], a[1] - b[1]],
    mul: (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]],
    conj: (a) => [a[0], -a[1]],
    abs: (a) => Math.hypot(a[0], a[1]),
    arg: (a) => Math.atan2(a[1], a[0]),
    exp: (t) => [Math.cos(t), Math.sin(t)],
    scale: (a, s) => [a[0] * s, a[1] * s],
    div: (a, b) => { const d = b[0] * b[0] + b[1] * b[1]; return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d]; },
  });
  // pretty numbers: recognise common surds
  const NICE = [[0, "0"], [1, "1"], [0.5, "½"], [Math.SQRT1_2, "1/√2"], [Math.sqrt(3) / 2, "√3/2"], [0.25, "¼"], [0.75, "¾"], [1 / Math.sqrt(3), "1/√3"], [Math.sqrt(2 / 3), "√(2/3)"], [1 / 3, "⅓"], [2 / 3, "⅔"], [1 / (2 * Math.SQRT2), "1/(2√2)"], [0.125, "⅛"], [0.375, "⅜"], [0.625, "⅝"], [0.875, "⅞"], [Math.SQRT2, "√2"], [Math.sqrt(3), "√3"], [2, "2"], [3, "3"], [4, "4"], [1 / 6, "⅙"], [5 / 6, "⅚"], [0.2, "0.2"], [0.4, "0.4"], [0.6, "0.6"], [0.8, "0.8"]];
  QL.nice = (x, digits = 3) => {
    const s = x < 0 ? "−" : "", a = Math.abs(x);
    for (const [v, t] of NICE) if (Math.abs(a - v) < 1e-9) return (a === 0 ? "" : s) + t;
    return s + (+a.toFixed(digits)).toString();
  };
  QL.num = (x, d = 3) => (x < 0 ? "−" : "") + (+Math.abs(x).toFixed(d)).toString();
  QL.cnice = (z, d = 3) => {
    const [re, im] = [Math.abs(z[0]) < 1e-10 ? 0 : z[0], Math.abs(z[1]) < 1e-10 ? 0 : z[1]];
    if (im === 0) return QL.nice(re, d);
    const nm = QL.nice(Math.abs(im), d);
    const ims = Math.abs(im) === 1 ? "i" : nm.startsWith("1/") ? "i/" + nm.slice(2) : /[√/]/.test(nm) ? "i" + nm : nm + "i";
    if (re === 0) return (im < 0 ? "−" : "") + ims;
    return QL.nice(re, d) + (im < 0 ? " − " : " + ") + ims;
  };
  QL.deg = (r) => (r * 180) / Math.PI;
  QL.rad = (d) => (d * Math.PI) / 180;
  QL.piStr = (t) => { // angle in radians -> "π/4" style when nice
    const f = t / Math.PI;
    for (const den of [1, 2, 3, 4, 6, 8, 12, 16]) {
      const nu = Math.round(f * den);
      if (Math.abs(f * den - nu) < 1e-9) {
        if (nu === 0) return "0";
        const s = nu < 0 ? "−" : "", a = Math.abs(nu);
        return s + (a === 1 ? "" : a) + "π" + (den === 1 ? "" : "/" + den);
      }
    }
    return QL.num(t, 3);
  };
  QL.bits = (i, n) => i.toString(2).padStart(n, "0");
  QL.ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
  QL.reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  // tween: calls fn(e) with eased 0..1, returns promise; cancellable via token
  QL.tween = (ms, fn, token) => new Promise((res) => {
    if (QL.reduced() || ms <= 0) { fn(1); return res(); }
    const t0 = performance.now();
    const tick = (now) => {
      if (token && token.cancelled) return res();
      const t = Math.min(1, (now - t0) / ms); fn(QL.ease(t));
      if (t < 1) requestAnimationFrame(tick); else res();
    };
    requestAnimationFrame(tick);
  });
  QL.sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  QL.rng = (seed) => { let s = seed >>> 0 || 1; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; let t = Math.imul(s ^ (s >>> 15), 0x2c1b3c6d) >>> 0; return ((t ^ (t >>> 12)) >>> 0) / 4294967296; }; };

  /* ---------------- page chrome ---------------- */
  function chrome() {
    const root = document.documentElement;
    const pg = document.body.dataset.page;
    if (pg && /^\d+$/.test(pg)) store.set("last", { n: pg, t: (document.querySelector("h1") || {}).textContent || "", u: location.pathname });
    const th = store.get("theme", "auto");
    if (th !== "auto") root.dataset.theme = th;
    const tb = document.querySelector("[data-theme-toggle]");
    if (tb) {
      const lab = () => (tb.textContent = { auto: "◐", light: "☀", dark: "☾" }[store.get("theme", "auto")]);
      lab();
      tb.addEventListener("click", () => {
        const order = ["auto", "light", "dark"]; const cur = store.get("theme", "auto");
        const nx = order[(order.indexOf(cur) + 1) % 3]; store.set("theme", nx);
        if (nx === "auto") delete root.dataset.theme; else root.dataset.theme = nx;
        lab(); document.dispatchEvent(new Event("ql:theme"));
      });
      tb.title = "Colour theme: automatic, light or dark";
    }
    const modeBtns = document.querySelectorAll(".mode button");
    const setMode = (m) => {
      document.body.classList.toggle("revise-mode", m === "revise");
      modeBtns.forEach((b) => b.setAttribute("aria-pressed", b.dataset.mode === m));
      store.set("mode", m);
      document.dispatchEvent(new Event("ql:resize"));
    };
    modeBtns.forEach((b) => b.addEventListener("click", () => setMode(b.dataset.mode)));
    if (modeBtns.length) setMode(store.get("mode", "learn"));
    // reveal blocks
    document.querySelectorAll(".reveal").forEach((r) => {
      const steps = [...r.children].filter((c) => c.classList.contains("s"));
      if (steps.length < 2) return;
      let shown = 1;
      const upd = () => { steps.forEach((s, i) => s.classList.toggle("hidden", i >= shown)); nx.disabled = all.disabled = shown >= steps.length; };
      const nx = el("button", { class: "btn primary", onclick: () => { shown++; upd(); steps[shown - 1].scrollIntoView({ block: "nearest", behavior: "smooth" }); } }, "Show next step");
      const all = el("button", { class: "btn", onclick: () => { shown = steps.length; upd(); } }, "Show all");
      r.append(el("div", { class: "row", style: "display:flex;gap:8px" }, nx, all));
      upd();
    });
    // mark visited page for the revise hub
    const pid = document.body.dataset.page;
    if (pid) { const v = store.get("visited", {}); v[pid] = Date.now(); store.set("visited", v); }
  }

  /* ---------------- quiz ---------------- */
  function quiz(box) {
    const dataEl = box.querySelector("script.quizdata");
    if (!dataEl || box.dataset.ready) return;
    box.dataset.ready = "1";
    const items = JSON.parse(dataEl.textContent);
    const pid0 = box.dataset.pid || document.body.dataset.page || "x";
    items.forEach((it, i) => {
      const key = `q:${it._p || pid0}:${it._i ?? i}`;
      const q = el("div", { class: "q" });
      if (it.lvl || it._t) q.append(el("div", { class: "lvl" }, [it._t, it.lvl].filter(Boolean).join(" · ")));
      q.append(el("div", { html: it.q }));
      const fb = el("div", { class: "fb", "aria-live": "polite" });
      const sol = el("div", { class: "sol", hidden: true, html: it.why || "" });
      const record = (ok) => { const s = store.get(key, {}); s.last = ok; s.n = (s.n || 0) + 1; s.t = Date.now(); store.set(key, s); };
      if (it.opts) {
        const opts = el("div", { class: "opts" });
        it.opts.forEach((o, j) => {
          const b = el("button", { html: o });
          b.addEventListener("click", () => {
            const ok = j === it.a;
            opts.querySelectorAll("button").forEach((x) => x.classList.remove("right", "wrong"));
            b.classList.add(ok ? "right" : "wrong");
            fb.className = "fb " + (ok ? "right" : "wrong");
            fb.innerHTML = ok ? "Right." : "Not this one. " + (it.hint ? "Hint: " + it.hint : "Try again.");
            if (ok && it.why) sol.hidden = false;
            record(ok);
          });
          opts.append(b);
        });
        q.append(opts);
      } else if (it.num !== undefined) {
        const inp = el("input", { type: "text", inputmode: "decimal", "aria-label": "Your answer", placeholder: "your answer" });
        const check = () => {
          const raw = inp.value.trim().replace(/−/g, "-").replace(/,/g, ".");
          let v; try { v = Function('"use strict";return (' + raw.replace(/√\(?([0-9.]+)\)?/g, "Math.sqrt($1)").replace(/π|pi/gi, "Math.PI").replace(/\^/g, "**") + ")")(); } catch (e) { v = NaN; }
          const ok = Math.abs(v - it.num) <= (it.tol ?? 1e-3) * Math.max(1, Math.abs(it.num));
          fb.className = "fb " + (ok ? "right" : "wrong");
          fb.innerHTML = isNaN(v) ? "Type a number (fractions, √2 and π are fine)." : ok ? "Right." : "Not quite. " + (it.hint ? "Hint: " + it.hint : "");
          if (ok) sol.hidden = false;
          if (!isNaN(v)) record(ok);
        };
        inp.addEventListener("keydown", (e) => e.key === "Enter" && check());
        q.append(el("div", { class: "num" }, inp, el("button", { class: "btn primary", onclick: check }, "Check"), it.unit ? el("span", { class: "muted" }, it.unit) : null));
      }
      q.append(fb);
      const more = el("div", { class: "more" });
      if (it.hint && !it.opts && it.num === undefined) more.append(el("button", { class: "btn", onclick: (e) => { e.target.replaceWith(el("span", { class: "muted", html: "Hint: " + it.hint })); } }, "Hint"));
      if (it.why) more.append(el("button", { class: "btn", onclick: () => { sol.hidden = !sol.hidden; if (!it.opts && it.num === undefined) record(true); } }, it.opts || it.num !== undefined ? "Show the reasoning" : "Show the answer"));
      q.append(more, sol);
      box.append(q);
    });
  }

  QL.quiz = quiz;
  /* ---------------- flashcards (on-page deck) ---------------- */
  QL.flashdeck = function (host, cards, opts = {}) {
    let i = 0, back = false;
    const fc = el("div", { class: "fc", role: "button", tabindex: 0, "aria-live": "polite" });
    const count = el("span", { class: "muted" });
    const draw = () => { fc.innerHTML = back ? cards[i][1] : cards[i][0]; fc.classList.toggle("back", back); count.textContent = `${i + 1} of ${cards.length}${back ? " · answer" : ""}`; };
    const flip = () => { back = !back; draw(); };
    fc.addEventListener("click", flip); fc.addEventListener("keydown", (e) => (e.key === " " || e.key === "Enter") && (e.preventDefault(), flip()));
    const prev = el("button", { class: "btn", onclick: () => { i = (i - 1 + cards.length) % cards.length; back = false; draw(); } }, "Previous");
    const next = el("button", { class: "btn primary", onclick: () => { i = (i + 1) % cards.length; back = false; draw(); } }, "Next card");
    host.append(el("div", { class: "flash" }, fc), el("div", { class: "row", style: "display:flex;gap:8px;align-items:center;margin-top:8px" }, prev, el("button", { class: "btn", onclick: flip }, "Flip"), next, count));
    draw();
  };

  /* ---------------- Fig: 2D canvas with maths coordinates ---------------- */
  class Fig {
    constructor(canvas, o) {
      this.cv = canvas; this.o = Object.assign({ xmin: -1.5, xmax: 1.5, ymin: -1.5, ymax: 1.5, aspect: null }, o);
      this.ctx = canvas.getContext("2d"); this.handles = []; this.onDraw = null; this.drag = null;
      this.resize(); new ResizeObserver(() => { this.resize(); this.redraw(); }).observe(canvas.parentElement);
      document.addEventListener("ql:theme", () => this.redraw()); document.addEventListener("ql:resize", () => { this.resize(); this.redraw(); });
      const pos = (e) => { const r = canvas.getBoundingClientRect(); const p = e.touches ? e.touches[0] : e; return this.fromPx(p.clientX - r.left, p.clientY - r.top); };
      const down = (e) => {
        const p = pos(e); let best = null, bd = 1e9;
        for (const h of this.handles) { const d = Math.hypot(this.px(h.get()[0]) - this.px(p[0]), this.py(h.get()[1]) - this.py(p[1])); if (d < bd) { bd = d; best = h; } }
        if (best && bd < 34) { this.drag = best; e.preventDefault(); this.drag.set(p); this.redraw(); }
        else if (this.onTap) { this.onTap(p); }
      };
      const move = (e) => { if (!this.drag) return; e.preventDefault(); this.drag.set(pos(e)); this.redraw(); };
      const up = () => { if (this.drag && this.drag.end) this.drag.end(); this.drag = null; };
      canvas.addEventListener("mousedown", down); canvas.addEventListener("touchstart", down, { passive: false });
      window.addEventListener("mousemove", move); canvas.addEventListener("touchmove", move, { passive: false });
      window.addEventListener("mouseup", up); canvas.addEventListener("touchend", up);
    }
    resize() {
      const w = this.cv.parentElement.clientWidth || 320; const o = this.o;
      const asp = o.aspect || (o.ymax - o.ymin) / (o.xmax - o.xmin);
      const h = Math.min(w * asp, o.maxH || 1e9); const dpr = window.devicePixelRatio || 1;
      this.W = w; this.H = h; this.cv.width = w * dpr; this.cv.height = h * dpr; this.cv.style.height = h + "px";
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      // keep x:y scale equal unless aspect given; centre the range
      if (!o.aspect) { this.sx = w / (o.xmax - o.xmin); this.sy = this.sx; }
      else { this.sx = w / (o.xmax - o.xmin); this.sy = h / (o.ymax - o.ymin); }
      this.ox = -o.xmin * this.sx; this.oy = h + o.ymin * this.sy;
      if (!o.aspect && h < w * asp) { this.sy = this.sx = h / (o.ymax - o.ymin); this.ox = w / 2 - ((o.xmin + o.xmax) / 2) * this.sx; this.oy = h + o.ymin * this.sy; }
    }
    px(x) { return this.ox + x * this.sx; } py(y) { return this.oy - y * this.sy; }
    fromPx(X, Y) { return [(X - this.ox) / this.sx, (this.oy - Y) / this.sy]; }
    redraw() { this.ctx.clearRect(0, 0, this.W, this.H); if (this.onDraw) this.onDraw(this); }
    col(c) { return c && c.startsWith("--") ? css(c) : c || css("--ink"); }
    grid(step = 0.5, c = "--rule") {
      const g = this.ctx, o = this.o; g.save(); g.strokeStyle = this.col(c); g.lineWidth = 1; g.globalAlpha = 0.55; g.beginPath();
      for (let x = Math.ceil(o.xmin / step) * step; x <= o.xmax + 1e-9; x += step) { g.moveTo(this.px(x), 0); g.lineTo(this.px(x), this.H); }
      for (let y = Math.ceil(o.ymin / step) * step; y <= o.ymax + 1e-9; y += step) { g.moveTo(0, this.py(y)); g.lineTo(this.W, this.py(y)); }
      g.stroke(); g.restore();
    }
    axes(lx = "", ly = "", c = "--muted") {
      const g = this.ctx; g.save(); g.strokeStyle = g.fillStyle = this.col(c); g.lineWidth = 1.3; g.beginPath();
      g.moveTo(0, this.py(0)); g.lineTo(this.W, this.py(0)); g.moveTo(this.px(0), 0); g.lineTo(this.px(0), this.H); g.stroke();
      g.font = "13px " + css("--f-body"); if (lx) { g.textAlign = "right"; g.fillText(lx, this.W - 4, this.py(0) - 6); } if (ly) { g.textAlign = "left"; g.fillText(ly, this.px(0) + 6, 13); } g.restore();
    }
    line(x0, y0, x1, y1, c, w = 2, dash) { const g = this.ctx; g.save(); g.strokeStyle = this.col(c); g.lineWidth = w; if (dash) g.setLineDash(dash); g.beginPath(); g.moveTo(this.px(x0), this.py(y0)); g.lineTo(this.px(x1), this.py(y1)); g.stroke(); g.restore(); }
    arrow(x0, y0, x1, y1, c, w = 2.6, head = 10) {
      const g = this.ctx, X0 = this.px(x0), Y0 = this.py(y0), X1 = this.px(x1), Y1 = this.py(y1); const a = Math.atan2(Y1 - Y0, X1 - X0), L = Math.hypot(X1 - X0, Y1 - Y0);
      g.save(); g.strokeStyle = g.fillStyle = this.col(c); g.lineWidth = w; g.lineCap = "round";
      if (L > 1) { const hh = Math.min(head, L * 0.45); g.beginPath(); g.moveTo(X0, Y0); g.lineTo(X1 - Math.cos(a) * hh * 0.8, Y1 - Math.sin(a) * hh * 0.8); g.stroke();
        g.beginPath(); g.moveTo(X1, Y1); g.lineTo(X1 - hh * Math.cos(a - 0.42), Y1 - hh * Math.sin(a - 0.42)); g.lineTo(X1 - hh * Math.cos(a + 0.42), Y1 - hh * Math.sin(a + 0.42)); g.closePath(); g.fill(); }
      g.restore();
    }
    dot(x, y, c, r = 5, ring) { const g = this.ctx; g.save(); g.fillStyle = this.col(c); g.beginPath(); g.arc(this.px(x), this.py(y), r, 0, TAU); g.fill(); if (ring) { g.strokeStyle = this.col("--paper"); g.lineWidth = 2; g.stroke(); } g.restore(); }
    circle(x, y, r, c, w = 1.5, dash, fill) { const g = this.ctx; g.save(); g.beginPath(); g.ellipse(this.px(x), this.py(y), r * this.sx, r * this.sy, 0, 0, TAU); if (fill) { g.fillStyle = this.col(fill); g.fill(); } g.strokeStyle = this.col(c); g.lineWidth = w; if (dash) g.setLineDash(dash); g.stroke(); g.restore(); }
    arc(x, y, r, a0, a1, c, w = 2) { const g = this.ctx; g.save(); g.strokeStyle = this.col(c); g.lineWidth = w; g.beginPath(); g.ellipse(this.px(x), this.py(y), r * this.sx, r * this.sy, 0, -a0, -a1, a1 > a0); g.stroke(); g.restore(); }
    text(s, x, y, c, o = {}) {
      const g = this.ctx; g.save(); g.fillStyle = this.col(c || "--ink"); g.font = `${o.bold ? "700 " : ""}${o.size || 14}px ${o.mono ? css("--f-mono") : css("--f-body")}`;
      g.textAlign = o.align || "center"; g.textBaseline = o.base || "middle";
      if (o.halo !== false) { g.strokeStyle = this.col("--paper"); g.lineWidth = 4; g.lineJoin = "round"; g.strokeText(s, this.px(x) + (o.dx || 0), this.py(y) + (o.dy || 0)); }
      g.fillText(s, this.px(x) + (o.dx || 0), this.py(y) + (o.dy || 0)); g.restore();
    }
    poly(pts, c, fill, w = 2, close = true) { const g = this.ctx; g.save(); g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo : g.moveTo).call(g, this.px(p[0]), this.py(p[1]))); if (close) g.closePath(); if (fill) { g.fillStyle = this.col(fill); g.fill(); } if (c) { g.strokeStyle = this.col(c); g.lineWidth = w; g.stroke(); } g.restore(); }
    fn(f, x0, x1, c, w = 2.2, n = 240) { const pts = []; for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n; pts.push([x, f(x)]); } this.poly(pts, c, null, w, false); }
    handle(get, set, end) { const h = { get, set, end }; this.handles.push(h); return h; }
  }
  QL.Fig = Fig;
  QL.fig = (host, o) => { const cv = el("canvas"); host.append(cv); return new Fig(cv, o); };

  /* ---------------- Stepper: a scene player with captions ---------------- */
  // steps: [{cap: html, show(api, animate:boolean) -> promise|void, dur}]
  QL.Stepper = class {
    constructor(host, steps, o = {}) {
      this.steps = steps; this.i = -1; this.playing = false; this.o = o; this.token = { cancelled: false };
      this.cap = el("div", { class: "cap", "aria-live": "polite" });
      this.dots = el("div", { class: "dots" });
      steps.forEach((s, k) => this.dots.append(el("i", { title: "Step " + (k + 1), onclick: () => this.go(k) })));
      this.bBack = el("button", { class: "btn", onclick: () => this.go(this.i - 1), "aria-label": "Previous step" }, "Back");
      this.bPlay = el("button", { class: "btn primary", onclick: () => this.toggle() }, "Play");
      this.bNext = el("button", { class: "btn", onclick: () => this.go(this.i + 1), "aria-label": "Next step" }, "Next");
      host.append(this.cap, el("div", { class: "player" }, this.bBack, this.bPlay, this.bNext, this.dots));
      this.go(0, false);
    }
    async go(k, animate = true) {
      if (k < 0 || k >= this.steps.length) return;
      this.token.cancelled = true; this.token = { cancelled: false }; const tok = this.token;
      const forward = k === this.i + 1;
      this.i = k; this.cap.innerHTML = this.steps[k].cap || "";
      [...this.dots.children].forEach((d, j) => { d.className = j === k ? "on" : j < k ? "done" : ""; });
      this.bBack.disabled = k === 0; this.bNext.disabled = k === this.steps.length - 1;
      if (this.steps[k].show) await this.steps[k].show(tok, animate && forward);
      return tok;
    }
    toggle() { this.playing ? this.stop() : this.play(); }
    stop() { this.playing = false; this.bPlay.textContent = "Play"; }
    async play() {
      this.playing = true; this.bPlay.textContent = "Pause";
      if (this.i === this.steps.length - 1) await this.go(0, false);
      while (this.playing) {
        await QL.sleep(this.steps[this.i].dur || this.o.dur || 3200);
        if (!this.playing) break;
        if (this.i >= this.steps.length - 1) { this.stop(); break; }
        await this.go(this.i + 1, true);
      }
    }
  };

  /* ---------------- Sim: state-vector simulator, qubit 0 = leftmost label ---------------- */
  const S2 = Math.SQRT1_2;
  const G = (QL.gates = {
    I: [[1, 0], [0, 0], [0, 0], [1, 0]],
    X: [[0, 0], [1, 0], [1, 0], [0, 0]],
    Y: [[0, 0], [0, -1], [0, 1], [0, 0]],
    Z: [[1, 0], [0, 0], [0, 0], [-1, 0]],
    H: [[S2, 0], [S2, 0], [S2, 0], [-S2, 0]],
    S: [[1, 0], [0, 0], [0, 0], [0, 1]],
    Sdg: [[1, 0], [0, 0], [0, 0], [0, -1]],
    T: [[1, 0], [0, 0], [0, 0], [S2, S2]],
    Tdg: [[1, 0], [0, 0], [0, 0], [S2, -S2]],
    SX: [[0.5, 0.5], [0.5, -0.5], [0.5, -0.5], [0.5, 0.5]],
    P: (p) => [[1, 0], [0, 0], [0, 0], C.exp(p)],
    Rx: (t) => [[Math.cos(t / 2), 0], [0, -Math.sin(t / 2)], [0, -Math.sin(t / 2)], [Math.cos(t / 2), 0]],
    Ry: (t) => [[Math.cos(t / 2), 0], [-Math.sin(t / 2), 0], [Math.sin(t / 2), 0], [Math.cos(t / 2), 0]],
    Rz: (t) => [C.exp(-t / 2), [0, 0], [0, 0], C.exp(t / 2)],
  });
  class Sim {
    constructor(n, init) {
      this.n = n; this.N = 1 << n; this.re = new Float64Array(this.N); this.im = new Float64Array(this.N);
      if (Array.isArray(init) && init.length === this.N) init.forEach((z, i) => { const c = typeof z === "number" ? [z, 0] : z; this.re[i] = c[0]; this.im[i] = c[1]; });
      else this.re[typeof init === "number" ? init : 0] = 1;
    }
    clone() { const s = new Sim(this.n); s.re.set(this.re); s.im.set(this.im); return s; }
    mask(q) { return 1 << (this.n - 1 - q); }
    // apply 2x2 matrix m (flat [a,b,c,d] complex) to qubit q with optional control mask (all must be 1) and anti-controls (must be 0)
    u(m, q, ctrl = [], actrl = []) {
      const bit = this.mask(q); let cm = 0, am = 0; ctrl.forEach((c) => (cm |= this.mask(c))); actrl.forEach((c) => (am |= this.mask(c)));
      const [a, b, c, d] = m;
      for (let i = 0; i < this.N; i++) {
        if (i & bit || (i & cm) !== cm || i & am) continue;
        const j = i | bit; const x0r = this.re[i], x0i = this.im[i], x1r = this.re[j], x1i = this.im[j];
        this.re[i] = a[0] * x0r - a[1] * x0i + b[0] * x1r - b[1] * x1i; this.im[i] = a[0] * x0i + a[1] * x0r + b[0] * x1i + b[1] * x1r;
        this.re[j] = c[0] * x0r - c[1] * x0i + d[0] * x1r - d[1] * x1i; this.im[j] = c[0] * x0i + c[1] * x0r + d[0] * x1i + d[1] * x1r;
      }
      return this;
    }
    swap(a, b) { const ma = this.mask(a), mb = this.mask(b); for (let i = 0; i < this.N; i++) if (i & ma && !(i & mb)) { const j = (i ^ ma) | mb; [this.re[i], this.re[j]] = [this.re[j], this.re[i]]; [this.im[i], this.im[j]] = [this.im[j], this.im[i]]; } return this; }
    perm(f) { const re = new Float64Array(this.N), im = new Float64Array(this.N); for (let i = 0; i < this.N; i++) { const j = f(i); re[j] += this.re[i]; im[j] += this.im[i]; } this.re = re; this.im = im; return this; }
    phase(f) { for (let i = 0; i < this.N; i++) { const p = f(i); if (p === 0 || p === undefined) continue; const z = typeof p === "number" ? C.exp(p) : p; const r = this.re[i], m = this.im[i]; this.re[i] = r * z[0] - m * z[1]; this.im[i] = r * z[1] + m * z[0]; } return this; }
    // op format used by circuits
    op(o) {
      const g = o.g;
      const m = (k) => (typeof G[k] === "function" ? G[k](o.p) : G[k]);
      if (o.fn) { o.fn(this); return this; }
      if (g === "SWAP") return this.swap(o.q[0], o.q[1]);
      if (g === "M" || g === "B" || g === "L") return this;
      if (g === "PERM") return this.perm(o.f);
      if (g === "PH") return this.phase(o.f);
      const base = g.replace(/^C+/, "") || "X";
      const nc = g.length - base.length; // number of leading C's
      if (G[base] && nc) { const cs = o.c !== undefined ? [].concat(o.c) : []; return this.u(m(base), o.t, cs, o.ac || []); }
      if (g === "MCX" || g === "MCZ") return this.u(G[g.slice(2)], o.t, o.c, o.ac || []);
      if (G[g]) { [].concat(o.q).forEach((q) => this.u(m(g), q, o.c ? [].concat(o.c) : [], o.ac || [])); return this; }
      throw new Error("Unknown gate " + g);
    }
    run(cols) { cols.forEach((col) => [].concat(col).forEach((o) => this.op(o))); return this; }
    amp(i) { return [this.re[i], this.im[i]]; }
    probs() { const p = new Float64Array(this.N); for (let i = 0; i < this.N; i++) p[i] = this.re[i] ** 2 + this.im[i] ** 2; return p; }
    // probabilities of the listed qubits only (marginal), returns {label: p}
    marg(qs) {
      const p = this.probs(), out = {};
      for (let i = 0; i < this.N; i++) { const k = qs.map((q) => (i & this.mask(q) ? "1" : "0")).join(""); out[k] = (out[k] || 0) + p[i]; }
      return out;
    }
    sample(shots, qs, rand = Math.random) {
      qs = qs || [...Array(this.n).keys()]; const m = this.marg(qs); const keys = Object.keys(m).sort(); const counts = {};
      keys.forEach((k) => (counts[k] = 0));
      for (let s = 0; s < shots; s++) { let r = rand(), acc = 0; for (const k of keys) { acc += m[k]; if (r < acc) { counts[k]++; break; } } }
      return counts;
    }
    bloch(q) { // reduced Bloch vector of one qubit
      let x = 0, y = 0, z = 0; const b = this.mask(q);
      for (let i = 0; i < this.N; i++) { const p = this.re[i] ** 2 + this.im[i] ** 2; z += i & b ? -p : p;
        if (!(i & b)) { const j = i | b; const a0 = [this.re[i], this.im[i]], a1 = [this.re[j], this.im[j]]; const r = C.mul(C.conj(a0), a1); x += 2 * r[0]; y += 2 * r[1]; } }
      return [x, y, z];
    }
  }
  QL.Sim = Sim;

  /* ---------------- amplitude bars ---------------- */
  // render amplitudes (array of [re,im]) into host; signed mode when all real
  QL.ampBars = function (host, amps, o = {}) {
    const n = o.n || Math.round(Math.log2(amps.length));
    const real = o.signed !== false && amps.every((a) => Math.abs(a[1]) < 1e-9);
    const max = o.max || Math.max(1e-9, ...amps.map((a) => C.abs(a)));
    let bars = host.querySelector(".amps"), labs = host.querySelector(".amplabels");
    if (!bars || bars.children.length !== amps.length || bars.classList.contains("signed") !== real || o.rebuild) {
      host.innerHTML = ""; bars = el("div", { class: "amps" + (real ? " signed" : ""), role: "img" }); labs = el("div", { class: "amplabels" + (amps.length > 8 ? " vert" : "") });
      amps.forEach((a, i) => {
        const b = el("div", { class: "b" });
        if (real) b.append(el("div", { class: "up" }, el("i")), el("div", { class: "dn" }, el("i")));
        else b.append(el("i"));
        bars.append(b); labs.append(el("span", {}, o.labels ? o.labels[i] : QL.bits(i, n)));
      });
      host.append(bars, labs);
      if (o.legend !== false) host.append(el("div", { class: "legend" }, real ? "Bar up = + amplitude, down = − amplitude. Height = size." : el("span", {}, "Height = size |amplitude|, colour = phase ", el("span", { class: "wheel" }), " (blue +, amber −).")));
      if (o.small) bars.style.height = real ? "140px" : "110px";
    }
    const desc = [];
    amps.forEach((a, i) => {
      const b = bars.children[i], mag = C.abs(a), h = (100 * mag) / max;
      if (real) { const [u, d] = b.querySelectorAll("i"); const pos = a[0] >= 0; u.style.height = (pos ? h : 0) + "%"; d.style.height = (pos ? 0 : h) + "%"; u.style.background = QL.phaseColor(0); d.style.background = QL.phaseColor(Math.PI); }
      else { const i0 = b.querySelector("i"); i0.style.height = h + "%"; i0.style.background = mag < 1e-9 ? "transparent" : QL.phaseColor(C.arg(a)); }
      b.title = (o.labels ? o.labels[i] : "|" + QL.bits(i, n) + "⟩") + ": " + QL.cnice(a);
      if (mag > 1e-6) desc.push(b.title);
    });
    bars.setAttribute("aria-label", "Amplitudes. " + desc.join("; "));
  };
  QL.probBars = function (host, probs, labels, o = {}) {
    host.innerHTML = ""; const bars = el("div", { class: "amps", style: `height:${o.h || 120}px` }), labs = el("div", { class: "amplabels" + (probs.length > 8 ? " vert" : "") });
    const max = o.max || Math.max(1e-9, ...probs);
    probs.forEach((p, i) => { const b = el("div", { class: "b" }, el("i", { style: `height:${(100 * p) / max}%;background:${o.color ? o.color(i) : "var(--prob)"}` })); b.title = labels[i] + ": " + (o.fmt ? o.fmt(p) : QL.num(p, 3)); bars.append(b); labs.append(el("span", {}, labels[i])); });
    bars.setAttribute("role", "img"); bars.setAttribute("aria-label", probs.map((p, i) => labels[i] + " " + (o.fmt ? o.fmt(p) : QL.num(p, 3))).join(", "));
    host.append(bars, labs);
    if (o.values) { const v = el("div", { class: "amplabels" }); probs.forEach((p) => v.append(el("span", {}, o.fmt ? o.fmt(p) : QL.num(p, 2)))); host.append(v); }
  };

  /* ---------------- circuit drawing (SVG) ---------------- */
  const SVGNS = "http://www.w3.org/2000/svg";
  const sv = (tag, a = {}, txt) => { const e = document.createElementNS(SVGNS, tag); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; return e; };
  QL.svg = sv;
  // cols: array of columns; each column: op or array of ops. labels: wire labels.
  QL.drawCircuit = function (host, n, cols, o = {}) {
    const dx = o.dx || 54, dy = o.dy || 44, lw = o.lw || 46, top = 22;
    const W = lw + cols.length * dx + 22, H = top + (n - 1) * dy + 30;
    const s = sv("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, class: "fig", role: "img", "aria-label": o.aria || "Circuit diagram" });
    const ink = css("--ink"), mut = css("--muted"), paper = css("--paper"), tc = css("--touch"), font = css("--f-body");
    const y = (q) => top + q * dy, x = (c) => lw + c * dx + dx / 2;
    const hl = sv("rect", { x: 0, y: 2, width: dx - 6, height: H - 4, rx: 8, fill: tc, opacity: 0.12, visibility: "hidden" }); s.append(hl);
    for (let q = 0; q < n; q++) {
      s.append(sv("line", { x1: lw - 6, x2: W - 6, y1: y(q), y2: y(q), stroke: mut, "stroke-width": 1.4 }));
      s.append(sv("text", { x: 4, y: y(q) + 5, fill: ink, "font-size": 13, "font-family": font }, (o.labels && o.labels[q]) || `q${q}`));
    }
    const box = (cx, q, t, col, wide) => {
      const g = sv("g"); const w = wide || Math.max(30, 9 * t.length + 12);
      g.append(sv("rect", { x: cx - w / 2, y: y(q) - 15, width: w, height: 30, rx: 5, fill: paper, stroke: col || ink, "stroke-width": 1.6 }));
      g.append(sv("text", { x: cx, y: y(q) + 5, "text-anchor": "middle", fill: col || ink, "font-size": t.length > 3 ? 11.5 : 14, "font-weight": 700, "font-family": font }, t)); s.append(g);
    };
    const ctrlDot = (cx, q, open) => s.append(sv("circle", { cx, cy: y(q), r: 5.5, fill: open ? paper : ink, stroke: ink, "stroke-width": 1.6 }));
    const vline = (cx, qs) => s.append(sv("line", { x1: cx, x2: cx, y1: y(Math.min(...qs)), y2: y(Math.max(...qs)), stroke: ink, "stroke-width": 1.6 }));
    const oplus = (cx, q) => { s.append(sv("circle", { cx, cy: y(q), r: 11, fill: paper, stroke: ink, "stroke-width": 1.6 })); s.append(sv("line", { x1: cx - 11, x2: cx + 11, y1: y(q), y2: y(q), stroke: ink, "stroke-width": 1.6 })); s.append(sv("line", { x1: cx, x2: cx, y1: y(q) - 11, y2: y(q) + 11, stroke: ink, "stroke-width": 1.6 })); };
    const name = (op) => op.label || ({ Sdg: "S†", Tdg: "T†", SX: "√X" }[op.g] || op.g) + (op.p !== undefined && !op.label ? "(" + QL.piStr(op.p) + ")" : "");
    cols.forEach((col, ci) => {
      const cx = x(ci);
      [].concat(col).forEach((op) => {
        const g = op.g;
        if (g === "B") { s.append(sv("line", { x1: cx, x2: cx, y1: 6, y2: H - 8, stroke: mut, "stroke-dasharray": "4 4" })); return; }
        if (g === "L") { s.append(sv("text", { x: cx, y: 12, "text-anchor": "middle", fill: mut, "font-size": 11, "font-family": font }, op.label)); return; }
        if (g === "M") { [].concat(op.q).forEach((q) => { const gg = sv("g"); gg.append(sv("rect", { x: cx - 15, y: y(q) - 15, width: 30, height: 30, rx: 5, fill: paper, stroke: ink, "stroke-width": 1.6 })); gg.append(sv("path", { d: `M${cx - 9} ${y(q) + 6} A10 10 0 0 1 ${cx + 9} ${y(q) + 6}`, fill: "none", stroke: ink, "stroke-width": 1.5 })); gg.append(sv("line", { x1: cx, y1: y(q) + 6, x2: cx + 7, y2: y(q) - 8, stroke: ink, "stroke-width": 1.5 })); s.append(gg); }); return; }
        if (g === "SWAP") { vline(cx, op.q); op.q.forEach((q) => { s.append(sv("path", { d: `M${cx - 7} ${y(q) - 7}L${cx + 7} ${y(q) + 7}M${cx + 7} ${y(q) - 7}L${cx - 7} ${y(q) + 7}`, stroke: ink, "stroke-width": 2 })); }); return; }
        if (g === "PERM" || g === "PH" || op.fn) { const qs = op.q || [...Array(n).keys()]; const q0 = Math.min(...qs), q1 = Math.max(...qs); const w = Math.max(40, 9 * (op.label || "U").length + 14);
          s.append(sv("rect", { x: cx - w / 2, y: y(q0) - 16, width: w, height: y(q1) - y(q0) + 32, rx: 6, fill: paper, stroke: op.color ? css(op.color) : tc, "stroke-width": 1.8 }));
          s.append(sv("text", { x: cx, y: (y(q0) + y(q1)) / 2 + 5, "text-anchor": "middle", fill: op.color ? css(op.color) : tc, "font-size": 12.5, "font-weight": 700, "font-family": font }, op.label || "U")); return; }
        const cs = op.c !== undefined ? [].concat(op.c) : [], acs = op.ac || [];
        const base = g.startsWith("MC") ? g.slice(2) : g.replace(/^C+/, "");
        const tq = op.t !== undefined ? op.t : op.q;
        if (cs.length || acs.length) {
          vline(cx, [...cs, ...acs, ...[].concat(tq)]); cs.forEach((c) => ctrlDot(cx, c)); acs.forEach((c) => ctrlDot(cx, c, true));
          if (base === "X") oplus(cx, tq); else if (base === "Z" && !op.label) ctrlDot(cx, tq); else box(cx, tq, op.label || name({ g: base, p: op.p }));
          return;
        }
        [].concat(tq).forEach((q) => box(cx, q, name(op), op.color ? css(op.color) : null));
      });
    });
    host.innerHTML = ""; host.append(s);
    return { svg: s, highlight(ci) { if (ci < 0 || ci >= cols.length) hl.setAttribute("visibility", "hidden"); else { hl.setAttribute("x", x(ci) - dx / 2 + 3); hl.setAttribute("visibility", "visible"); } } };
  };

  /* ---------------- CircuitStepper widget ---------------- */
  // cfg: {n, cols, caps:[caption for start, after col0, ...], labels, init, shots:true, measure:[qubits], ampLabels}
  QL.circuitStepper = function (host, cfg) {
    const circ = el("div", { class: "circ" }), bars = el("div"), extra = el("div");
    host.append(circ, bars);
    const d = QL.drawCircuit(circ, cfg.n, cfg.cols, { labels: cfg.labels });
    const states = [new Sim(cfg.n, cfg.init)];
    cfg.cols.forEach((col) => states.push(states[states.length - 1].clone().run([col])));
    const caps = cfg.caps || [];
    const steps = states.map((st, k) => ({
      cap: caps[k] || (k === 0 ? "Start: every qubit is |0⟩." : `After column ${k}.`),
      show: () => { d.highlight(k - 1); QL.ampBars(bars, [...Array(st.N).keys()].map((i) => st.amp(i)), { n: cfg.n, labels: cfg.ampLabels, max: cfg.max || 1, small: cfg.small }); if (cfg.onStep) cfg.onStep(k, st); },
    }));
    const player = new QL.Stepper(host, steps, { dur: cfg.dur || 2600 });
    if (cfg.shots !== false) {
      const out = el("div");
      const run = (k) => { const fin = states[states.length - 1]; const qs = cfg.measure || [...Array(cfg.n).keys()]; const cnt = fin.sample(k, qs); const keys = Object.keys(cnt).sort();
        QL.probBars(out, keys.map((x) => cnt[x] / k), keys, { h: 90, values: true, fmt: (p) => Math.round(p * k) + "" }); };
      host.append(el("div", { class: "row" }, el("span", { class: "muted" }, "Measure the final state:"), el("button", { class: "btn", onclick: () => run(20) }, "20 shots"), el("button", { class: "btn", onclick: () => run(1000) }, "1000 shots")), out);
    }
    host.append(extra);
    return { player, states, extra };
  };

  /* ---------------- Bloch sphere widget ---------------- */
  // API: setVec([x,y,z]), setAngles(theta, phi), rotate(axis, angle, ms, token), marks, show options
  QL.Bloch = class {
    constructor(host, o = {}) {
      this.o = Object.assign({ labels: true, trail: true, size: 340 }, o);
      this.v = [0, 0, 1]; this.az = QL.rad(-35); this.el = QL.rad(24); this.extra = []; this.trail = []; this.axis = null; this.shadow = null;
      this.cv = el("canvas", { "aria-label": "Bloch sphere. Drag to turn the view." }); host.append(this.cv);
      this.ctx = this.cv.getContext("2d"); this.resize();
      new ResizeObserver(() => { this.resize(); this.draw(); }).observe(host);
      document.addEventListener("ql:theme", () => this.draw()); document.addEventListener("ql:resize", () => { this.resize(); this.draw(); });
      let drag = null;
      const p = (e) => (e.touches ? e.touches[0] : e);
      this.cv.addEventListener("pointerdown", (e) => { drag = [e.clientX, e.clientY, this.az, this.el]; this.cv.setPointerCapture(e.pointerId); });
      this.cv.addEventListener("pointermove", (e) => { if (!drag) return; this.az = drag[2] + (e.clientX - drag[0]) * 0.01; this.el = Math.max(-1.4, Math.min(1.4, drag[3] + (e.clientY - drag[1]) * 0.01)); this.draw(); });
      this.cv.addEventListener("pointerup", () => (drag = null));
      this.cv.style.touchAction = "pan-y";
      this.draw();
    }
    resize() { const w = Math.min(this.cv.parentElement.clientWidth || 300, this.o.size); const dpr = window.devicePixelRatio || 1; this.W = this.H = w; this.cv.width = w * dpr; this.cv.height = w * dpr; this.cv.style.width = w + "px"; this.cv.style.height = w + "px"; this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0); this.R = w * 0.36; }
    // physics coords (x,y,z) -> screen. z up, x toward viewer-left, y right
    proj([x, y, z]) {
      const ca = Math.cos(this.az), sa = Math.sin(this.az), ce = Math.cos(this.el), se = Math.sin(this.el);
      const X = x * ca - y * sa, Y = x * sa + y * ca; // rotate about z
      const depth = X * ce - z * se * 0 + 0; // depth toward viewer roughly X
      const sx = Y, sy = z * ce - X * se;
      return [this.W / 2 + sx * this.R, this.H / 2 - sy * this.R, X * ce + z * se];
    }
    setVec(v) { this.v = v.slice(); this.draw(); }
    setAngles(t, p) { this.setVec([Math.sin(t) * Math.cos(p), Math.sin(t) * Math.sin(p), Math.cos(t)]); }
    static rot(v, n, a) { const [x, y, z] = v, [u, w, s] = n, c = Math.cos(a), si = Math.sin(a), d = u * x + w * y + s * z; return [u * d * (1 - c) + x * c + (-s * y + w * z) * si, w * d * (1 - c) + y * c + (s * x - u * z) * si, s * d * (1 - c) + z * c + (-w * x + u * y) * si]; }
    async rotate(axis, angle, ms = 1200, token) {
      const n0 = Math.hypot(...axis); const n = axis.map((c) => c / n0); const v0 = this.v.slice(); this.axis = n; this.trail = [v0];
      await QL.tween(ms, (e) => { this.v = QL.Bloch.rot(v0, n, angle * e); if (this.o.trail) this.trail.push(this.v); this.draw(); }, token);
      this.v = QL.Bloch.rot(v0, n, angle); this.draw();
    }
    draw() {
      const g = this.ctx, W = this.W, R = this.R, cx = W / 2, cy = this.H / 2; g.clearRect(0, 0, W, this.H);
      const ink = css("--ink"), mut = css("--muted"), rule = css("--rule"), tc = css("--touch"), font = css("--f-body");
      // sphere outline + shading
      const grd = g.createRadialGradient(cx - R * 0.35, cy - R * 0.4, R * 0.1, cx, cy, R);
      grd.addColorStop(0, QL.isDark() ? "rgba(140,160,255,.10)" : "rgba(51,70,200,.06)"); grd.addColorStop(1, QL.isDark() ? "rgba(140,160,255,.02)" : "rgba(51,70,200,.0)");
      g.fillStyle = grd; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill(); g.strokeStyle = mut; g.lineWidth = 1.3; g.stroke();
      const curve = (f, col, w = 1, dashBack = true) => { // f(t) -> 3D, draw front solid, back dashed
        let prev = null; for (let i = 0; i <= 96; i++) { const p = this.proj(f((i / 96) * TAU)); if (prev) { g.beginPath(); g.setLineDash(p[2] < 0 && dashBack ? [3, 4] : []); g.strokeStyle = col; g.globalAlpha = p[2] < 0 ? 0.55 : 1; g.lineWidth = w; g.moveTo(prev[0], prev[1]); g.lineTo(p[0], p[1]); g.stroke(); } prev = p; }
        g.setLineDash([]); g.globalAlpha = 1;
      };
      curve((t) => [Math.cos(t), Math.sin(t), 0], rule, 1.2);
      curve((t) => [Math.cos(t), 0, Math.sin(t)], rule, 1);
      curve((t) => [0, Math.cos(t), Math.sin(t)], rule, 1);
      // axes
      const ax = [[[0, 0, 1], "|0⟩", [0, 0, -1], "|1⟩"], [[1, 0, 0], "|+⟩", [-1, 0, 0], "|−⟩"], [[0, 1, 0], "|+i⟩", [0, -1, 0], "|−i⟩"]];
      g.font = "13px " + font; g.textAlign = "center"; g.textBaseline = "middle";
      ax.forEach(([a, la, b, lb]) => { const A = this.proj(a), B = this.proj(b); g.strokeStyle = mut; g.globalAlpha = 0.6; g.setLineDash([2, 4]); g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.stroke(); g.setLineDash([]); g.globalAlpha = 1;
        if (this.o.labels) { [[a, la], [b, lb]].forEach(([v, l]) => { const P = this.proj(v.map((c) => c * 1.2)); g.fillStyle = P[2] < -0.2 ? mut : ink; g.fillText(l, P[0], P[1]); }); } });
      // gate axis
      if (this.axis) { const A = this.proj(this.axis.map((c) => c * 1.12)), B = this.proj(this.axis.map((c) => -c * 1.12)); g.strokeStyle = css("--minus"); g.lineWidth = 2.5; g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.stroke(); }
      // measurement diameter + shadow
      if (this.shadow) { const n = this.shadow; const A = this.proj(n), B = this.proj(n.map((c) => -c)); g.strokeStyle = css("--prob"); g.lineWidth = 3; g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.stroke();
        const d = n[0] * this.v[0] + n[1] * this.v[1] + n[2] * this.v[2]; const F = this.proj(n.map((c) => c * d)), V = this.proj(this.v); g.setLineDash([4, 4]); g.strokeStyle = css("--prob"); g.lineWidth = 1.5; g.beginPath(); g.moveTo(V[0], V[1]); g.lineTo(F[0], F[1]); g.stroke(); g.setLineDash([]); g.fillStyle = css("--prob"); g.beginPath(); g.arc(F[0], F[1], 5, 0, TAU); g.fill(); }
      // trail
      if (this.trail.length > 1) { g.strokeStyle = tc; g.globalAlpha = 0.5; g.lineWidth = 2; g.beginPath(); this.trail.forEach((v, i) => { const P = this.proj(v); (i ? g.lineTo : g.moveTo).call(g, P[0], P[1]); }); g.stroke(); g.globalAlpha = 1; }
      // extra marks
      this.extra.forEach((m) => { const P = this.proj(m.v); g.fillStyle = m.c ? css(m.c) || m.c : ink; g.beginPath(); g.arc(P[0], P[1], m.r || 5, 0, TAU); g.fill(); if (m.l) { g.fillStyle = ink; g.fillText(m.l, P[0] + 14, P[1] - 10); } });
      // state arrow
      const O = this.proj([0, 0, 0]), V = this.proj(this.v); const a = Math.atan2(V[1] - O[1], V[0] - O[0]); const L = Math.hypot(V[0] - O[0], V[1] - O[1]);
      g.strokeStyle = g.fillStyle = tc; g.lineWidth = 3.2; g.lineCap = "round"; g.beginPath(); g.moveTo(O[0], O[1]); g.lineTo(V[0] - Math.cos(a) * Math.min(8, L * 0.4), V[1] - Math.sin(a) * Math.min(8, L * 0.4)); g.stroke();
      if (L > 4) { g.beginPath(); g.moveTo(V[0], V[1]); g.lineTo(V[0] - 12 * Math.cos(a - 0.4), V[1] - 12 * Math.sin(a - 0.4)); g.lineTo(V[0] - 12 * Math.cos(a + 0.4), V[1] - 12 * Math.sin(a + 0.4)); g.closePath(); g.fill(); }
      g.beginPath(); g.arc(V[0], V[1], 4, 0, TAU); g.fill();
    }
  };
  // Bloch helpers: state <-> vector
  QL.stateToBloch = (a, b) => { const r = C.mul(C.conj(a), b); return [2 * r[0], 2 * r[1], C.abs(a) ** 2 - C.abs(b) ** 2]; };
  QL.blochToState = ([x, y, z]) => { const t = Math.acos(Math.max(-1, Math.min(1, z))), p = Math.atan2(y, x); return [[Math.cos(t / 2), 0], C.scale(C.exp(p), Math.sin(t / 2))]; };
  // axis & angle of a 2x2 unitary (as rotation of the sphere)
  QL.gateAxis = { X: [[1, 0, 0], Math.PI], Y: [[0, 1, 0], Math.PI], Z: [[0, 0, 1], Math.PI], H: [[Math.SQRT1_2, 0, Math.SQRT1_2], Math.PI], S: [[0, 0, 1], Math.PI / 2], Sdg: [[0, 0, 1], -Math.PI / 2], T: [[0, 0, 1], Math.PI / 4], Tdg: [[0, 0, 1], -Math.PI / 4], SX: [[1, 0, 0], Math.PI / 2] };


  /* ---------------- matrix-grid widget (2x2 real maps of the plane) ---------------- */
  // cfg: {m:[a,b,c,d], presets:{name:[a,b,c,d]}, eigen:true, edit:true, range:3, probe:true}
  QL.matrixGrid = function (h, cfg = {}) {
    const R = cfg.range || 3;
    const f = QL.fig(h, {xmin: -R, xmax: R, ymin: -R * 0.82, ymax: R * 0.82, maxH: 380});
    let M = (cfg.m || [1, 1, 0, 1]).slice(), t = 1, eig = !!cfg.eigen, probeA = cfg.probeAngle;
    const out = el("div", {class: "readout"});
    const lerp = () => [1 + (M[0] - 1) * t, M[1] * t, M[2] * t, 1 + (M[3] - 1) * t];
    const ap = (A, v) => [A[0] * v[0] + A[1] * v[1], A[2] * v[0] + A[3] * v[1]];
    f.onDraw = () => {
      const A = lerp();
      for (let k = -8; k <= 8; k++) { const p = ap(A, [k, -8]), q = ap(A, [k, 8]), r = ap(A, [-8, k]), s = ap(A, [8, k]); f.line(p[0], p[1], q[0], q[1], "--touch-soft", k ? 1.2 : 2); f.line(r[0], r[1], s[0], s[1], "--touch-soft", k ? 1.2 : 2); }
      f.axes();
      const sq = [[0, 0], [1, 0], [1, 1], [0, 1]].map((v) => ap(A, v)); f.poly(sq, "--touch", QL.isDark() ? "rgba(142,162,255,.18)" : "rgba(51,70,200,.12)", 1.5);
      const e1 = ap(A, [1, 0]), e2 = ap(A, [0, 1]);
      f.arrow(0, 0, e1[0], e1[1], "--plus", 3); f.arrow(0, 0, e2[0], e2[1], "--im", 3);
      f.text("Ae₁", e1[0] + 0.25, e1[1] - 0.2, "--plus", {bold: true, size: 13}); f.text("Ae₂", e2[0] - 0.3, e2[1] + 0.2, "--im", {bold: true, size: 13});
      if (probeA !== undefined) { const v = [Math.cos(probeA), Math.sin(probeA)], w = ap(A, v); f.circle(0, 0, 1, "--rule", 1, [2, 3]); f.arrow(0, 0, v[0], v[1], "--muted", 2); f.arrow(0, 0, w[0], w[1], "--minus", 2.6); f.dot(v[0], v[1], "--muted", 6, true); }
      let eigTxt = "";
      if (eig) { const [a, b, c, d] = M, tr = a + d, det = a * d - b * c, disc = tr * tr - 4 * det;
        if (disc >= -1e-9) { const ls = [(tr + Math.sqrt(Math.max(0, disc))) / 2, (tr - Math.sqrt(Math.max(0, disc))) / 2]; const seen = [];
          ls.forEach((l, j) => { let v = Math.abs(b) > 1e-9 ? [b, l - a] : Math.abs(c) > 1e-9 ? [l - d, c] : j ? [0, 1] : [1, 0]; const n = Math.hypot(...v); v = [v[0] / n, v[1] / n]; f.line(-v[0] * 9, -v[1] * 9, v[0] * 9, v[1] * 9, "--prob", 1.8, [7, 5]); seen.push(`λ = ${QL.num(l, 3)} along (${QL.num(v[0], 2)}, ${QL.num(v[1], 2)})`); });
          eigTxt = "<br><span class='probc'>eigen-directions (dashed green): " + seen.join("; ") + "</span>"; }
        else eigTxt = `<br><span class="minus">no real eigen-direction: every arrow turns. Complex eigenvalues ${QL.num(tr / 2, 3)} ± ${QL.num(Math.sqrt(-disc) / 2, 3)}i</span>`; }
      const det = M[0] * M[3] - M[1] * M[2];
      out.innerHTML = `A = [[${QL.num(M[0], 2)}, ${QL.num(M[1], 2)}], [${QL.num(M[2], 2)}, ${QL.num(M[3], 2)}]] &nbsp; first column = where e₁ goes, second = where e₂ goes<br>area of the square × det A = ${QL.num(det, 3)}${det < 0 ? " (negative: the map flips orientation)" : det === 0 ? " (squashed flat: not invertible)" : ""}` + eigTxt;
      if (cfg.onDraw) cfg.onDraw(f, A, M);
    };
    if (probeA !== undefined) f.handle(() => [Math.cos(probeA), Math.sin(probeA)], (p) => { probeA = Math.atan2(p[1], p[0]); });
    const inputs = [0, 1, 2, 3].map((i) => { const x = el("input", {type: "number", step: 0.1, value: M[i], "aria-label": "matrix entry " + (i + 1), style: "width:4.2em;font:inherit;padding:4px 6px;border:1.5px solid var(--rule);border-radius:6px;background:var(--bg);color:var(--ink)"}); x.oninput = () => { M[i] = +x.value || 0; t = 1; f.redraw(); }; return x; });
    const setM = (m) => { M = m.slice(); inputs.forEach((x, i) => (x.value = QL.num(M[i], 3).replace("−", "-"))); t = 0; QL.tween(1100, (e) => { t = e; f.redraw(); }); };
    if (cfg.edit !== false) h.append(el("div", {class: "row"}, el("span", {class: "muted"}, "A ="), el("span", {style: "display:inline-grid;grid-template-columns:auto auto;gap:4px;border-left:2px solid var(--ink);border-right:2px solid var(--ink);border-radius:6px;padding:3px 6px"}, ...inputs), el("button", {class: "btn primary", onclick: () => setM(M)}, "Animate")));
    if (cfg.presets) { const row = el("div", {class: "row"}); Object.entries(cfg.presets).forEach(([k, m]) => row.append(el("button", {class: "btn", onclick: () => setM(m)}, k))); h.append(row); }
    if (cfg.eigenToggle) h.append(el("button", {class: "btn" + (eig ? " on" : ""), onclick: (e) => { eig = !eig; e.target.classList.toggle("on"); f.redraw(); }}, "Show eigen-directions"));
    h.append(out); if (cfg.cap) h.append(el("p", {class: "cap", html: cfg.cap}));
    f.redraw();
    return {setM, fig: f};
  };

  /* ---------------- widget registry ---------------- */
  const defs = {};
  QL.def = (name, fn) => { defs[name] = fn; };
  function initWidgets() {
    document.querySelectorAll("[data-w]").forEach((host) => {
      if (host.dataset.ready) return;
      const fn = defs[host.dataset.w]; if (!fn) { console.warn("No widget", host.dataset.w); return; }
      let cfg = {}; const s = host.querySelector("script[type='application/json']"); if (s) cfg = JSON.parse(s.textContent);
      host.dataset.ready = 1;
      try { fn(host, cfg); } catch (e) { console.error(host.dataset.w, e); host.append(el("p", { class: "warn" }, "This interactive failed to load: " + e.message)); }
    });
  }
  // generic built-ins
  QL.def("matrix-grid", (h, cfg) => QL.matrixGrid(h, cfg));
  QL.def("circuit", (h, cfg) => {
    if (cfg.oracleFns) cfg.cols.forEach((col) => [].concat(col).forEach((op) => { if (op.f && typeof op.f === "string") op.f = new Function("i", "return " + op.f); }));
    QL.circuitStepper(h, cfg);
  });
  QL.def("bloch-free", (h) => { // drag θ, φ sliders, read the state
    const b = new QL.Bloch(h); const out = el("div", { class: "readout" });
    const t = el("input", { type: "range", min: 0, max: 180, value: 60 }), p = el("input", { type: "range", min: 0, max: 359, value: 30 });
    const upd = () => { const th = QL.rad(+t.value), ph = QL.rad(+p.value); b.setAngles(th, ph); out.innerHTML = `θ = ${t.value}°, φ = ${p.value}° → |ψ⟩ = ${QL.num(Math.cos(th / 2))}|0⟩ + ${QL.cnice(C.scale(C.exp(ph), Math.sin(th / 2)))}|1⟩ · P(0) = ${QL.num(Math.cos(th / 2) ** 2)}`; };
    t.oninput = p.oninput = upd; h.append(el("label", {}, "θ", t), el("label", {}, "φ", p), out); upd();
  });

  function init() {
    chrome();
    document.querySelectorAll(".quiz").forEach(quiz);
    document.querySelectorAll("[data-flash]").forEach((h) => { const cards = JSON.parse(document.getElementById("cards").textContent); QL.flashdeck(h, cards); });
    initWidgets();
  }
  QL.init = init;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => setTimeout(init, 0)); else setTimeout(init, 0);
})();
