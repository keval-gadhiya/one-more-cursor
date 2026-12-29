// Scrolling is the clock. Every frame is worked out from one number, the
// position in screens, so the story runs the same way forwards and backwards.
import { chapters, people } from './chapters.js';
import { water } from './water.js';

const $ = (s, root = document) => root.querySelector(s);
const stage = $('#stage'), ride = $('#ride'), title = $('#title'), tagline = $('#tagline');
const frame = $('#frame'), soon = $('#soon'), hint = $('#hint'), years = $('#years');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const clamp = (t, a = 0, b = 1) => Math.max(a, Math.min(b, t));
const lerp = (a, b, t) => a+(b-a)*t;
const smooth = t => { t = clamp(t); return t*t*(3-2*t); };
const settle = t => 1-(1-clamp(t))**3;
const over = (t, a, b) => clamp((t-a)/(b-a));

// A chapter begins on blank paper: a cursor draws a frame (DRAW), the frame
// grows to fill the screen (GROW), the painting stays, and the camera leaves
// through its door. The last bit of every door is paper again.
const DRAW = .8, GROW = .8;
let clock = 0;
const scenes = chapters.map((chapter, i) => {
  const el = $(`[data-id="${chapter.id}"]`);
  const start = clock, full = start+(i ? DRAW+GROW : 0), go = full+chapter.stay, end = go+chapter.leave;
  clock = end+(i ? .12 : -.18);
  return { ...chapter, i, el, start, full, go, end, cards: [...el.querySelectorAll('.card')], portalEl: $('.portal', el), imgs: {} };
});
const last = scenes.at(-1);
const END = last.end+1.25;

// ---- cursors
const pointer = (name, { color, text }) => {
  const el = document.createElement('div');
  el.className = 'cursor';
  el.style.setProperty('--c', color);
  if (text) el.style.setProperty('--t', text);
  el.innerHTML = `<svg viewBox="0 0 34 34"><path d="M4 3 31 14 19 18.500 14 31Z" fill="${color}" stroke="#fff6e4" stroke-width="3" stroke-linejoin="round"/><path d="M4 3 19 18.500 14 31Z" fill="#000" opacity=".2"/></svg><span></span>`;
  $('span', el).textContent = name;
  $('#cursors').append(el);
  const room = $('span', el).offsetWidth+30;
  return { el, room, x: null, y: null, shown: 0, tx: 0, ty: 0, show: 0 };
};
const cursors = Object.fromEntries(Object.entries(people).map(([n, p]) => [n, pointer(n, p)]));
function place(name, x, y, show) {
  const c = cursors[name];
  // On narrow screens the name must stay readable at the edge.
  c.tx = show && W < 800 ? Math.min(x, W-c.room) : x; c.ty = y; c.show = show;
}

// ---- chapters menu
const menu = scenes.map(s => {
  const li = document.createElement('li'), a = document.createElement('a');
  a.href = `#${s.id}`; a.textContent = s.label;
  li.append(a); $('ol', years).append(li);
  return a;
});
const rider = $('span', years);
rider.innerHTML = '<svg viewBox="0 0 34 34" width="18" height="18"><path d="M4 3 31 14 19 18.500 14 31Z" fill="#c8432a" stroke="#fff6e4" stroke-width="4" stroke-linejoin="round" transform="rotate(200 17 17)"/></svg>';
const homeOf = s => s.i ? s.full+.42 : 0;

// ---- geometry
let W = 1, H = 1, shape = 'wide';
const mouse = { x: 0, y: 0, toX: 0, toY: 0 };
function measure() {
  W = stage.clientWidth; H = stage.clientHeight;
  const next = W/H < .8 ? 'tall' : 'wide';
  if (next !== shape) { shape = next; scenes.forEach(park); }
  ride.style.height = `${Math.ceil(H*(END+1))}px`;
  for (const s of scenes) {
    const art = s.art[shape], [w, h] = art.size, [l, t, r, b] = art.door;
    const k = Math.max(W/w, H/h)*1.035;
    const dw = (r-l)*w*k, dh = (b-t)*h*k;
    s.k = k; s.w = w*k; s.h = h*k;
    s.dx = (l+r)/2*s.w; s.dy = (t+b)/2*s.h; s.dw = dw; s.dh = dh;
    // Keep the door in the middle of narrow screens, without baring an edge.
    s.ox = clamp(W/2-s.dx, W-s.w, 0); s.oy = (H-s.h)*.5;
    s.zoom = Math.max(W/dw, H/dh)*1.12;
    for (const [name, img] of Object.entries(s.imgs)) fit(s, name, img);
    if (s.portalEl) fitPortal(s);
  }
  title.base = null;
  wake();
}
function fit(s, name, img) { img.style.width = `${s.w}px`; img.style.height = `${s.h}px`; }
function fitPortal(s) {
  // Drawn at its final size, then scaled down, so it is sharp when it matters.
  const c = s.portalEl, fine = Math.min(devicePixelRatio, 1.5);
  c.style.width = `${s.dw*s.zoom}px`; c.style.height = `${s.dh*s.zoom}px`;
  const kw = Math.min(1, 1500/(s.dw*s.zoom*fine))*fine;
  c.width = Math.round(s.dw*s.zoom*kw); c.height = Math.round(s.dh*s.zoom*kw);
}

// ---- only the scenes near the reader exist; the rest give their memory back
function ready(s) {
  if (s.ready) return;
  s.ready = true;
  for (const [name, file] of Object.entries(s.art[shape].layers)) {
    const img = $(`img.${name}`, s.el);
    s.imgs[name] = img; fit(s, name, img);
    img.src = `art/${file}.webp`;
    img.decode?.().then(wake, () => {});
  }
}
function park(s) {
  dry(s);
  if (!s.ready) return;
  s.ready = false;
  s.el.classList.remove('on');
  for (const img of Object.values(s.imgs)) img.removeAttribute('src');
  s.imgs = {};
}
function wet(s) {
  if (s.pool !== undefined) return;
  s.pool = null;
  const art = new Image();
  art.src = `art/${s.portal}.webp`;
  art.decode().then(() => {
    if (s.pool !== null) return;
    s.pool = water(s.portalEl, art) || undefined;
    wake();
  }, () => {});
}
function dry(s) {
  if (s.pool === undefined) return;
  s.pool?.release?.();
  s.pool = undefined;
  if (!s.portalEl) return;
  // A canvas keeps its lost context, so the next visit starts with a new one.
  const fresh = s.portalEl.cloneNode();
  s.portalEl.replaceWith(fresh); s.portalEl = fresh;
}

// ---- the camera: a dolly towards the door. Layers with depth < 1 lag behind.
function look(s, z, depth = 1) {
  const q = z**depth, k = s.zoom > 1 ? (1-1/z)/(1-1/s.zoom) : 0;
  const px = lerp(s.ox+s.dx, W/2, k), py = lerp(s.oy+s.dy, H/2, k);
  const drift = calm.matches ? 0 : (1-k)*(depth*14-4);
  return { x: px-s.dx*q-mouse.x*drift, y: py-s.dy*q-mouse.y*drift*.5, q };
}
const DEPTH = { sky: .1, back: .86, main: 1, near: 1.45 };
function shoot(s, z) {
  for (const [name, img] of Object.entries(s.imgs)) {
    const v = look(s, z, DEPTH[name]);
    img.style.transform = `translate3d(${v.x}px,${v.y}px,0) scale(${v.q})`;
  }
}
const onto = (s, z, [fx, fy]) => { const v = look(s, z); return [v.x+fx*s.w*v.q, v.y+fy*s.h*v.q]; };

function hill(s, t) {
  const u = over(t, s.go, s.end), z = calm.matches ? 1 : Math.exp(Math.log(s.zoom)*(u*u*(1.6-.6*u)))*(1+.02*over(t, 0, s.go));
  shoot(s, z);
  const far = look(s, z, .5);
  title.style.transform = `translate3d(${-mouse.x*5}px,${-over(t,0,s.end)*H*.1}px,0) scale(${1+(far.q-1)*.6})`;
  const v = look(s, z);
  tagline.style.width = `${s.dw}px`; tagline.style.height = `${s.dh}px`;
  tagline.style.transform = `translate3d(${v.x+(s.dx-s.dw/2)*v.q}px,${v.y+(s.dy-s.dh/2)*v.q}px,0) scale(${v.q})`;
  tagline.style.transformOrigin = '0 0';
  tagline.style.opacity = 1-smooth(over(u, .3, .62));
  s.el.style.opacity = 1-smooth(over(u, calm.matches ? .3 : .78, .97));
  if (t > s.end) return;
  const wide = shape === 'wide', spot = onto(s, z, wide ? [.578,.575] : [.6,.545]);
  const home = smooth(over(u, .2, .9));
  // The cursor belongs to the reader, not to the picture: it never grows.
  const draw = drawing(scenes[1], 0);
  place('you', lerp(spot[0], draw[0], home)+mouse.x*10, lerp(spot[1], draw[1], home)+mouse.y*8, 1);
}

// The frame is a small copy of the whole screen, so growing it is one scale.
const SMALL = () => shape === 'wide' ? .56 : .6;
function drawing(s, d) {
  const m = SMALL(), x = (W-W*m)/2, y = (H-H*m)/2+H*(shape === 'wide' ? .02 : 0);
  return [x+W*m*d, y+H*m*d, m, x, y];
}
let ripples = 0;
function painting(s, t, now) {
  const draw = settle(over(t, s.start+.12, s.start+DRAW)), grow = smooth(over(t, s.start+DRAW, s.full));
  const [cx, cy, m, x, y] = drawing(s, draw);
  const scale = lerp(m, 1, grow), left = lerp(x, 0, grow), top = lerp(y, 0, grow);
  s.el.style.transform = calm.matches || scale === 1 ? 'none' : `translate3d(${left}px,${top}px,0) scale(${scale})`;
  s.el.style.clipPath = draw < 1 && !calm.matches ? `inset(0 ${(1-draw)*100}% ${(1-draw)*100}% 0)` : 'none';
  const leave = over(t, s.go, s.end), u = leave*leave*(1.7-.7*leave);
  const z = calm.matches ? 1 : Math.exp(Math.log(s.zoom)*over(u, 0, .8))*(1+.05*smooth(over(t, s.start+DRAW, s.go))*(1-over(u,0,.8)));
  shoot(s, z);
  s.el.style.opacity = calm.matches ? smooth(over(t, s.start, s.start+.4))*(1-smooth(over(leave, .5, 1))) : 1;

  frame.style.opacity = calm.matches ? 0 : over(draw, .01, .05)*(1-over(grow, .55, .95));
  frame.style.width = `${W*scale*draw}px`; frame.style.height = `${H*scale*draw}px`;
  frame.style.transform = `translate3d(${left}px,${top}px,0)`;
  $('b', frame).textContent = s.label;

  // The door: the pool rises out of the screen, live.
  if (s.portalEl) {
    const p = s.portalEl, v = look(s, z), near = smooth(over(z, 1.7, 2.5));
    p.style.opacity = s.pool ? near : 0;
    p.style.transform = `translate3d(${v.x+(s.dx-s.dw/2)*v.q}px,${v.y+(s.dy-s.dh/2)*v.q}px,0) scale(${v.q/s.zoom})`;
    if (t > s.go-.9 && t < s.end+.1 && !calm.matches) wet(s); else dry(s);
    if (s.pool && near > 0) { s.pool.draw(now); s.live = true; } else s.live = false;
  }
  // Paper opens from the middle of the door, like a drop landing.
  const drop = smooth(over(u, .84, 1)), paper = $('#paper');
  paper.style.zIndex = drop > 0 ? 1 : '';
  paper.style.clipPath = drop > 0 && drop < 1 ? `circle(${drop*72}% at 50% 50%)` : 'none';
  if (drop > 0 && calm.matches) paper.style.zIndex = '';

  const step = (s.go-s.full-.05)/s.cards.length;
  s.cards.forEach((card, i) => {
    const a = s.full+i*step-(i ? 0 : .12), b = s.full+(i+1)*step;
    const come = settle(over(t, a, a+.26)), gone = smooth(over(t, b-.2, b-.02));
    card.style.opacity = come*(1-gone);
    card.style.transform = calm.matches ? 'none' : `translate3d(0,${(1-come)*46-gone*30}px,0)`;
  });

  const guests = s.art[shape].cursors || {};
  const names = Object.keys(guests);
  const into = smooth(over(u, .05, .5));
  names.forEach((name, i) => {
    const come = settle(over(t, s.start+DRAW+.35+i*.22, s.full+.35+i*.2)), side = i%2 ? 1 : -1;
    const [gx, gy] = onto(s, z, guests[name]), bob = calm.matches ? 0 : Math.sin(now/900+i*2.4)*5;
    // On the way in they circle the ball and touch the water.
    const ring = now/1500+i*Math.PI, pr = Math.min(W,H)*.27, px = W*.52+Math.cos(ring)*pr*1.25, py = H*.5+Math.sin(ring)*pr*.8;
    place(name, lerp(lerp(gx+side*W*.6, gx, come), px, calm.matches ? 0 : into), lerp(lerp(gy-H*.12, gy, come)+bob, py, calm.matches ? 0 : into), come*(1-over(u, .86, .95)));
  });
  if (s.live && into > .7 && drop < .5 && now-ripples > 260) {
    ripples = now;
    const c = cursors[names[Math.floor(now/260)%names.length]];
    if (c) touch(s, c.x, c.y, .55, now);
  }

  // The reader's cursor draws the frame, then steps aside.
  const aside = shape === 'wide' ? [W*.83, H*.72] : [W*.8, H*.3], back = drawing(s, 0);
  const goAside = smooth(grow), again = smooth(over(u, .8, 1));
  let yx = lerp(cx, aside[0], goAside), yy = lerp(cy, aside[1], goAside);
  yx = lerp(yx, s === last ? W/2-12 : back[0], again); yy = lerp(yy, s === last ? H*.5 : back[1], again);
  const tuck = t > s.full && shape === 'tall' ? 0 : 1;
  place('you', yx+mouse.x*12*goAside, yy+mouse.y*10*goAside, calm.matches ? 0 : Math.max(tuck, over(u, .86, .95)));
}
function touch(s, x, y, strength, now) {
  const box = s.portalEl.getBoundingClientRect();
  const fx = (x-box.left)/box.width, fy = (y-box.top)/box.height;
  if (fx > 0 && fx < 1 && fy > 0 && fy < 1) s.pool.drop(fx, fy, strength, now);
}

// ---- one frame
let spot = -1, speed = 0, task = 0, before = 0, leaping = false, playing = 0;
function wake() { if (!task) task = requestAnimationFrame(tick); }
function tick(now) {
  task = 0;
  const dt = Math.min(.05, (now-before)/1000 || .016);
  before = now;
  const goal = clamp(scrollY/H, 0, END);
  if (calm.matches || leaping || spot < 0) { spot = goal; speed = 0; leaping = false; for (const c of Object.values(cursors)) c.x = null; }
  else {
    // A critically damped spring: it follows the scroll without overshooting.
    const w = 13, n = Math.ceil(dt/.008), h = dt/n;
    for (let i = 0; i < n; i++) { speed += (w*w*(goal-spot)-2*w*speed)*h; spot += speed*h; }
    if (Math.abs(goal-spot) < .0002 && Math.abs(speed) < .002) { spot = goal; speed = 0; }
  }
  const f = 1-Math.exp(-dt*6);
  mouse.x += (mouse.toX-mouse.x)*f; mouse.y += (mouse.toY-mouse.y)*f;

  for (const c of Object.values(cursors)) c.show = 0;
  frame.style.opacity = 0;
  $('#paper').style.zIndex = ''; $('#paper').style.clipPath = 'none';
  let here = scenes[0], alive = false;
  for (const s of scenes) {
    if (spot > s.start-1.4 && spot < s.end+.5) ready(s); else park(s);
    const on = s.ready && spot >= s.start && spot < s.end+.02;
    s.el.classList.toggle('on', on);
    if (spot >= s.start+(s.i ? .3 : 0)) here = s;
    if (!on) { for (const c of s.cards) c.style.opacity = 0; if (s.portalEl) dry(s); continue; }
    if (s.i) { painting(s, spot, now); alive ||= s.live || spot > s.full-.4 && spot < s.end; } else hill(s, spot);
  }
  const after = over(spot, last.end, last.end+.5);
  soon.style.opacity = smooth(after);
  if (spot >= last.end) place('you', W/2-12+mouse.x*12, H*.5+mouse.y*10, 1);
  hint.classList.toggle('off', spot > .06);

  let moving = false;
  for (const c of Object.values(cursors)) {
    if (c.x === null) { c.x = c.tx; c.y = c.ty; c.shown = c.show; }
    const g = calm.matches ? 1 : 1-Math.exp(-dt*22);
    c.x += (c.tx-c.x)*g; c.y += (c.ty-c.y)*g; c.shown += (c.show-c.shown)*g;
    if (Math.abs(c.tx-c.x)+Math.abs(c.ty-c.y) > .1 || Math.abs(c.show-c.shown) > .004) moving = true;
    c.el.style.opacity = c.shown < .01 ? 0 : c.shown;
    c.el.style.transform = `translate3d(${c.x}px,${c.y}px,0)`;
  }
  ride_menu(here);
  if (spot !== goal || moving || alive && !calm.matches || Math.abs(mouse.x-mouse.toX)+Math.abs(mouse.y-mouse.toY) > .002) wake();
}
let current = null;
function ride_menu(here) {
  if (current !== here) {
    current = here;
    menu.forEach((a, i) => i === here.i ? a.setAttribute('aria-current', 'step') : a.removeAttribute('aria-current'));
  }
  const i = here.i, a = menu[i], b = menu[i+1], u = b ? smooth(over(spot, homeOf(here), homeOf(scenes[i+1]))) : 0;
  const mid = e => e.offsetLeft+e.offsetWidth/2;
  rider.style.transform = `translate3d(${lerp(mid(a), b ? mid(b) : 0, u)-9}px,0,0)`;
}

// ---- input
addEventListener('scroll', wake, { passive: true });
addEventListener('pointermove', e => {
  if (calm.matches) return;
  if (e.pointerType === 'mouse') { mouse.toX = e.clientX/W*2-1; mouse.toY = e.clientY/H*2-1; }
  for (const s of scenes) if (s.live) touch(s, e.clientX, e.clientY, .5, performance.now());
  wake();
}, { passive: true });
addEventListener('pointerdown', e => { for (const s of scenes) if (s.live) touch(s, e.clientX, e.clientY, 1.3, performance.now()); }, { passive: true });
document.documentElement.addEventListener('pointerleave', () => { mouse.toX = mouse.toY = 0; wake(); });
new ResizeObserver(measure).observe(stage);
calm.addEventListener('change', wake);
function visit() {
  const s = scenes.find(s => s.id === decodeURIComponent(location.hash.slice(1)));
  if (!s) return;
  leaping = true;
  scrollTo({ top: Math.ceil(homeOf(s)*H), behavior: 'instant' });
  wake();
}
addEventListener('hashchange', visit);
document.addEventListener('click', e => {
  const a = e.target.closest?.('a[href^="#"]');
  // The same link twice does not change the address, but should still move.
  if (a && a.hash === location.hash) { e.preventDefault(); visit(); }
});
measure();
visit();
document.documentElement.dataset.ready = '';
Object.assign(window, { story: { scenes, END, homeOf } });
