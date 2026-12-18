// ADLA Studio. One config object: swap the game's name here (and in <title>/OG tags if needed).
const CONFIG = {
  GAME_NAME: "Vera",
};

(() => {
  const root = document.documentElement;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp01 = (n) => Math.max(0, Math.min(1, n));

  // Game name (single swap point)
  document.querySelectorAll("[data-game-name]").forEach((el) => (el.textContent = CONFIG.GAME_NAME));

  // Staggered reveal on enter
  document.querySelectorAll("section").forEach((sec) => {
    sec.querySelectorAll(".rise").forEach((el, i) => el.style.setProperty("--i", i % 5));
  });
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { threshold: 0.15, rootMargin: "0px 0px -6% 0px" });
  document.querySelectorAll(".rise").forEach((el) => io.observe(el));

  // Statement: words change colour as you scroll through it (solid colours, no gradient)
  const statement = document.getElementById("statement");
  let words = [];
  const marks = statement ? [...statement.querySelectorAll("mark")] : [];
  if (statement) {
    const wrap = (node) => {
      [...node.childNodes].forEach((n) => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach((part) => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.append(part); return; }
            const s = document.createElement("span"); s.className = "w"; s.textContent = part; frag.append(s);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1) wrap(n);
      });
    };
    wrap(statement);
    words = [...statement.querySelectorAll(".w")];
  }

  // Scroll-linked effects (one rAF-throttled handler)
  const world = document.querySelector(".world-shot");
  const veraSec = document.getElementById("vera");
  let ticking = false;
  const onScroll = () => {
    const vh = innerHeight;
    if (words.length) {
      const r = statement.getBoundingClientRect();
      const p = clamp01((vh * 0.85 - r.top) / (r.height + vh * 0.3));
      const n = Math.round(p * words.length);
      words.forEach((w, i) => w.classList.toggle("on", reduce || i < n));
      marks.forEach((m) => m.classList.toggle("lit", reduce || [...m.querySelectorAll(".w")].every((w) => w.classList.contains("on"))));
    }
    if (veraSec && !reduce) {
      const r = veraSec.getBoundingClientRect();
      root.style.setProperty("--vp", clamp01((vh - r.top) / (r.height + vh)).toFixed(3));
    }
    if (world && !reduce) {
      const r = world.getBoundingClientRect();
      root.style.setProperty("--wp", clamp01((vh - r.top) / (r.height + vh)).toFixed(3));
    }
    ticking = false;
  };
  addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  addEventListener("resize", onScroll);
  onScroll();

  // Pointer / tilt parallax on the hero island (translate only)
  const hero = document.querySelector(".hero");
  if (!reduce && hero) {
    let tx = 0, ty = 0, x = 0, y = 0, raf = 0;
    const tick = () => {
      x += (tx - x) * 0.08; y += (ty - y) * 0.08;
      hero.style.setProperty("--px", x.toFixed(3));
      hero.style.setProperty("--py", y.toFixed(3));
      raf = Math.abs(tx - x) + Math.abs(ty - y) > 0.001 ? requestAnimationFrame(tick) : 0;
    };
    const kick = () => { if (!raf) raf = requestAnimationFrame(tick); };
    addEventListener("pointermove", (e) => {
      if (e.pointerType === "touch") return;
      tx = (e.clientX / innerWidth) * 2 - 1; ty = (e.clientY / innerHeight) * 2 - 1; kick();
    }, { passive: true });
    addEventListener("deviceorientation", (e) => {
      if (e.gamma == null) return;
      tx = Math.max(-1, Math.min(1, e.gamma / 30)); ty = Math.max(-1, Math.min(1, (e.beta - 45) / 30)); kick();
    }, { passive: true });
  }

  // Contact form (Web3Forms relay: the recipient address never appears on the page)
  const form = document.getElementById("contact-form");
  if (!form) return;
  const status = form.querySelector(".status");
  const send = form.querySelector(".send");
  const say = (msg, cls) => { status.textContent = msg; status.className = "status " + (cls || ""); };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (data.botcheck) return; // honeypot
    if (!data.name.trim() || !/^\S+@\S+\.\S+$/.test(data.email) || !data.message.trim()) {
      return say("Please fill in your name, a valid email and a message.", "err");
    }
    if (data.access_key === "YOUR_ACCESS_KEY") {
      return say("The contact form isn't switched on yet. Please check back soon.", "err");
    }
    send.disabled = true; say("Sending…");
    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(data),
      });
      const json = await res.json();
      if (!json.success) throw new Error(json.message || "failed");
      form.reset(); say("Thanks! We'll get back to you soon.", "ok");
    } catch {
      say("Something went wrong. Please try again in a moment.", "err");
    } finally {
      send.disabled = false;
    }
  });
})();
