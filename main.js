import { water } from './water.js';

// Scrolling is the clock. Every frame is worked out from one number, the
// position in screens, so the story runs the same way forwards and backwards.
const $ = (s, root = document) => root.querySelector(s), $$ = (s, root = document) => [...root.querySelectorAll(s)];
const stage = $('#stage'), ride = $('#ride'), title = $('#title'), sub = $('#sub'), dusk = $('#dusk'), fog = $('#fog'), hint = $('#hint'), real = $('#real');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const clamp = (t, a = 0, b = 1) => Math.max(a, Math.min(b, t));
const lerp = (a, b, t) => a+(b-a)*t;
const smooth = t => { t = clamp(t); return t*t*(3-2*t); };
const settle = t => 1-(1-clamp(t))**3;
const over = (t, a, b) => clamp((t-a)/(b-a));

// ---- the plan, in screens of scrolling
const LINE = .62, lines = $$('#talk > *');
const TALK = 2.95, DONE = TALK+LINE*lines.length;
const fogs = [{ close: 1.0, full: 1.62, part: 2.25, clear: 2.95, card: $('[data-at=meet]') },
              { close: DONE+.1, full: DONE+.7, part: DONE+1.35, clear: DONE+2.05, card: $('[data-at=idea]') },
              { close: DONE+3.3, full: DONE+3.92, part: DONE+4.0, clear: DONE+4.65 },
              { close: DONE+7.75, full: DONE+8.35, part: 99, clear: 100, card: $('[data-at=next]') }];
const END = DONE+8.7;
// Two scenes change places in the thick of the fog between them.
const swap = fogs.slice(0, -1).map(f => (f.full+f.part)/2);

// Points of the paintings, as fractions. `aim` is what the camera flies to:
// the round corner room on the tenth floor.
const plans = {
  office: { from: 0, to: 1.75, home: 0, zoom: 4.6,
    wide: { size: [2240,1260], aim: [.5,.335], anchor: .5, top: .19 }, tall: { size: [1260,2240], aim: [.5,.482], anchor: .62, top: .405 } },
  founders: { from: 1.55, to: swap[1], home: TALK+.3,
    wide: { size: [2240,1260], aim: [.5,.5], anchor: .55, mouth: .435, people: { dylan: [250,226,.8], evan: [1190,212,.8] } },
    tall: { size: [1260,2240], aim: [.5,.66], anchor: .72, mouth: .372, people: { dylan: [-100,826,.86], evan: [500,806,.86] } } },
  campus: { from: swap[1], to: fogs[2].full, home: fogs[1].clear+.25, zoom: 3.4, lines: [[fogs[1].clear-.1, fogs[1].clear+.85]],
    wide: { size: [2240,1260], aim: [.5,.596], anchor: .6 }, tall: { size: [1260,2240], aim: [.5,.69], anchor: .85 } },
  desk: { from: swap[2], to: END+1, home: fogs[2].clear+.1, zoom: 1.24, lines: [0,1,2,3].map(i => [fogs[2].clear-.2+i*.82, fogs[2].clear+.56+i*.82]),
    wide: { size: [2240,1260], aim: [.5,.57], anchor: .6, screen: [.3547,.4180,.6453,.7212], glow: [.5,.4,.62] }, tall: { size: [1260,2240], aim: [.5,.66], anchor: .8, screen: [.2966,.5909,.7034,.7570], glow: [.5,.56,1.15] } },
};
const scenes = Object.entries(plans).map(([id, plan]) => {
  const el = $(`[data-id="${id}"]`);
  return { id, ...plan, el, ready: false,
    layers: $$('.layer', el).map(el => ({ el, art: el.dataset.art, depth: +el.dataset.depth })),
    people: $$('.person', el).map(el => ({ el, name: el.dataset.name, face: $('b', el) })) };
});
const [office, founders, campus, desk] = scenes;
for (const s of scenes) s.words = $$('.line', s.el);

// ---- fog: a few banks that roll in from both sides, meet, and part again
const BANKS = [[-.12,-.06,-1],[.42,-.14,1],[.1,.2,-1],[.55,.26,1],[-.2,.48,-1],[.3,.56,1],[.6,.62,1],[.02,.74,-1]];
const banks = BANKS.map(([x, y, side], i) => {
  const el = document.createElement('i');
  el.style.backgroundImage = `url(art/fog-${i%3}.webp)`;
  fog.append(el);
  return { el, x, y, side, lag: (i*37%11)/11*.16 };
});
function weather(t) {
  let phase = 0;
  for (const f of fogs) {
    if (t > f.close && t < f.clear) phase = t < f.part ? over(t, f.close, f.full) : 1+over(t, f.part, f.clear);
    const show = smooth(over(t, f.full-.2, f.full+.05))*(1-smooth(over(t, f.part-.02, f.part+.22)));
    if (!f.card) continue;
    f.card.style.opacity = show;
    f.card.style.visibility = show > .004 ? 'visible' : 'hidden';
    f.card.style.transform = calm.matches ? 'none' : `translate3d(0,${(1-settle(over(t, f.full-.2, f.full+.15)))*40-smooth(over(t, f.part-.02, f.part+.3))*50}px,0)`;
  }
  const on = phase > 0 && phase < 2;
  fog.classList.toggle('on', on && !calm.matches);
  fog.style.setProperty('--veil', phase <= 1 ? smooth(over(phase, .62, .97)) : 1-smooth(over(phase, 1.02, 1.42)));
  if (!on || calm.matches) return;
  const bw = Math.max(W*.85, H*.95), bh = bw*760/1200;
  for (const { el, x, y, side, lag } of banks) {
    const into = smooth(over(phase, lag, .84+lag)), out = Math.max(0, phase-1-lag*.5), away = out*out*(1.9-.6*out);
    const px = x*W*1.02-bw*.18+side*((1-into)*(W+bw*.5)+away*(W+bw*.6)), py = y*H-bh*.18-away*H*.12;
    el.style.transform = `translate3d(${px}px,${py}px,0) scale(${1+away*.35})`;
  }
}

// ---- geometry
let W = 1, H = 1, shape = 'wide';
const mouse = { x: 0, y: 0, toX: 0, toY: 0 };
function measure() {
  W = stage.clientWidth; H = stage.clientHeight;
  const next = W/H < .8 ? 'tall' : 'wide';
  if (next !== shape) { shape = next; scenes.forEach(park); }
  stage.className = shape;
  ride.style.height = `${Math.ceil(H*(END+1))}px`;
  fog.style.setProperty('--w', `${Math.max(W*.85, H*.95)}px`);
  for (const s of scenes) {
    const p = s[shape], [w, h] = p.size, k = Math.max(W/w, H/h)*1.03;
    s.k = k; s.w = w*k; s.h = h*k;
    s.ax = p.aim[0]*s.w; s.ay = p.aim[1]*s.h;
    s.ox = clamp(W/2-s.ax, W-s.w, 0); s.oy = (H-s.h)*(s === office && W/H > 1.95 ? .12 : p.anchor);
    for (const l of s.layers) { l.el.style.width = `${s.w}px`; l.el.style.height = `${s.h}px`; }
    for (const one of s.people) { one.el.style.width = one.el.style.height = ''; one.el.style.width = `${1000*k*p.people[one.name][2]}px`; one.el.style.height = `${1150*k*p.people[one.name][2]}px`; }
  }
  const [sa, sb, sc, sd] = desk[shape].screen, sharp = Math.min(devicePixelRatio, 2)*desk.zoom;
  glass.style.width = `${(sc-sa)*desk.w}px`; glass.style.height = `${(sd-sb)*desk.h}px`;
  glass.width = Math.min(1200, (sc-sa)*desk.w*sharp); glass.height = glass.width*(sd-sb)*desk.h/((sc-sa)*desk.w);
  // The title fills the sky above the roof, whatever the screen.
  const roof = office.oy+office[shape].top*office.h, top = Math.max(H*.045, 22), rows = shape === 'tall' ? 3 : 1;
  title.style.setProperty('--size', `${Math.min(shape === 'tall' ? W*.27 : W*.112, (roof-top)/(rows*.95))}px`);
  title.style.paddingTop = `${top}px`;
  // A balanced line is shorter than its box, so each bubble shrinks to its words.
  for (const line of lines) {
    line.style.width = '';
    const range = document.createRange(), box = getComputedStyle(line);
    const wide = Math.max(...$$('p,footer', line).map(el => { range.selectNodeContents(el); return Math.max(...[...range.getClientRects()].map(q => q.width)); }));
    if (line.matches('.says')) line.style.width = `${Math.ceil(wide/(line.getBoundingClientRect().width/line.offsetWidth || 1))+2+parseFloat(box.paddingLeft)*2}px`;
  }
  stage.style.setProperty('--mouth', `${founders.oy+founders[shape].mouth*founders.h}px`);
  wake();
}

// ---- only the scenes near the reader exist; the rest give their memory back
const art = name => `url(art/${name}.webp)`;
function ready(s) {
  if (s.ready) return;
  s.ready = true;
  for (const l of s.layers) l.el.style.backgroundImage = art(`${l.art}-${shape}`);
  if (s === campus) drift.forEach(c => { c.el.style.backgroundImage = art(`cloud-${c.i}`); });
  if (s === desk) beams.forEach((el, i) => { el.style.backgroundImage = art(`ripple-${i}`); });
  for (const p of s.people) for (const i of $$('i', p.el)) i.style.backgroundImage = art(`${p.name}-${{ body: 'body', arm: 'arm', head: 'head', talk: 'head-talk', blink: 'head-blink' }[i.className]}`);
}
function park(s) {
  if (!s.ready) return;
  s.ready = false;
  for (const l of s.layers) l.el.style.backgroundImage = '';
  if (s === campus) drift.forEach(c => { c.el.style.backgroundImage = ''; });
  if (s === desk) { beams.forEach(el => { el.style.backgroundImage = ''; }); if (pool) { pool.release(); pool = null; const fresh = glass.cloneNode(); glass.replaceWith(fresh); glass = fresh; } }
  for (const p of s.people) for (const i of $$('i', p.el)) i.style.backgroundImage = '';
}

// ---- the camera: near things grow faster than far ones
function look(s, z, depth) {
  const q = z**depth, k = clamp((1-1/z)*1.35);
  const px = lerp(s.ox+s.ax, W/2, k), py = lerp(s.oy+s.ay, H*.5, k), sway = calm.matches ? 0 : depth*13-4;
  return { x: clamp(px-s.ax*q-mouse.x*sway, W-s.w*q, 0), y: clamp(py-s.ay*q-mouse.y*sway*.4, H-s.h*q, 0), q };
}
const move = (el, { x, y, q }) => { el.style.transform = `translate3d(${x}px,${y}px,0) scale(${q})`; };

// The streetcar keeps to its rails: near things are 1/depth larger.
const rail = { wide: { base: 83.24, a: [-6,.3827,.9498], b: [30,.2859,.9055] }, tall: { base: 99.24, a: [-6,.2946,.8061], b: [30,.1063,.7847] } };
function streetcar(t) {
  // Each painting has its own camera, so its rails are worked out from two measured points.
  const r = rail[shape], d = u => r.base+.857*u, [ta, xa, ya] = r.a, [tb, xb, yb] = r.b;
  const ia = 1/d(ta), ib = 1/d(tb), i = 1/d(t), m = (i-ib)/(ia-ib);
  return { x: lerp(xb, xa, m), y: lerp(yb, ya, m), k: i/ia, x0: xa, y0: ya };
}
let born = 0;
function paintOffice(s, t, now) {
  const u = over(t, 0, s.to), z = calm.matches ? 1 : Math.exp(Math.log(s.zoom)*u**1.75);
  const arrive = calm.matches ? 1 : settle((now-born)/5200);
  for (const l of s.layers) {
    const v = look(s, z, l.depth);
    if (l.el.classList.contains('tram')) {
      const c = streetcar(lerp(62, -4, arrive)-u*26), x = v.x+(c.x-c.x0*c.k)*s.w*v.q, y = v.y+(c.y-c.y0*c.k)*s.h*v.q;
      l.el.style.transform = `translate3d(${x}px,${y}px,0) scale(${v.q*c.k})`;
    } else move(l.el, v);
  }
  const gone = smooth(over(u, .1, .5));
  title.style.opacity = 1-gone;
  title.style.transform = calm.matches ? 'none' : `translate3d(${-mouse.x*5}px,${-u*H*.2-mouse.y*3}px,0) scale(${1+u*.35})`;
  sub.style.opacity = dusk.style.opacity = 1-smooth(over(u, .04, .26));
  return arrive < 1;
}

// ---- one short line at a time, over the painting
function tell(s, t) {
  s.words.forEach((el, i) => {
    const [a, b] = s.lines[i], come = settle(over(t, a, a+.2)), gone = smooth(over(t, b, b+.12)), show = come*(1-gone);
    el.style.opacity = show;
    el.style.visibility = show > .004 ? 'visible' : 'hidden';
    el.style.transform = calm.matches ? 'none' : `translate3d(0,${(1-come)*24-gone*12}px,0)`;
  });
}

// ---- Brown: through the gates and up the path, under slow clouds and falling leaves
const drift = $$('.clouds i', campus.el).map((el, i) => ({ el, i, y: [.1,.26,.02][i], size: [.62,.44,.5][i], pace: [.0042,.0065,.0034][i], at: [.12,.62,.88][i] }));
const fall = Array.from({ length: 22 }, (_, i) => {
  const el = document.createElement('i'), q = n => { const v = Math.sin(i*127.1+n*311.7)*43758.5; return v-Math.floor(v); };
  el.style.setProperty('--s', 9+q(1)*15); el.style.background = ['#e59a4a','#c9683f','#f0bb62','#a9503c'][i%4];
  $('.leaves', campus.el).append(el);
  return { el, x: q(2), at: q(3), pace: .055+q(4)*.05, sway: 14+q(5)*40, spin: q(6)*6.3 };
});
function paintCampus(s, t, now) {
  const [open, end] = [fogs[1].part, s.to], u = over(t, open, end), z = calm.matches ? 1 : Math.exp(Math.log(s.zoom)*u**1.9), time = calm.matches ? 0 : now/1000;
  for (const l of s.layers) {
    const v = look(s, z, l.depth);
    move(l.el, v);
    if (l.depth > 2) l.el.style.visibility = v.q > 9 ? 'hidden' : '';
  }
  for (const c of drift) {
    const w = s.w*c.size*(shape === 'tall' ? 1.7 : 1), x = ((c.at+time*c.pace)%1)*(W+w)-w;
    c.el.style.width = `${w}px`; c.el.style.height = `${w*420/1300}px`;
    c.el.style.transform = `translate3d(${x-mouse.x*6*(c.i+1)}px,${s.oy+c.y*s.h-u*H*(.1+.05*c.i)}px,0)`;
  }
  for (const f of fall) {
    const p = (f.at+time*f.pace)%1, wind = Math.sin(time*.9+f.spin)*f.sway;
    f.el.style.transform = `translate3d(${((f.x+p*.22)%1)*(W+60)-30+wind}px,${p*(H+80)-40}px,0) rotate(${f.spin+time*1.4+wind*.03}rad) rotateY(${time*2.1+f.spin*3}rad)`;
    f.el.style.opacity = calm.matches ? 0 : Math.min(1, p*8, (1-p)*8);
  }
  tell(s, t);
  return true;
}

// ---- the desk: a live pool on the screen, and its light on the wall
let pool = null, nextDrop = 0;
let glass = $('.water', desk.el);
const beams = $$('.ripples i', desk.el);
function paintDesk(s, t, now) {
  const u = over(t, fogs[2].part, s.lines.at(-1)[1]+.3), z = calm.matches ? 1 : lerp(1.1, s.zoom, smooth(u)), p = s[shape], v = look(s, z, 1);
  for (const l of s.layers) move(l.el, look(s, z, l.depth));
  const [a, b, c, d] = p.screen;
  glass.style.transform = `translate3d(${v.x+a*s.w*v.q}px,${v.y+b*s.h*v.q}px,0) scale(${v.q})`;
  const g = p.glow[2]*s.w, time = calm.matches ? 0 : now/1000;
  beams.forEach((el, i) => {
    const m = i ? -1 : 1;
    el.style.width = el.style.height = `${g}px`;
    el.style.transform = `translate3d(${v.x+(p.glow[0]*s.w-g/2)*v.q+Math.sin(time*.43+i*2)*g*.022}px,${v.y+(p.glow[1]*s.h-g/2)*v.q+Math.cos(time*.37+i)*g*.02}px,0) scale(${v.q*(1+Math.sin(time*.5+i*1.7)*.03)}) rotate(${m*(4+Math.sin(time*.21)*3)}deg)`;
    el.style.opacity = .5+Math.sin(time*.8+i*Math.PI)*.22;
  });
  pool ||= water(glass);
  if (pool) {
    if (!calm.matches && now > nextDrop) { pool.drop(.18+Math.abs(Math.sin(now*.7))*.64, .2+Math.abs(Math.cos(now*.43))*.6, .8, now); nextDrop = now+1500+Math.abs(Math.sin(now))*1100; }
    pool.draw(calm.matches ? 4000 : now);
  }
  tell(s, t);
  return true;
}
desk.el.addEventListener('pointermove', e => {
  if (!pool || calm.matches) return;
  const r = glass.getBoundingClientRect(), x = (e.clientX-r.left)/r.width, y = (e.clientY-r.top)/r.height, now = performance.now();
  if (x > 0 && x < 1 && y > 0 && y < 1 && now > (pool.touched || 0)+90) { pool.touched = now; pool.drop(x, y, .55, now); }
});
const paints = { office: paintOffice, founders: paintFounders, campus: paintCampus, desk: paintDesk };

let blinkAt = { dylan: 2600, evan: 3900 };
function paintFounders(s, t, now) {
  const open = settle(over(t, fogs[0].part, fogs[0].clear+.25)), on = over(t, TALK, DONE), z = calm.matches ? 1 : lerp(1.22, 1.0, open)+.07*on;
  for (const l of s.layers) move(l.el, look(s, z, l.depth));
  const at = (t-TALK)/LINE, now_ = Math.floor(at);
  lines.forEach((line, i) => {
    const come = settle(over(at, i+.02, i+.26)), gone = i === lines.length-1 ? smooth(over(at, i+1.02, i+1.25)) : smooth(over(at, i+.88, i+1)), show = come*(1-gone);
    line.style.opacity = show;
    line.style.visibility = show > .004 ? 'visible' : 'hidden';
    line.style.transform = calm.matches ? 'none' : `translate3d(0,${(1-come)*26-gone*14}px,0) scale(${lerp(.9, 1, come)})`;
  });
  const line = lines[now_], speaker = line?.classList.contains('dylan') ? 'dylan' : line?.classList.contains('evan') ? 'evan' : '';
  if (speaker !== s.speaker || now_ !== s.line) { s.speaker = speaker; s.line = now_; s.since = now; }
  const v = look(s, z, 1.02), p = s[shape].people, spoken = (now-s.since)/1000;
  for (const one of s.people) {
    const [x, y, k] = p[one.name], flip = one.name === 'evan' ? -1 : 1, w = 1000*k*s.k;
    const breathe = calm.matches ? 0 : Math.sin(now/1500+(flip > 0 ? 0 : 2))*1.6*s.k*2;
    one.el.style.transform = `translate3d(${v.x+x*s.k*v.q+(flip < 0 ? w*v.q : 0)}px,${v.y+(y*s.k+breathe*(one.face ? 1 : .25))*v.q}px,0) scale(${v.q*flip},${v.q})`;
    if (!one.face) continue;
    const talks = one.name === speaker && !calm.matches && spoken > .12 && spoken < Math.min(3.2, line.textContent.length*.034);
    // Lips follow a loose rhythm of syllables, not a steady beat.
    const lips = talks && Math.sin(spoken*21)+Math.sin(spoken*13.3+1)*.8 > -.15;
    const next = blinkAt[one.name], shut = !calm.matches && now > next && now < next+130;
    if (now > next+130) blinkAt[one.name] = now+2300+Math.abs(Math.sin(now))*3200;
    $('.talk', one.face).style.opacity = +(lips && !shut); $('.blink', one.face).style.opacity = +shut; $('.head', one.face).style.opacity = +!(lips || shut);
    const nod = calm.matches ? 0 : talks ? Math.sin(spoken*5.2)*1.1-1 : Math.sin(now/2100+flip)*.6+(speaker && speaker !== one.name ? .9 : 0);
    one.tilt = lerp(one.tilt ?? 0, nod, .12);
    one.face.style.transform = `rotate(${one.tilt}deg)`;
  }
  real.style.opacity = smooth(over(t, TALK-.05, TALK+.2))*(1-smooth(over(t, DONE, DONE+.2)));
  real.style.visibility = +real.style.opacity ? 'visible' : 'hidden';
  return t > fogs[0].part && t < fogs[1].full;
}

// ---- one frame
let spot = -1, speed = 0, task = 0, before = 0, leaping = false;
const links = $$('#places a');
let chapter = -1;
function wake() { if (!task) task = requestAnimationFrame(tick); }
function tick(now) {
  task = 0;
  born ||= now;
  const dt = Math.min(.05, (now-before)/1000 || .016);
  before = now;
  const goal = clamp(scrollY/H, 0, END);
  if (calm.matches || leaping || spot < 0) { spot = goal; speed = 0; leaping = false; }
  else {
    // A critically damped spring: it follows the scroll without overshooting.
    const w = 12, n = Math.ceil(dt/.008), h = dt/n;
    for (let i = 0; i < n; i++) { speed += (w*w*(goal-spot)-2*w*speed)*h; spot += speed*h; }
    if (Math.abs(goal-spot) < .0002 && Math.abs(speed) < .002) { spot = goal; speed = 0; }
  }
  const f = 1-Math.exp(-dt*5);
  mouse.x += (mouse.toX-mouse.x)*f; mouse.y += (mouse.toY-mouse.y)*f;
  let alive = false;
  for (const s of scenes) {
    if (spot > s.from-1.3 && spot < s.to+.6) ready(s); else park(s);
    // The scenes change places behind the fog.
    const i = scenes.indexOf(s), on = spot >= (i ? swap[i-1] : -1) && spot < (swap[i] ?? 99);
    s.el.classList.toggle('on', on);
    if (on) alive = paints[s.id](s, spot, now) || alive;
  }
  weather(spot);
  hint.classList.toggle('off', spot > .05);
  const here = spot < 1.6 ? 0 : spot < fogs[1].full ? 1 : 2;
  if (here !== chapter) {
    chapter = here;
    links.forEach((a, i) => here === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    const bar = $('#places'), a = links[here];
    bar.scrollTo({ left: a.offsetLeft-(bar.clientWidth-a.offsetWidth)/2, behavior: calm.matches ? 'auto' : 'smooth' });
  }
  if (spot !== goal || alive && !calm.matches || Math.abs(mouse.x-mouse.toX)+Math.abs(mouse.y-mouse.toY) > .002) wake();
}

// ---- input
document.fonts.ready.then(measure);
addEventListener('scroll', wake, { passive: true });
addEventListener('pointermove', e => {
  if (calm.matches || e.pointerType !== 'mouse') return;
  mouse.toX = e.clientX/W*2-1; mouse.toY = e.clientY/H*2-1; wake();
}, { passive: true });
document.documentElement.addEventListener('pointerleave', () => { mouse.toX = mouse.toY = 0; wake(); });
new ResizeObserver(measure).observe(stage);
calm.addEventListener('change', wake);
function visit() {
  const s = scenes.find(s => s.id === location.hash.slice(1));
  if (!s) return;
  leaping = true;
  scrollTo({ top: Math.ceil(s.home*H), behavior: 'instant' });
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
window.story = { END, scenes: scenes.map(s => ({ id: s.id, start: s.from, full: s.home, go: s.to, end: s.to })) };
