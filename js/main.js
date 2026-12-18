// ADLA Studio. One config object: swap the game's name here (and in <title>/OG tags if needed).
const CONFIG = {
  GAME_NAME: "Vera",
};

(() => {
  const root = document.documentElement;
  const scroller = document.getElementById("scroller");
  const screens = [...document.querySelectorAll(".screen")];
  const dots = [...document.querySelectorAll(".dots button")];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Game name (single swap point)
  document.querySelectorAll("[data-game-name]").forEach((el) => (el.textContent = CONFIG.GAME_NAME));

  // Stagger reveal order inside each section
  screens.forEach((s) => s.querySelectorAll(".rise").forEach((el, i) => el.style.setProperty("--i", i)));

  // Reveal on enter + current dot
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) {
        e.target.classList.add("in");
        const idx = screens.indexOf(e.target);
        dots.forEach((d, i) => d.setAttribute("aria-current", String(i === idx)));
      }
    });
  }, { root: scroller, threshold: 0.55 });
  screens.forEach((s) => io.observe(s));

  // Navigation: dots, cue, keyboard
  const go = (i) => {
    i = Math.max(0, Math.min(screens.length - 1, i));
    screens[i].scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
  };
  const current = () => Math.round(scroller.scrollTop / scroller.clientHeight);
  document.querySelectorAll("[data-go]").forEach((b) => b.addEventListener("click", () => go(+b.dataset.go)));
  addEventListener("keydown", (e) => {
    if (e.target.closest("input, textarea")) return;
    if (["ArrowDown", "PageDown", " "].includes(e.key)) { e.preventDefault(); go(current() + 1); }
    if (["ArrowUp", "PageUp"].includes(e.key)) { e.preventDefault(); go(current() - 1); }
  });
  scroller.focus({ preventScroll: true });

  // Pointer parallax (eased) and scroll progress
  if (!reduce) {
    let tx = 0, ty = 0, x = 0, y = 0, raf = 0;
    const tick = () => {
      x += (tx - x) * 0.08; y += (ty - y) * 0.08;
      root.style.setProperty("--px", x.toFixed(3));
      root.style.setProperty("--py", y.toFixed(3));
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

    scroller.addEventListener("scroll", () => {
      root.style.setProperty("--sp", (scroller.scrollTop / scroller.clientHeight).toFixed(3));
    }, { passive: true });

    // Tile tilt
    document.querySelectorAll(".tile").forEach((t) => {
      t.addEventListener("pointermove", (e) => {
        if (e.pointerType === "touch") return;
        const r = t.getBoundingClientRect();
        t.style.setProperty("--ry", (((e.clientX - r.left) / r.width - 0.5) * 8).toFixed(2) + "deg");
        t.style.setProperty("--rx", (-((e.clientY - r.top) / r.height - 0.5) * 8).toFixed(2) + "deg");
      });
      t.addEventListener("pointerleave", () => { t.style.setProperty("--rx", "0deg"); t.style.setProperty("--ry", "0deg"); });
    });
  }

  // Contact form (Web3Forms relay: the recipient address never appears on the page)
  const form = document.getElementById("contact");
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
