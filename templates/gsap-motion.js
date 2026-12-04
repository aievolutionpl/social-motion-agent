/* Original Social Motion Agent film helpers. GSAP runtime supplied by the existing pinned npm package. */
(function (root) {
  "use strict";
  function positive(value, name) {
    if (!Number.isFinite(value) || value <= 0) throw new RangeError(name + " must be positive");
    return value;
  }
  function time(value) {
    if (!Number.isFinite(value) || value < 0) throw new RangeError("Invalid timeline position");
    return value;
  }
  function master(gsap, duration) {
    positive(duration, "duration");
    const tl = gsap.timeline({ paused: true, defaults: { ease: "power3.out", duration: 0.6 } });
    // A finite clock tween makes even an intentional final hold seekable.
    tl.to({ progress: 0 }, { progress: 1, duration, ease: "none" }, 0);
    return tl;
  }
  function revealWords(tl, nodes, at, opts = {}) {
    const words = Array.from(nodes);
    if (!words.length) throw new Error("Missing word elements");
    const duration = positive(opts.duration ?? 0.62, "duration");
    const stagger = time(opts.stagger ?? 0.065);
    tl.fromTo(words,
      { yPercent: 104, autoAlpha: 0 },
      { yPercent: 0, autoAlpha: 1, duration, stagger, ease: opts.ease ?? "power4.out", immediateRender: true },
      time(at));
    return tl;
  }
  function focus(tl, node, at, opts = {}) {
    if (!node) throw new Error("Missing focus target");
    const duration = positive(opts.duration ?? 0.85, "duration");
    tl.to(node, { x: opts.x ?? 0, y: opts.y ?? 0, scale: opts.scale ?? 1,
      rotation: opts.rotation ?? 0, duration, ease: opts.ease ?? "power3.inOut" }, time(at));
    return tl;
  }
  function drawPath(tl, node, at, duration = 1) {
    if (!node) throw new Error("Missing SVG path; register DrawSVGPlugin before use");
    tl.fromTo(node, { drawSVG: "0%" }, { drawSVG: "100%", duration: positive(duration, "duration"),
      ease: "power2.inOut", immediateRender: true }, time(at));
    return tl;
  }
  function morph(tl, node, target, at, duration = 0.85) {
    if (!node || !target) throw new Error("Missing SVG morph shape; register MorphSVGPlugin before use");
    tl.to(node, { morphSVG: target, duration: positive(duration, "duration"), ease: "power3.inOut" }, time(at));
    return tl;
  }
  function bind(tl, duration, compositionId = "main") {
    positive(duration, "duration");
    if (tl.totalDuration() > duration + 1e-6) throw new RangeError("Motion exceeds composition duration");
    root.__timelines = root.__timelines || {};
    root.__timelines[compositionId] = tl.pause();
    root.seek = (seconds) => {
      if (!Number.isFinite(seconds)) throw new RangeError("Invalid seek time");
      tl.pause().totalTime(Math.max(0, Math.min(duration, seconds)), true);
    };
    root.seek(0);
    return tl;
  }
  root.SocialGSAP = Object.freeze({ master, revealWords, focus, drawPath, morph, bind });
})(window);
