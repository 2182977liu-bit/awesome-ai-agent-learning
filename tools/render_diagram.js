// 把 Excalidraw 风格元素 JSON 渲染成手绘 SVG（roughjs 与 Excalidraw 同款引擎）
const fs = require('fs');
const rough = require('roughjs');
const gen = rough.generator();

const els = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const OUT = process.argv[3];

function roundedRectPath(x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2);
  return `M${x + r},${y} L${x + w - r},${y} Q${x + w},${y} ${x + w},${y + r} ` +
         `L${x + w},${y + h - r} Q${x + w},${y + h} ${x + w - r},${y + h} ` +
         `L${x + r},${y + h} Q${x},${y + h} ${x},${y + h - r} ` +
         `L${x},${y + r} Q${x},${y} ${x + r},${y} Z`;
}
function diamondPath(x, y, w, h) {
  return `M${x + w / 2},${y} L${x + w},${y + h / 2} L${x + w / 2},${y + h} L${x},${y + h / 2} Z`;
}
function pathsOf(drawable) {
  return gen.toPaths(drawable).map(p => {
    const fill = p.fill && p.fill !== 'none' ? p.fill : 'none';
    return `<path d="${p.d}" stroke="${p.stroke || 'none'}" stroke-width="${p.strokeWidth || 1}" fill="${fill}" fill-rule="evenodd" stroke-linecap="round" stroke-linejoin="round"/>`;
  }).join('');
}
function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

// 文本：多行居中
function textSvg(x, y, text, fontSize, color, anchor, cx) {
  const lines = String(text).split('\n');
  const lh = fontSize * 1.35;
  const total = lines.length * lh;
  let ty = y - total / 2 + lh * 0.8;
  return lines.map(ln => {
    const t = `<text x="${cx}" y="${ty}" font-size="${fontSize}" fill="${color}" text-anchor="${anchor}" font-family="'Noto Sans CJK SC','Noto Sans SC',sans-serif">${esc(ln)}</text>`;
    ty += lh;
    return t;
  }).join('');
}

let body = [];
let minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
function bound(x, y, w, h) {
  minX = Math.min(minX, x); minY = Math.min(minY, y);
  maxX = Math.max(maxX, x + w); maxY = Math.max(maxY, y + h);
}

for (const e of els) {
  if (e.type === 'cameraUpdate') continue;
  const stroke = e.strokeColor || '#1e1e1e';
  const bg = e.backgroundColor || 'transparent';
  const sw = e.strokeWidth || 2;
  const roughness = e.roughness != null ? e.roughness : 1;
  const opts = { stroke, strokeWidth: sw, roughness, seed: 42, bowing: 1 };
  if (bg && bg !== 'transparent') { opts.fill = bg; opts.fillStyle = 'solid'; }
  if (e.opacity != null && e.opacity < 100) opts.stroke = stroke; // 分区淡色靠 fill
  if (e.type === 'rectangle') {
    const r = e.roundness ? 12 : 0;
    const d = roundedRectPath(e.x, e.y, e.width, e.height, r);
    body.push(pathsOf(gen.path(d, opts)));
    bound(e.x, e.y, e.width, e.height);
    if (e.label) body.push(textSvg(0, e.y + e.height / 2, e.label.text, e.label.fontSize || 18, stroke === '#1e1e1e' ? '#1e1e1e' : '#1e1e1e', 'middle', e.x + e.width / 2));
  } else if (e.type === 'ellipse') {
    body.push(pathsOf(gen.ellipse(e.x + e.width / 2, e.y + e.height / 2, e.width, e.height, opts)));
    bound(e.x, e.y, e.width, e.height);
    if (e.label) body.push(textSvg(0, e.y + e.height / 2, e.label.text, e.label.fontSize || 18, '#1e1e1e', 'middle', e.x + e.width / 2));
  } else if (e.type === 'diamond') {
    body.push(pathsOf(gen.path(diamondPath(e.x, e.y, e.width, e.height), opts)));
    bound(e.x, e.y, e.width, e.height);
    if (e.label) body.push(textSvg(0, e.y + e.height / 2, e.label.text, e.label.fontSize || 18, '#1e1e1e', 'middle', e.x + e.width / 2));
  } else if (e.type === 'text') {
    const fs_ = e.fontSize || 20;
    const w = String(e.text).split('\n').reduce((m, l) => Math.max(m, l.length), 0) * fs_;
    body.push(textSvg(e.x, e.y + fs_ / 2, e.text, fs_, stroke, 'start', e.x));
    bound(e.x, e.y, w, fs_ * 1.4 * String(e.text).split('\n').length);
  } else if (e.type === 'arrow' || e.type === 'line') {
    const pts = (e.points || []).map(p => [e.x + p[0], e.y + p[1]]);
    if (pts.length < 2) continue;
    const lo = { stroke, strokeWidth: sw, roughness, seed: 7, bowing: 1 };
    if (e.strokeStyle === 'dashed') lo.strokeLineDash = [9, 7];
    body.push(pathsOf(gen.linearPath(pts, lo)));
    pts.forEach(p => bound(p[0], p[1], 0, 0));
    // 箭头头部
    if (e.type === 'arrow' && e.endArrowhead !== null) {
      const [ax, ay] = pts[pts.length - 1];
      const [bx, by] = pts[pts.length - 2];
      const ang = Math.atan2(ay - by, ax - bx);
      const L = 14;
      for (const s of [-1, 1]) {
        const hx = ax - L * Math.cos(ang + s * 0.45);
        const hy = ay - L * Math.sin(ang + s * 0.45);
        body.push(pathsOf(gen.line(ax, ay, hx, hy, { stroke, strokeWidth: sw, roughness: 0.6, seed: 3 })));
      }
    }
    if (e.label) {
      // 取最长边的中点放标签，避免压在被跨越的盒子上
      let best = 0, bl = -1;
      for (let i = 0; i < pts.length - 1; i++) {
        const L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
        if (L > bl) { bl = L; best = i; }
      }
      const a = pts[best], b2 = pts[best + 1];
      const mid = [(a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2];
      const vertical = Math.abs(b2[1] - a[1]) > Math.abs(b2[0] - a[0]);
      if (vertical) {
        body.push(textSvg(0, mid[1], e.label.text, e.label.fontSize || 15, '#1e1e1e', 'start', mid[0] + 10));
        bound(mid[0], mid[1] - 20, 160, 40);
      } else {
        body.push(textSvg(0, mid[1] - 14, e.label.text, e.label.fontSize || 15, '#1e1e1e', 'middle', mid[0]));
        bound(mid[0] - 80, mid[1] - 34, 160, 30);
      }
    }
  }
}
const pad = 30;
minX -= pad; minY -= pad; maxX += pad; maxY += pad;
const W = maxX - minX, H = maxY - minY;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="${minX} ${minY} ${W} ${H}"><rect x="${minX}" y="${minY}" width="${W}" height="${H}" fill="#ffffff"/>${body.join('')}</svg>`;
fs.writeFileSync(OUT, svg);
console.log('SVG written', OUT, Math.round(W) + 'x' + Math.round(H));