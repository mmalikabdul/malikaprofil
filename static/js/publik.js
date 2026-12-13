/* MalikaProfil: menu mobile + animasi 2D logistik (kapal kontainer, truk kontainer, mobil box) di header.
   Ringan (Canvas 2D murni, tanpa pustaka), DPR <= 1.5, berhenti saat tidak terlihat, patuh prefers-reduced-motion. */
(function () {
  "use strict";

  var btn = document.getElementById("pub-menu-btn");
  var nav = document.getElementById("pub-nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var buka = nav.classList.toggle("terbuka");
      btn.setAttribute("aria-expanded", buka ? "true" : "false");
    });
  }

  var diam = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function pasangAdegan(wadah) {
    var cv = wadah.querySelector("canvas.pub-kanvas");
    if (!cv || !cv.getContext) return;
    var ctx = cv.getContext("2d");
    var hero = wadah.classList.contains("pub-hero");
    var W = 0, H = 0, terlihat = true, jalan = false, waktu = 0;
    var mouse = { tx: 0, ty: 0, px: 0, py: 0 };
    var kapal = [], kendaraan = [], awan = [];

    function siapkanEntitas() {
      kapal = [
        { x: W * 0.12, vx: 0.34, skala: hero ? 1.0 : 0.78, fase: 0.2 },
        { x: W * 0.68, vx: -0.24, skala: hero ? 0.78 : 0.62, fase: 2.1 }
      ];
      kendaraan = [
        { jenis: "truk", x: W * 0.08, vx: 0.85, skala: hero ? 1.0 : 0.82 },
        { jenis: "box", x: W * 0.56, vx: 1.15, skala: hero ? 0.92 : 0.76 },
        { jenis: "truk", x: W * 0.84, vx: -0.78, skala: hero ? 0.88 : 0.72 }
      ];
      awan = [
        { x: W * 0.15, y: H * 0.18, r: 34, vx: 0.10 },
        { x: W * 0.48, y: H * 0.14, r: 42, vx: 0.08 },
        { x: W * 0.80, y: H * 0.22, r: 30, vx: 0.12 }
      ];
    }

    function ukur() {
      var dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      W = wadah.clientWidth;
      H = wadah.clientHeight;
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      siapkanEntitas();
      if (diam) gambar();
    }

    function gambarKapal(x, y, s, arah, fase) {
      ctx.save();
      ctx.translate(x, y + Math.sin(waktu * 0.03 + fase) * 2.2);
      ctx.scale(arah * s, s);

      // Riak air di belakang kapal
      ctx.strokeStyle = "rgba(186, 214, 255, 0.22)";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(-78, 2);
      ctx.lineTo(-108 - Math.sin(waktu * 0.05 + fase) * 6, 2);
      ctx.moveTo(-72, 6);
      ctx.lineTo(-96, 6);
      ctx.stroke();

      // Lambung kapal
      ctx.fillStyle = "rgba(226, 238, 255, 0.18)";
      ctx.strokeStyle = "rgba(186, 214, 255, 0.42)";
      ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(-66, 0);
      ctx.lineTo(62, 0);
      ctx.lineTo(74, -14);
      ctx.lineTo(-60, -14);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Anjungan (bridge) kapal
      ctx.fillStyle = "rgba(255, 255, 255, 0.24)";
      ctx.fillRect(-52, -36, 18, 22);
      ctx.strokeRect(-52, -36, 18, 22);
      ctx.fillStyle = "rgba(147, 197, 253, 0.55)";
      ctx.fillRect(-48, -32, 10, 4);

      // Tumpukan kontainer (3 kolom x 2 lapis)
      var warnaK = ["rgba(147, 197, 253, 0.34)", "rgba(255, 255, 255, 0.26)", "rgba(253, 186, 116, 0.32)"];
      for (var c = 0; c < 3; c++) {
        for (var l = 0; l < 2; l++) {
          ctx.fillStyle = warnaK[(c + l) % warnaK.length];
          ctx.fillRect(-26 + c * 26, -24 - l * 10, 23, 9);
          ctx.strokeStyle = "rgba(255, 255, 255, 0.28)";
          ctx.strokeRect(-26 + c * 26, -24 - l * 10, 23, 9);
        }
      }

      ctx.restore();
    }

    function gambarTrukKontainer(x, y, s, arah) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(arah * s, s);

      // Sorot lampu depan halus
      var grd = ctx.createLinearGradient(52, -10, 96, -6);
      grd.addColorStop(0, "rgba(254, 240, 138, 0.28)");
      grd.addColorStop(1, "rgba(254, 240, 138, 0)");
      ctx.fillStyle = grd;
      ctx.beginPath();
      ctx.moveTo(52, -11);
      ctx.lineTo(96, -18);
      ctx.lineTo(96, -2);
      ctx.closePath();
      ctx.fill();

      // Kontainer belakang
      ctx.fillStyle = "rgba(226, 238, 255, 0.16)";
      ctx.strokeStyle = "rgba(186, 214, 255, 0.42)";
      ctx.lineWidth = 1.3;
      ctx.fillRect(-56, -30, 80, 22);
      ctx.strokeRect(-56, -30, 80, 22);
      // Garis rusuk kontainer
      ctx.strokeStyle = "rgba(255, 255, 255, 0.16)";
      for (var g = -44; g < 20; g += 12) {
        ctx.beginPath();
        ctx.moveTo(g, -29);
        ctx.lineTo(g, -9);
        ctx.stroke();
      }

      // Sasis
      ctx.fillStyle = "rgba(186, 214, 255, 0.35)";
      ctx.fillRect(-58, -8, 108, 3);

      // Kepala truk (kabin)
      ctx.fillStyle = "rgba(255, 255, 255, 0.24)";
      ctx.strokeStyle = "rgba(186, 214, 255, 0.48)";
      ctx.beginPath();
      ctx.moveTo(27, -8);
      ctx.lineTo(27, -26);
      ctx.lineTo(44, -26);
      ctx.lineTo(52, -17);
      ctx.lineTo(52, -8);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Kaca kabin
      ctx.fillStyle = "rgba(147, 197, 253, 0.52)";
      ctx.beginPath();
      ctx.moveTo(35, -23);
      ctx.lineTo(43, -23);
      ctx.lineTo(49, -17);
      ctx.lineTo(35, -17);
      ctx.closePath();
      ctx.fill();

      // Roda
      var roda = [-44, -32, 12, 41];
      for (var r = 0; r < roda.length; r++) {
        ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
        ctx.strokeStyle = "rgba(226, 238, 255, 0.55)";
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(roda[r], -4, 4.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }

      ctx.restore();
    }

    function gambarMobilBox(x, y, s, arah) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(arah * s, s);

      // Sorot lampu depan
      var grd = ctx.createLinearGradient(34, -9, 70, -6);
      grd.addColorStop(0, "rgba(254, 240, 138, 0.24)");
      grd.addColorStop(1, "rgba(254, 240, 138, 0)");
      ctx.fillStyle = grd;
      ctx.beginPath();
      ctx.moveTo(34, -10);
      ctx.lineTo(70, -16);
      ctx.lineTo(70, -2);
      ctx.closePath();
      ctx.fill();

      // Box kargo
      ctx.fillStyle = "rgba(255, 255, 255, 0.18)";
      ctx.strokeStyle = "rgba(186, 214, 255, 0.44)";
      ctx.lineWidth = 1.3;
      ctx.fillRect(-34, -26, 48, 19);
      ctx.strokeRect(-34, -26, 48, 19);

      // Kabin mobil box
      ctx.fillStyle = "rgba(255, 255, 255, 0.26)";
      ctx.beginPath();
      ctx.moveTo(15, -7);
      ctx.lineTo(15, -22);
      ctx.lineTo(27, -22);
      ctx.lineTo(34, -14);
      ctx.lineTo(34, -7);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Kaca depan
      ctx.fillStyle = "rgba(147, 197, 253, 0.55)";
      ctx.beginPath();
      ctx.moveTo(20, -19);
      ctx.lineTo(26, -19);
      ctx.lineTo(31, -14);
      ctx.lineTo(20, -14);
      ctx.closePath();
      ctx.fill();

      // Roda
      var roda = [-20, 24];
      for (var r = 0; r < roda.length; r++) {
        ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
        ctx.strokeStyle = "rgba(226, 238, 255, 0.55)";
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(roda[r], -4, 4.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }

      ctx.restore();
    }

    function gambar() {
      waktu += 1;
      mouse.px += (mouse.tx - mouse.px) * 0.05;
      mouse.py += (mouse.ty - mouse.py) * 0.05;
      ctx.clearRect(0, 0, W, H);

      var yLaut = hero ? H * 0.68 : H * 0.64;
      var yJalan = hero ? H * 0.90 : H * 0.92;
      var oxLaut = -mouse.px * (hero ? 14 : 6);
      var oxJalan = -mouse.px * (hero ? 24 : 10);

      // 1. Awan tipis di langit atas
      ctx.fillStyle = "rgba(255, 255, 255, 0.05)";
      for (var i = 0; i < awan.length; i++) {
        var a = awan[i];
        if (!diam) {
          a.x += a.vx;
          if (a.x > W + 90) a.x = -90;
        }
        var ax = a.x + oxLaut * 0.4;
        ctx.beginPath();
        ctx.arc(ax, a.y, a.r * 0.6, 0, Math.PI * 2);
        ctx.arc(ax + a.r * 0.55, a.y - 4, a.r * 0.72, 0, Math.PI * 2);
        ctx.arc(ax + a.r * 1.15, a.y, a.r * 0.55, 0, Math.PI * 2);
        ctx.fill();
      }

      // 2. Garis lengkung rute distribusi udara/laut halus
      ctx.save();
      ctx.setLineDash([5, 7]);
      ctx.strokeStyle = "rgba(186, 214, 255, 0.14)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(W * 0.06 + oxLaut * 0.5, yLaut - 45);
      ctx.quadraticCurveTo(W * 0.35 + oxLaut * 0.5, H * 0.16, W * 0.62 + oxLaut * 0.5, yLaut - 35);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(W * 0.42 + oxLaut * 0.5, yLaut - 30);
      ctx.quadraticCurveTo(W * 0.68 + oxLaut * 0.5, H * 0.18, W * 0.94 + oxLaut * 0.5, yLaut - 50);
      ctx.stroke();
      ctx.restore();

      // 3. Garis ombak laut halus
      ctx.strokeStyle = "rgba(186, 214, 255, 0.16)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      for (var wx = -20; wx <= W + 20; wx += 24) {
        var wy = yLaut + Math.sin((wx + waktu * 0.8) * 0.035) * 2.5;
        if (wx === -20) ctx.moveTo(wx, wy); else ctx.lineTo(wx, wy);
      }
      ctx.stroke();

      // 4. Kapal kontainer berlayar
      for (var k = 0; k < kapal.length; k++) {
        var kp = kapal[k];
        if (!diam) {
          kp.x += kp.vx;
          if (kp.vx > 0 && kp.x > W + 120) kp.x = -120;
          if (kp.vx < 0 && kp.x < -120) kp.x = W + 120;
        }
        gambarKapal(kp.x + oxLaut, yLaut, kp.skala, kp.vx >= 0 ? 1 : -1, kp.fase);
      }

      // 5. Jalur jalan raya / tol pelabuhan
      ctx.strokeStyle = "rgba(255, 255, 255, 0.18)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(0, yJalan);
      ctx.lineTo(W, yJalan);
      ctx.stroke();

      ctx.save();
      ctx.setLineDash([14, 14]);
      ctx.lineDashOffset = diam ? 0 : -(waktu * 0.6);
      ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
      ctx.beginPath();
      ctx.moveTo(0, yJalan + 7);
      ctx.lineTo(W, yJalan + 7);
      ctx.stroke();
      ctx.restore();

      // 6. Truk kontainer & mobil box melaju
      for (var v = 0; v < kendaraan.length; v++) {
        var kn = kendaraan[v];
        if (!diam) {
          kn.x += kn.vx;
          if (kn.vx > 0 && kn.x > W + 110) kn.x = -110;
          if (kn.vx < 0 && kn.x < -110) kn.x = W + 110;
        }
        var arah = kn.vx >= 0 ? 1 : -1;
        var yBaris = kn.vx >= 0 ? yJalan : yJalan + 9;
        if (kn.jenis === "truk") {
          gambarTrukKontainer(kn.x + oxJalan, yBaris, kn.skala, arah);
        } else {
          gambarMobilBox(kn.x + oxJalan, yBaris, kn.skala, arah);
        }
      }

      if (jalan) requestAnimationFrame(gambar);
    }

    function mulai() {
      if (diam || jalan || !terlihat || document.hidden) return;
      jalan = true;
      requestAnimationFrame(gambar);
    }
    function berhenti() { jalan = false; }

    wadah.addEventListener("pointermove", function (e) {
      var r = wadah.getBoundingClientRect();
      mouse.tx = ((e.clientX - r.left) / r.width) * 2 - 1;
      mouse.ty = ((e.clientY - r.top) / r.height) * 2 - 1;
    });
    wadah.addEventListener("pointerleave", function () {
      mouse.tx = 0;
      mouse.ty = 0;
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        terlihat = entries[0].isIntersecting;
        if (terlihat) mulai(); else berhenti();
      }).observe(wadah);
    }
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) berhenti(); else mulai();
    });
    var jeda;
    window.addEventListener("resize", function () {
      clearTimeout(jeda);
      jeda = setTimeout(ukur, 150);
    });

    ukur();
    mulai();
  }

  document.querySelectorAll(".pub-hero, .pub-kepala").forEach(pasangAdegan);
})();
