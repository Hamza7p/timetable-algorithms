"use strict";
/* Export the timetable as a PDF without external libraries.
   Each page is rendered to canvas before being embedded in the PDF. */
const PDF = (() => {
  const W = 1684, M = 36, DAY_W = 104, TITLE_H = 58, HEAD_H = 46, LEGEND_H = 46, SCALE = 2;
  const TABLE_W = W - 2 * M, COL_W = (TABLE_W - DAY_W) / SLOTS;
  const INK = "#1b2236", LINE = "#2b3146", MUTED = "#5d6780";
  const HEAD_BG = "#dce4f7", DAY_BG = "#eef2fb", LECTURE_BG = "#ffffff";
  const LAB_BG = ["#f8e3e4", "#eebfc2", "#fbeedd", "#e6e1f6"];   // One color per course.
  const ACCENT = "#1f3a93";

  const font = (ctx, size, weight = 400) => { ctx.font = `${weight} ${size}px Almarai, sans-serif`; };
  const hour = i => { const m = 510 + i * 60; return `${(Math.floor(m / 60) - 1) % 12 + 1}:${String(m % 60).padStart(2, "0")}`; };

  function wrap(ctx, text, width) {
    const out = []; let line = "";
    for (const word of String(text).split(/\s+/)) {
      const next = line ? `${line} ${word}` : word;
      if (line && ctx.measureText(next).width > width) { out.push(line); line = word; }
      else line = next;
    }
    if (line) out.push(line);
    return out;
  }

  /* Cell lines use {text, size, weight, color}. */
  function cellLines(ctx, block, data) {
    const find = (k, id) => nm(data[k].find(x => x.id === id));
    const first = block.items[0], s = first.s, course = find("courses", s.course_id);
    const width = block.dur * COL_W - 18, lines = [];
    const add = (text, size, weight = 400, color = INK) => {
      font(ctx, size, weight);
      wrap(ctx, text, width).forEach(t => lines.push({ text: t, size, weight, color }));
    };
    if (s.kind === "lecture") {
      add(course, 20, 800);
      add(`${find("instructors", s.instructor_id)}  •  ${find("rooms", first.room_id)}`, 16, 700, ACCENT);
    } else {
      add(`${t("pdfLab")} ${course}`, 15, 800);
      block.items.sort((a, b) => a.s.group - b.s.group).forEach(e =>
        add(`${find("instructors", e.s.instructor_id)}  •  ${t("group")} ${e.s.group}  •  ${find("rooms", e.room_id)}`, 13.5));
    }
    return lines;
  }
  const textHeight = lines => lines.reduce((h, l) => h + l.size * 1.55, 0);

  /* Assign each day's blocks to lanes, then expand blocks across free lanes. */
  function layoutDay(ctx, entries, data, courseColor) {
    const merged = new Map();
    for (const e of entries) {
      const key = [e.s.course_id, e.s.kind, e.start, e.s.duration].join("|");
      if (!merged.has(key)) merged.set(key, { start: e.start, dur: e.s.duration, items: [] });
      merged.get(key).items.push(e);
    }
    const blocks = [...merged.values()].sort((a, b) => a.start - b.start || b.dur - a.dur);
    const lanes = [];
    const free = (lane, b) => lane.every(o => b.start + b.dur <= o.start || o.start + o.dur <= b.start);
    for (const b of blocks) {
      let i = lanes.findIndex(l => free(l, b));
      if (i < 0) i = lanes.push([]) - 1;
      lanes[i].push(b); b.from = b.to = i;
    }
    for (const b of blocks) {
      while (b.to + 1 < lanes.length && free(lanes[b.to + 1], b)) lanes[++b.to].push(b);
      while (b.from > 0 && free(lanes[b.from - 1], b)) lanes[--b.from].push(b);
      b.lines = cellLines(ctx, b, data);
      const s = b.items[0].s;
      b.fill = s.kind === "lecture" ? LECTURE_BG : LAB_BG[courseColor.get(s.course_id) % LAB_BG.length];
    }
    const heights = Array(Math.max(lanes.length, 1)).fill(lanes.length ? 34 : 70);
    for (const b of [...blocks].sort((a, c) => (a.to - a.from) - (c.to - c.from))) {
      const span = heights.slice(b.from, b.to + 1), need = textHeight(b.lines) + 16;
      const missing = need - span.reduce((x, y) => x + y, 0);
      if (missing > 0) for (let i = b.from; i <= b.to; i++) heights[i] += missing / span.length;
    }
    const total = heights.reduce((x, y) => x + y, 0);
    if (total < 92) heights[heights.length - 1] += 92 - total;
    return { blocks, heights, height: heights.reduce((x, y) => x + y, 0) };
  }

  function drawPage(cohort, entries, data, opts) {
    const rtl = S.lang === "ar";
    const canvas = document.createElement("canvas"), ctx = canvas.getContext("2d");
    const courseColor = new Map([...new Set(entries.map(e => e.s.course_id))].sort().map((id, i) => [id, i]));
    const days = DAYS.map(d => ({ d, ...layoutDay(ctx, entries.filter(e => e.day === d), data, courseColor) }));
    // Stretch rows to fill the page when the timetable is short.
    const natural = days.reduce((h, d) => h + d.height, 0);
    const room = Math.round(W / Math.SQRT2) - M * 2 - TITLE_H - HEAD_H - LEGEND_H;
    const stretch = Math.max(1, room / natural);
    days.forEach(d => { d.heights = d.heights.map(h => h * stretch); d.height *= stretch; });
    const tableH = HEAD_H + natural * stretch;
    const H = M * 2 + TITLE_H + tableH + LEGEND_H;
    canvas.width = W * SCALE; canvas.height = Math.ceil(H) * SCALE;
    ctx.scale(SCALE, SCALE);
    ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, W, H);
    ctx.direction = rtl ? "rtl" : "ltr"; ctx.textAlign = "center"; ctx.textBaseline = "middle";

    // Logical x starts from the day-column side (the right in RTL).
    const box = (x, y, w, h, fill, lineWidth = 1.2) => {
      const left = rtl ? W - M - x - w : M + x;
      ctx.fillStyle = fill; ctx.fillRect(left, y, w, h);
      ctx.strokeStyle = LINE; ctx.lineWidth = lineWidth; ctx.strokeRect(left, y, w, h);
      return left + w / 2;
    };
    const write = (text, cx, cy, size, weight = 400, color = INK, maxWidth) => {
      font(ctx, size, weight); ctx.fillStyle = color; ctx.fillText(text, cx, cy, maxWidth);
    };

    const title = [t("uni"), t("faculty"), t("program"), `${t("yearName")} ${t("y" + cohort.year)}`,
      `${t("dept")} ${t(cohort.spec)}`, `${t("academicYear")} ${opts.academicYear}`, opts.semester].filter(Boolean).join("  –  ");
    write(title, box(0, M, TABLE_W, TITLE_H, "#fff", 2.4), M + TITLE_H / 2, 20, 800, INK, TABLE_W - 24);

    let y = M + TITLE_H;
    write(t("day"), box(0, y, DAY_W, HEAD_H, HEAD_BG), y + HEAD_H / 2, 17, 800);
    for (let i = 0; i < SLOTS; i++) {
      const cx = box(DAY_W + i * COL_W, y, COL_W, HEAD_H, HEAD_BG);
      ctx.direction = "ltr";   // In RTL, the start of the interval is on the right.
      write(rtl ? `${hour(i + 1)} - ${hour(i)}` : `${hour(i)} - ${hour(i + 1)}`, cx, y + HEAD_H / 2, 15.5, 700);
      ctx.direction = rtl ? "rtl" : "ltr";
    }
    y += HEAD_H;

    for (const day of days) {
      write(t(day.d), box(0, y, DAY_W, day.height, DAY_BG), y + day.height / 2, 18, 800);
      for (let i = 0; i < SLOTS; i++) box(DAY_W + i * COL_W, y, COL_W, day.height, "#fff", .4);
      for (const b of day.blocks) {
        const top = y + day.heights.slice(0, b.from).reduce((x, z) => x + z, 0);
        const h = day.heights.slice(b.from, b.to + 1).reduce((x, z) => x + z, 0);
        const cx = box(DAY_W + b.start * COL_W, top, b.dur * COL_W, h, b.fill);
        let ty = top + (h - textHeight(b.lines)) / 2;
        for (const l of b.lines) {
          write(l.text, cx, ty + l.size * .775, l.size, l.weight, l.color, b.dur * COL_W - 10);
          ty += l.size * 1.55;
        }
      }
      ctx.strokeStyle = LINE; ctx.lineWidth = 2.4; ctx.strokeRect(M, y, TABLE_W, day.height);
      y += day.height;
    }
    ctx.lineWidth = 2.4; ctx.strokeRect(M, M, TABLE_W, TITLE_H + tableH);
    write(opts.note || t("pdfLegend"), W / 2, y + LEGEND_H / 2 + 6, 14, 700, opts.note ? "#a0141e" : MUTED);
    return canvas;
  }

  /* Build a minimal PDF with one landscape A4 page per JPEG image. */
  function build(canvases) {
    const enc = new TextEncoder(), chunks = [], offsets = [];
    let size = 0;
    const push = x => { const b = typeof x === "string" ? enc.encode(x) : x; chunks.push(b); size += b.length; };
    const object = (id, body, stream) => {
      offsets[id] = size; push(`${id} 0 obj\n${body}\n`);
      if (stream) { push("stream\n"); push(stream); push("\nendstream\n"); }
      push("endobj\n");
    };
    const PW = 841.89, PH = 595.28;
    push("%PDF-1.4\n");
    object(1, "<< /Type /Catalog /Pages 2 0 R >>");
    object(2, `<< /Type /Pages /Count ${canvases.length} /Kids [${canvases.map((_, i) => `${3 + i * 3} 0 R`).join(" ")}] >>`);
    canvases.forEach((c, i) => {
      const id = 3 + i * 3;
      const jpg = Uint8Array.from(atob(c.toDataURL("image/jpeg", .94).split(",")[1]), ch => ch.charCodeAt(0));
      const k = Math.min(PW / c.width, PH / c.height), w = c.width * k, h = c.height * k;
      const draw = enc.encode(`q ${w.toFixed(2)} 0 0 ${h.toFixed(2)} ${((PW - w) / 2).toFixed(2)} ${((PH - h) / 2).toFixed(2)} cm /Im Do Q`);
      object(id, `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${PW} ${PH}] /Resources << /XObject << /Im ${id + 2} 0 R >> >> /Contents ${id + 1} 0 R >>`);
      object(id + 1, `<< /Length ${draw.length} >>`, draw);
      object(id + 2, `<< /Type /XObject /Subtype /Image /Width ${c.width} /Height ${c.height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpg.length} >>`, jpg);
    });
    const xref = size, count = offsets.length;
    push(`xref\n0 ${count}\n0000000000 65535 f \n`);
    for (let i = 1; i < count; i++) push(`${String(offsets[i]).padStart(10, "0")} 00000 n \n`);
    push(`trailer\n<< /Size ${count} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF`);
    return new Blob(chunks, { type: "application/pdf" });
  }

  async function create(cohorts, result, data, opts) {
    await Promise.all([400, 700, 800].map(w => document.fonts.load(`${w} 16px Almarai`, t("app"))));
    const sessions = Object.fromEntries(result.sessions.map(s => [s.id, s]));
    const all = result.placements.map(p => ({ ...p, s: sessions[p.session_id] }));
    return build(cohorts.map(c =>
      drawPage(c, all.filter(e => e.s.year === c.year && e.s.specializations.includes(c.spec)), data, opts)));
  }

  const cohorts = result => [4, 5].flatMap(year => SPECS
    .filter(spec => result.sessions.some(s => s.year === year && s.specializations.includes(spec)))
    .map(spec => ({ year, spec })));

  return { create, cohorts };
})();
