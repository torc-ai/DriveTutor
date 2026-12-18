/* DriveTutor project page: synced side-by-side rollout players and BibTeX copy. No dependencies. */
(function () {
  "use strict";

  var V = "static/video/", P = "static/img/posters/";
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Clip metadata comes from web_clips.py (segs: [t0, t1, speed] in sim seconds; output is 30 fps).
  // Both sides of a scene share one speed schedule, so they stay aligned in simulator time.
  var SETS = {
    teacher: {
      left: { title: "Without skills", sub: "" },
      right: { title: "With skills", sub: "" },
      // Scenes are grouped by the skill that solved them (from the run logs); the picker shows one skill at a time.
      skills: [
        { key: "pass", label: "Pass stopped vehicle" },
        { key: "backoff", label: "Back-off maneuver" },
        { key: "gap", label: "Gap-width readout" },
        { key: "bev", label: "BEV view on turns" },
        { key: "clear", label: "Path clearance check" }
      ],
      scenes: [
        {
          id: "E", skill: "backoff", name: "Oncoming car", base: "w_E_base", fix: "w_E_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "PandaSet &middot; hard"
        },
        {
          id: "K028", skill: "backoff", name: "Head-on, narrow street", base: "w_K028_base", fix: "w_K028_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "PandaSet &middot; hard"
        },
        {
          id: "G", skill: "gap", name: "Narrow gap", base: "w_G_base", fix: "w_G_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "PandaSet &middot; medium"
        },
        {
          id: "P038", skill: "pass", name: "Stopped sedan", base: "w_P038_base", fix: "w_P038_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "PandaSet &middot; medium"
        },
        {
          id: "P053", skill: "pass", name: "Stopped van", base: "w_P053_base", fix: "w_P053_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "PandaSet &middot; medium"
        },
        {
          id: "B1820", skill: "bev", name: "T-junction turn", base: "w_B1820_base", fix: "w_B1820_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "KITTI-360 &middot; medium"
        },
        {
          id: "B8440", skill: "bev", name: "Left turn", base: "w_B8440_base", fix: "w_B8440_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "KITTI-360 &middot; medium"
        },
        {
          id: "A090", skill: "pass", name: "Stopped vehicle", base: "w_A090_base", fix: "w_A090_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "PandaSet &middot; medium"
        },
        {
          id: "P0930", skill: "bev", name: "Downhill bend", base: "w_P0930_base", fix: "w_P0930_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "nuScenes &middot; medium"
        },
        {
          id: "021H", skill: "backoff", name: "Head-on car", base: "w_021H_base", fix: "w_021H_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "PandaSet &middot; hard"
        },
        {
          id: "028M", skill: "pass", name: "Double-parked car", base: "w_028M_base", fix: "w_028M_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "PandaSet &middot; medium"
        },
        {
          id: "W1067", skill: "pass", name: "Stopped car", base: "w_W1067_base", fix: "w_W1067_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "Waymo &middot; medium"
        },
        {
          id: "D0167", skill: "pass", name: "Stopped SUV", base: "w_D0167_base", fix: "w_D0167_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "nuScenes &middot; hard"
        },
        {
          id: "D3425", skill: "pass", name: "Stopped car, residential", base: "w_D3425_base", fix: "w_D3425_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "Waymo &middot; medium"
        },
        {
          id: "D1560", skill: "backoff", name: "Oncoming car, residential", base: "w_D1560_base", fix: "w_D1560_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "KITTI-360 &middot; hard"
        },
        {
          id: "D1027", skill: "backoff", name: "Car mid-street", base: "w_D1027_base", fix: "w_D1027_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "Waymo &middot; hard"
        },
        {
          id: "D1442", skill: "bev", name: "Left turn at T-junction", base: "w_D1442_base", fix: "w_D1442_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "off route", fixVerdict: "completed",
          caption: "Waymo &middot; hard"
        },
        {
          id: "D2800", skill: "clear", name: "Cars on both sides", base: "w_D2800_base", fix: "w_D2800_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "KITTI-360 &middot; medium"
        },
        // r29: held-out scenes from the cumulative ablation (step that adds the skill vs. the step before it).
        {
          id: "G6180", skill: "gap", name: "Gap between parked cars", base: "w_G6180_base", fix: "w_G6180_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "KITTI-360 &middot; medium"
        },
        {
          id: "G044", skill: "gap", name: "Stopped car, pick a side", base: "w_G044_base", fix: "w_G044_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "stuck", fixVerdict: "completed",
          caption: "PandaSet &middot; medium"
        },
        {
          id: "C124", skill: "clear", name: "Car at the lane edge", base: "w_C124_base", fix: "w_C124_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "PandaSet &middot; hard"
        },
        {
          id: "C322", skill: "clear", name: "SUV at the kerb", base: "w_C322_base", fix: "w_C322_fix",
          segs: [[0, 1e9, 3]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "Waymo &middot; medium"
        }
      ]
    },
    student: {
      left: { title: "ReCogDrive", sub: "base model" },
      right: { title: "DriveTutor student", sub: "fine-tuned on teacher rollouts" },
      scenes: [
        {
          id: "039", name: "Oncoming car", base: "w_039_base", fix: "w_039_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "HUGSIM &middot; PandaSet &middot; hard"
        },
        {
          id: "028H", name: "Oncoming car, narrow street", base: "w_028H_base", fix: "w_028H_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "HUGSIM &middot; PandaSet &middot; hard"
        },
        {
          id: "S6180", name: "Oncoming car, residential", base: "w_S6180_base", fix: "w_S6180_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "HUGSIM &middot; KITTI-360 &middot; medium"
        },
        {
          id: "S027", name: "Car at crosswalk", base: "w_S027_base", fix: "w_S027_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "HUGSIM &middot; PandaSet &middot; hard"
        },
        {
          id: "1820", name: "Parked car in lane", base: "w_1820_base", fix: "w_1820_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "HUGSIM &middot; KITTI-360 &middot; medium"
        },
        {
          id: "113M", name: "Slow lead car", base: "w_113M_base", fix: "w_113M_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "HUGSIM &middot; PandaSet &middot; medium"
        },
        {
          id: "W1006", name: "Parked van", base: "w_W1006_base", fix: "w_W1006_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "collision", fixVerdict: "completed",
          caption: "HUGSIM &middot; Waymo &middot; easy"
        },
        {
          id: "S1820E", name: "Right turn at junction", base: "w_S1820E_base", fix: "w_S1820E_ft",
          segs: [[0, 6, 2], [6, 1e9, 6]], baseVerdict: "off road", fixVerdict: "completed",
          caption: "HUGSIM &middot; KITTI-360 &middot; easy"
        },
        {
          id: "56bf", name: "Roundabout", base: "w_56bf_base", fix: "w_56bf_ft",
          segs: [[0, 1e9, 2]], baseVerdict: "off road", fixVerdict: "takes the roundabout",
          caption: "AlpaSim"
        },
        {
          id: "4951", name: "Turn", base: "w_4951_base", fix: "w_4951_ft",
          segs: [[0, 1e9, 2]], baseVerdict: "off road", fixVerdict: "makes the turn",
          caption: "AlpaSim"
        }
      ]
    }
  };

  function speedAt(segs, t) {
    var out = 0;
    for (var i = 0; i < segs.length; i++) {
      var d = (segs[i][1] - segs[i][0]) / segs[i][2];
      if (t < out + d || i === segs.length - 1) return segs[i][2];
      out += d;
    }
    return segs[segs.length - 1][2];
  }

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function side(meta, which) {
    var col = el("div", "side " + which);
    var head = el("div", "side-head", "<b>" + meta.title + "</b><span class=\"sub\">" + meta.sub + "</span>");
    col.appendChild(head);
    var tile = el("div", "tile");
    var v = document.createElement("video");
    v.muted = true; v.playsInline = true; v.preload = "none";
    v.setAttribute("muted", ""); v.setAttribute("playsinline", "");
    var speed = el("span", "chip speed");
    var verdict = el("span", "chip verdict");
    tile.appendChild(v); tile.appendChild(speed); tile.appendChild(verdict);
    col.appendChild(tile);
    return { col: col, tile: tile, video: v, speed: speed, verdict: verdict, title: head.querySelector("b"), sub: head.querySelector(".sub") };
  }

  function Compare(root) {
    var set = SETS[root.dataset.set];
    var picker = el("div", "scene-picker");
    var pair = el("div", "pair");
    var L = side(set.left, "left"), R = side(set.right, "right");
    pair.appendChild(L.col); pair.appendChild(R.col);
    var caption = el("p", "compare-caption");
    caption.setAttribute("aria-live", "polite");
    var ICON_PAUSE = "<svg viewBox=\"0 0 16 16\" fill=\"currentColor\" aria-hidden=\"true\"><path d=\"M4 2.5h3v11H4zM9 2.5h3v11H9z\"/></svg>";
    var ICON_PLAY = "<svg viewBox=\"0 0 16 16\" fill=\"currentColor\" aria-hidden=\"true\"><path d=\"M4.5 2.6v10.8L13.5 8z\"/></svg>";
    var toggle = el("button", "playpause", ICON_PAUSE);
    toggle.type = "button";
    toggle.setAttribute("aria-label", "Pause videos");
    var bar = el("div", "compare-bar");
    bar.appendChild(picker);
    var skillBar = null;
    if (set.skills) {
      skillBar = el("div", "skill-picker");
      skillBar.setAttribute("role", "group");
      skillBar.setAttribute("aria-label", "Filter scenarios by skill");
      root.appendChild(skillBar);
    }
    root.appendChild(bar); root.appendChild(pair); root.appendChild(caption);

    var scene = null, visible = false, userPaused = reduceMotion, restartTimer = null;

    function setPaused(p) {
      userPaused = p;
      toggle.innerHTML = p ? ICON_PLAY : ICON_PAUSE;
      toggle.setAttribute("aria-label", p ? "Play videos" : "Pause videos");
      if (p) { L.video.pause(); R.video.pause(); } else { play(); }
    }
    toggle.addEventListener("click", function () { setPaused(!userPaused); });
    [L, R].forEach(function (s) { s.tile.addEventListener("click", function () { setPaused(!userPaused); }); });

    function resetMarks() {
      [L, R].forEach(function (s) {
        s.verdict.classList.remove("show");
        s.tile.classList.remove("ended-bad", "ended-good");
      });
    }

    function restart() {
      clearTimeout(restartTimer);
      resetMarks();
      L.video.currentTime = 0; R.video.currentTime = 0;
      if (visible && !userPaused) play();
    }

    function play() {
      if (!visible || userPaused) return;
      // Start both together: wait until each side can play through its first frames.
      var notReady = [L, R].filter(function (s) { return !s.video.ended && s.video.readyState < 3; });
      if (notReady.length) {
        notReady.forEach(function (s) { s.video.addEventListener("canplay", play, { once: true }); });
        return;
      }
      [L, R].forEach(function (s) {
        if (!s.video.ended) { var p = s.video.play(); if (p && p.catch) p.catch(function () {}); }
      });
    }

    function onEnded(s, good) {
      s.verdict.classList.add("show");
      s.tile.classList.add(good ? "ended-good" : "ended-bad");
      s.speed.style.visibility = "hidden";
      if (L.video.ended && R.video.ended) {
        restartTimer = setTimeout(restart, 1800);
      }
    }

    L.video.addEventListener("ended", function () { onEnded(L, false); });
    R.video.addEventListener("ended", function () { onEnded(R, true); });

    function tick() {
      // Keep the two sides in lockstep while both are still running.
      if (scene && !L.video.paused && !R.video.paused && !L.video.ended && !R.video.ended &&
          Math.abs(L.video.currentTime - R.video.currentTime) > 0.12) {
        R.video.currentTime = L.video.currentTime;
      }
      if (scene) {
        [L, R].forEach(function (s) {
          if (!s.video.ended) {
            s.speed.style.visibility = "visible";
            s.speed.textContent = "▶▶ ×" + speedAt(scene.segs, s.video.currentTime);
          }
        });
      }
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);

    function load(sc, btn) {
      scene = sc;
      clearTimeout(restartTimer);
      resetMarks();
      picker.querySelectorAll("button[data-scene]").forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
      // Teacher rollouts: the titles name the skill currently selected, e.g. "Without back-off maneuver" / "With back-off maneuver".
      var lt = set.left.title, rt = sc.fixTitle || set.right.title;
      if (set.skills) {
        var sk = set.skills.filter(function (k) { return k.key === sc.skill; })[0];
        if (sk) {
          var nm = /^[A-Z][a-z]/.test(sk.label) ? sk.label.charAt(0).toLowerCase() + sk.label.slice(1) : sk.label;
          lt = "Without " + nm; rt = "With " + nm;
        }
      }
      L.title.textContent = lt; L.sub.textContent = set.left.sub;
      R.title.textContent = rt; R.sub.textContent = set.right.sub;
      L.video.poster = P + sc.base + ".webp"; R.video.poster = P + sc.fix + ".webp";
      L.video.src = V + sc.base + ".mp4"; R.video.src = V + sc.fix + ".mp4";
      L.video.setAttribute("aria-label", lt + ": " + sc.name + ", ends in " + sc.baseVerdict);
      R.video.setAttribute("aria-label", rt + ": " + sc.name + ", " + sc.fixVerdict);
      L.verdict.textContent = "✕ " + sc.baseVerdict; L.verdict.className = "chip verdict bad";
      R.verdict.textContent = "✓ " + sc.fixVerdict; R.verdict.className = "chip verdict good";
      caption.innerHTML = sc.caption;
      if (visible) { L.video.preload = R.video.preload = "auto"; L.video.load(); R.video.load(); play(); }
    }

    var sceneButtons = set.scenes.map(function (sc) {
      var b = el("button", null, "<img src=\"" + P + sc.fix + ".webp\" alt=\"\" loading=\"lazy\">" + sc.name);
      b.type = "button"; b.dataset.scene = sc.id;
      if (sc.skill) b.dataset.skill = sc.skill;
      b.addEventListener("click", function () { load(sc, b); });
      picker.appendChild(b);
      return b;
    });

    function showSkill(key, kb) {
      skillBar.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === kb ? "true" : "false"); });
      var first = -1;
      sceneButtons.forEach(function (b, i) {
        var on = b.dataset.skill === key;
        b.hidden = !on;
        if (on && first < 0) first = i;
      });
      picker.scrollLeft = 0;
      if (skillBar.scrollWidth > skillBar.clientWidth) skillBar.scrollLeft = Math.max(0, kb.offsetLeft - 20);
      if (first >= 0) load(set.scenes[first], sceneButtons[first]);
    }

    if (skillBar) {
      set.skills.forEach(function (k, i) {
        var n = set.scenes.filter(function (sc) { return sc.skill === k.key; }).length;
        if (!n) return;
        var kb = el("button", null, k.label + " <span class=\"n\">" + n + "</span>");
        kb.type = "button";
        kb.setAttribute("aria-label", k.label + ", " + n + (n === 1 ? " scenario" : " scenarios"));
        kb.addEventListener("click", function () { showSkill(k.key, kb); });
        skillBar.appendChild(kb);
        if (i === 0) showSkill(k.key, kb);
      });
    } else {
      load(set.scenes[0], sceneButtons[0]);
    }
    bar.appendChild(toggle);

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          visible = e.isIntersecting;
          if (visible) {
            if (L.video.preload === "none") { L.video.preload = R.video.preload = "auto"; L.video.load(); R.video.load(); }
            play();
          } else { L.video.pause(); R.video.pause(); }
        });
      }, { threshold: 0.35 }).observe(pair);
    } else { visible = true; play(); }
    if (reduceMotion) setPaused(true);
  }

  document.querySelectorAll(".compare[data-set]").forEach(function (root) { Compare(root); });

  // Pause the teaser when it scrolls out of view (it keeps its own controls).
  var teaser = document.getElementById("teaser-video");
  if (teaser && "IntersectionObserver" in window) {
    if (reduceMotion) { teaser.removeAttribute("autoplay"); teaser.pause(); }
    var pausedByScroll = false;
    new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting && !teaser.paused) { teaser.pause(); pausedByScroll = true; }
        else if (e.isIntersecting && pausedByScroll) { pausedByScroll = false; var p = teaser.play(); if (p && p.catch) p.catch(function () {}); }
      });
    }, { threshold: 0.2 }).observe(teaser);
  }

  // Fade the right edge of scrollable tables until the end is reached.
  document.querySelectorAll(".table-scroll").forEach(function (box) {
    function upd() { box.classList.toggle("at-end", box.scrollLeft + box.clientWidth >= box.scrollWidth - 2); }
    box.addEventListener("scroll", upd, { passive: true }); window.addEventListener("resize", upd); upd();
  });

  document.querySelectorAll("button[data-copy]").forEach(function (button) {
    button.addEventListener("click", function () {
      var text = document.getElementById(button.dataset.copy).textContent;
      navigator.clipboard.writeText(text).then(function () {
        button.textContent = "Copied";
        setTimeout(function () { button.textContent = "Copy"; }, 1600);
      }).catch(function () {
        var r = document.createRange(); r.selectNodeContents(document.getElementById(button.dataset.copy));
        var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
        button.textContent = "Press ⌘C";
      });
    });
  });

  // Skill library in the discovery figure: one skill is always open; a tile click (or arrow keys) switches it.
  (function () {
    var tiles = Array.prototype.slice.call(document.querySelectorAll(".skill-tile"));
    if (!tiles.length) return;
    var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function select(tile, focus) {
      tiles.forEach(function (t) {
        var on = t === tile;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute("aria-controls"));
        if (panel) {
          panel.hidden = !on;
          // the open skill's demo plays from the start; demos in closed panels stop
          var v = panel.querySelector("video");
          if (v) {
            if (!on) v.pause();
            else if (reduceMotion) v.controls = true;
            else { try { v.currentTime = 0; } catch (err) {} var pr = v.play(); if (pr && pr.catch) pr.catch(function () { v.controls = true; }); }
          }
        }
      });
      if (focus) tile.focus();
    }
    tiles.forEach(function (tile, i) {
      tile.addEventListener("click", function () { select(tile, false); });
      tile.addEventListener("keydown", function (e) {
        var step = { ArrowRight: 1, ArrowDown: 2, ArrowLeft: -1, ArrowUp: -2 }[e.key];
        if (e.key === "Home") step = -i; else if (e.key === "End") step = tiles.length - 1 - i;
        if (step === undefined) return;
        e.preventDefault();
        select(tiles[Math.min(tiles.length - 1, Math.max(0, i + step))], true);
      });
    });
    // the skill open on load (Overlay) plays its demo once the figure scrolls into view; demos pause out of view
    var figure = document.querySelector(".skill-info") || tiles[0].parentNode;
    if (!reduceMotion && "IntersectionObserver" in window) {
      var seen = false;
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          var open = tiles.filter(function (t) { return t.getAttribute("aria-selected") === "true"; })[0] || tiles[0];
          var panel = document.getElementById(open.getAttribute("aria-controls"));
          var v = panel && panel.querySelector("video");
          if (e.isIntersecting) {
            if (!seen) { seen = true; select(open, false); }
            else if (v && v.paused) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
          } else if (v) v.pause();
        });
      }, { threshold: 0.35 }).observe(figure);
    }
    // attention hint: from the first time the library is in view until a tile is clicked, the tiles hop
    // left to right every few seconds and they and the "Click a skill" chip glow gold (styles in style.css)
    var lib = tiles[0].closest(".lbox.lib") || tiles[0].parentNode;
    var hintOver = false;
    function stopHint() { hintOver = true; lib.classList.remove("hint"); }
    tiles.forEach(function (t, i) {
      t.style.setProperty("--i", i);
      t.addEventListener("click", stopHint);
      t.addEventListener("keydown", stopHint);
    });
    if ("IntersectionObserver" in window) {
      var hintObs = new IntersectionObserver(function (entries) {
        if (hintOver || !entries.some(function (e) { return e.isIntersecting; })) return;
        hintObs.disconnect();
        lib.classList.add("hint");
      }, { threshold: 0.6 });
      hintObs.observe(tiles[0].parentNode);
    }
  })();
})();
