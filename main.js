import { plans } from './plan.js';
import { flight, along } from './flight.js';
import { navigation } from './nav.js';
import { water } from './water.js';
import { rain, confetti } from './weather.js';

// Scrolling is the clock. Every frame is worked out from one number, the
// position in screens, so the story runs the same way forwards and backwards.
const $ = (s, root = document) => root.querySelector(s), $$ = (s, root = document) => [...root.querySelectorAll(s)];
const stage = $('#stage'), ride = $('#ride'), title = $('#title'), sub = $('#sub'), dusk = $('#dusk'), fog = $('#fog'), hint = $('#hint'), foot = $('.foot'), last = $('.card[data-for="end"]');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const clamp = (t, a = 0, b = 1) => Math.max(a, Math.min(b, t));
const lerp = (a, b, t) => a+(b-a)*t;
const smooth = t => { t = clamp(t); return t*t*(3-2*t); };
const settle = t => 1-(1-clamp(t))**3;
const over = (t, a, b) => clamp((t-a)/(b-a));

// A local copy may add scenes of its own.
const { extra } = document.documentElement.dataset;
if (extra) (await import(new URL(extra, document.baseURI))).default(stage, plans);

// ---- pictures
// Each painting is one finished texture in its own size. As a CSS background the
// browser would cut it into tiles for a 4K screen and drop some while scrolling.
async function hang(el, url) {
  takeDown(el);
  const mine = el.hanging = {};
  let answer;
  for (let tries = 0; !answer; tries++) {
    try { answer = await fetch(url); }
    catch (e) { if (tries === 3) throw e; await new Promise(r => setTimeout(r, 300*2**tries)); }
  }
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  const bitmap = await createImageBitmap(await answer.blob());
  if (el.hanging !== mine) return bitmap.close();
  const canvas = document.createElement('canvas');
  canvas.width = bitmap.width; canvas.height = bitmap.height;
  canvas.getContext('bitmaprenderer').transferFromImageBitmap(bitmap);
  el.prepend(canvas);
  el.canvas = canvas;
}
function takeDown(el) {
  el.hanging = null;
  if (!el.canvas) return;
  el.canvas.width = el.canvas.height = 0;
  el.canvas.remove(); el.canvas = null;
}

// ---- the timeline, in screens of scrolling
const card = id => $(`.card[data-for="${id}"]`);
const scenes = [], fogs = [];
let clock = 0;
for (const [id, plan] of Object.entries(plans)) {
  const el = $(`[data-id="${id}"]`), before = fogs.at(-1);
  if (before) {
    // Between chapters the fog holds for a title; inside one it only passes.
    before.card = plan.card ? card(id) : null;
    before.part = before.full+(plan.card ? .62 : .06);
    before.clear = before.part+.65;
    clock = before.part;
  }
  const close = clock+plan.length, open = before?.part ?? 0;
  fogs.push({ close, full: close+.62 });
  scenes.push({ id, ...plan, el, ready: false, open, close, to: close+.62,
    home: before ? before.clear-.05 : 0,
    layers: $$('.layer', el).map(el => ({ el, art: el.dataset.art, depth: +el.dataset.depth })), notes: $$('.note', el) });
}
Object.assign(fogs.at(-1), { card: card('end'), part: 1e3, clear: 1e3+1 });
const END = fogs.at(-1).full+.5;
// Two scenes change places in the thick of the fog between them.
const swap = fogs.slice(0, -1).map(f => (f.full+f.part)/2);
const scene = Object.fromEntries(scenes.map(s => [s.id, s]));
for (const s of scenes) {
  const first = s.open+.5+(plans[s.id].quiet ?? 0), slot = (s.close+.22-first)/s.notes.length;
  s.notes.forEach((el, i) => Object.assign(el, { from: first+i*slot, until: first+(i+1)*slot-.1 }));
}

// ---- fog: a few banks that roll in from both sides, meet, and part again
const BANKS = [[-.12,-.06,-1],[.42,-.14,1],[.1,.2,-1],[.55,.26,1],[-.2,.48,-1],[.3,.56,1],[.6,.62,1],[.02,.74,-1]];
const banks = BANKS.map(([x, y, side], i) => {
  const el = document.createElement('i');
  hang(el, `art/fog-${i%3}.webp`);
  fog.append(el);
  return { el, x, y, side, lag: (i*37%11)/11*.16 };
});
// Fast scrolling would make bright fog and dark scenes flash in turn. So the fog
// takes its time, stays shut until the reader slows down, and opens only on a
// painting that is ready to be seen.
let mist = 0, shown = 0, ripe = 0;
function phaseAt(t) {
  const f = fogs.find(f => t > f.close && t < f.clear);
  return !f ? 0 : t < f.part ? over(t, f.close, f.full) : 1+over(t, f.part, f.clear);
}
function gather(t, dt, now, atOnce) {
  const due = swap.filter(q => t >= q).length;
  if (atOnce) { shown = due; mist = phaseAt(t); return false; }
  let want = phaseAt(t);
  const fast = Math.abs(speed) > 4, shut = mist > .75 && mist < 1.25;
  if (due !== shown || shut && (fast || now < ripe || scenes[shown].waiting)) want = 1;
  else if (!want && mist >= 1) want = 2;
  if (mist === 0 && want > 1) mist = 2;
  else if (mist === 2 && want < 1) mist = 0;
  const most = 2.6*dt;
  mist += clamp(want-mist, -most, most);
  if (due !== shown && Math.abs(mist-1) < .001) { shown = due; ripe = now+160; }
  if (mist === 2) mist = 0;
  return mist !== want && !(want === 2 && mist === 0) || want === 1 && phaseAt(t) !== 1;
}
function weather(t) {
  const phase = mist, cover = smooth(over(Math.min(phase, 2-phase), .7, 1));
  for (const f of fogs) {
    if (!f.card) continue;
    const show = smooth(over(t, f.full-.2, f.full+.05))*(1-smooth(over(t, f.part-.02, f.part+.22)))*(calm.matches ? 1 : cover);
    f.card.style.opacity = show;
    f.card.style.visibility = show > .004 ? 'visible' : 'hidden';
    f.card.style.transform = calm.matches ? 'none' : `translate3d(0,${(1-settle(over(t, f.full-.2, f.full+.15)))*40-smooth(over(t, f.part-.02, f.part+.3))*50}px,0)`;
  }
  foot.style.opacity = last.style.opacity; foot.style.visibility = last.style.visibility;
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
const traveller = flight($('#flight'));
const shower = rain($('.rain')), party = confetti($('.confetti'));
const bubble = $('.ring');
function measure() {
  W = stage.clientWidth; H = stage.clientHeight;
  const next = W/H < .8 ? 'tall' : 'wide';
  if (next !== shape) { shape = next; scenes.forEach(park); }
  stage.className = shape;
  ride.style.height = `${Math.ceil(H*(END+1))}px`;
  fog.style.setProperty('--w', `${Math.max(W*.85, H*.95)}px`);
  for (const s of scenes) {
    const p = s[shape], [w, h] = p.size, k = Math.max(W/w, H/h)*1.03;
    s.w = w*k; s.h = h*k;
    s.ax = p.aim[0]*s.w; s.ay = p.aim[1]*s.h;
    s.ox = clamp(W/2-s.ax, W-s.w, 0); s.oy = (H-s.h)*(W/H > 1.95 ? p.low ?? p.anchor : p.anchor);
    for (const l of s.layers) { l.el.style.width = `${s.w}px`; l.el.style.height = `${s.h}px`; }
  }
  const { desk, office } = scene;
  const [sa, sb, sc, sd] = desk[shape].screen, sharp = Math.min(devicePixelRatio, 2)*desk.zoom[1];
  glass.style.width = `${(sc-sa)*desk.w}px`; glass.style.height = `${(sd-sb)*desk.h}px`;
  glass.width = Math.min(1200, (sc-sa)*desk.w*sharp); glass.height = glass.width*(sd-sb)*desk.h/((sc-sa)*desk.w);
  shower.size(W, H); party.size(W, H);
  // The title fills the sky above the roof, whatever the screen.
  const roof = office.oy+office[shape].roof*office.h, top = Math.max(H*.045, 22), rows = shape === 'tall' ? 3 : 1;
  title.style.setProperty('--size', `${Math.min(shape === 'tall' ? W*.27 : W*.112, (roof-top)/(rows*.95))}px`);
  title.style.paddingTop = `${top}px`;
  route();
  wake();
}

/** The cursor's way through the whole story, in pixels of this screen. */
function route() {
  const keys = [], friends = [], spread = [];
  scenes.forEach((s, i) => {
    const time = u => lerp(s.open, s.close, u), way = s.fly[shape] || s.fly.wide;
    for (const [u, x, y, k] of way) keys.push([time(u), x*W, y*H, k]);
    for (const [u, n] of s.friends || [[0, 0]]) friends.push([time(u), n]);
    for (const [u, n] of s.spread || [[0, 0]]) spread.push([time(u), n]);
    const f = fogs[i];
    if (!f.card || f.part > 900) return;
    // Most of them stay behind while a title is on.
    const now = friends.at(-1)[1], next = scenes[i+1].friends?.[0][1] ?? 0;
    friends.push([f.close+.2, now], [f.full-.15, Math.min(now, 3)], [f.part+.1, Math.min(next, 3)]);
    const side = i%2 ? .84 : .16;
    keys.push([f.full-.1, side*W, .32*H, 1], [f.full+.3, .5*W, .17*H, 1.1], [f.part+.1, (1-side)*W, .3*H, 1]);
  });
  // The last cursor settles just above the closing words.
  const close = fogs.at(-1).close;
  keys.push([close+.45, .2*W, .3*H, 1], [close+.8, .5*W, .24*H, 1.5], [END+.4, .54*W, .235*H, 1.6]);
  friends.push([close, scenes.at(-1).friends?.at(-1)[1] ?? 0], [close+.6, 0]); spread.push([close, 0]);
  keys.sort((a, b) => a[0]-b[0]);
  traveller.plot(keys, W, H, friends, spread);
}

// ---- only the scenes near the reader exist; the rest give their memory back
const CLOUDS = { founders: 'cloud', wall: 'heap', campus: 'cloud', street: 'heap', bay: 'heap', honours: 'cloud', deal: 'cloud', city: 'cloud' };
function ready(s) {
  if (s.ready) return;
  s.ready = s.waiting = true;
  const art = name => `art/${name}.webp`, mine = s.token = {};
  const hung = s.layers.map(l => hang(l.el, l.art.includes('/') ? `${l.art}-${shape}.webp` : art(l.art.endsWith('-wide') ? l.art : `${l.art}-${shape}`)));
  s.drift?.forEach((c, i) => hung.push(hang(c.el, art(`${CLOUDS[s.id]}-${i}`))));
  if (s.id === 'desk') beams.forEach((el, i) => hung.push(hang(el, art(`ripple-${i}`))));
  const done = () => { if (s.token === mine) { s.waiting = false; wake(); } };
  Promise.allSettled(hung).then(done);
  setTimeout(done, 6000);
}
function park(s) {
  if (!s.ready) return;
  s.ready = s.waiting = false; s.token = null;
  for (const l of s.layers) takeDown(l.el);
  s.drift?.forEach(c => takeDown(c.el));
  if (s.id !== 'desk') return;
  beams.forEach(takeDown);
  if (pool) { pool.release(); pool = null; const fresh = glass.cloneNode(); glass.replaceWith(fresh); glass = fresh; }
}

// ---- the camera: near things grow and pass faster than far ones
function camera(s, u) {
  if (s.path) {
    const p = s.path[shape], pick = n => along(p.map(k => [k[0], k[n]]), u);
    return { z: calm.matches ? 1.1 : pick(3), x: pick(1)*s.w, y: pick(2)*s.h };
  }
  const [a, b, late] = s[shape].zoom || s.zoom;
  return { z: calm.matches ? 1 : Math.exp(lerp(Math.log(a), Math.log(b), u**late)) };
}
function look(s, c, depth) {
  const q = c.z**depth, sway = calm.matches ? 0 : depth*13-4;
  let px, py, ax = s.ax, ay = s.ay;
  if (c.x === undefined) {
    const k = clamp((1-1/c.z)*1.35);
    px = lerp(s.ox+s.ax, W/2, k); py = lerp(s.oy+s.ay, H*.5, k);
  } else {
    px = W/2-(c.x-s.w/2)*(depth-1)*.35; py = H*.45; ax = c.x; ay = c.y;
  }
  return { x: clamp(px-ax*q-mouse.x*sway, W-s.w*q, 0), y: clamp(py-ay*q-mouse.y*sway*.4, H-s.h*q, 0), q };
}
const move = (el, { x, y, q }, dx = 0, dy = 0) => { el.style.transform = `translate3d(${x+dx*q}px,${y+dy*q}px,0) scale(${q})`; };

// ---- clouds that drift on their own
for (const id of Object.keys(CLOUDS)) {
  const s = scene[id];
  s.drift = $$('.clouds i', s.el).map((el, i) => ({ el, y: [.1, .26, .02][i], size: [.62, .44, .5][i], pace: [.0042, .0065, .0034][i], at: [.12, .62, .88][i] }));
}
function clouds(s, u, time, lift = .1) {
  s.drift.forEach((c, i) => {
    const w = s.w*c.size*(shape === 'tall' && s.art !== 'wide' ? 1.7 : 1), x = ((c.at+time*c.pace+u*.05*(i+1))%1)*(W+w)-w;
    c.el.style.width = `${w}px`; c.el.style.height = `${w*(CLOUDS[s.id] === 'heap' ? 620 : 420)/1300}px`;
    c.el.style.transform = `translate3d(${x-mouse.x*6*(i+1)}px,${s.oy*.5+c.y*Math.min(s.h, H)-u*H*(lift+.05*i)}px,0)`;
  });
}

// ---- what moves in each scene, beyond its camera
// The streetcar keeps to its rails: near things are 1/depth larger.
const rail = { wide: { base: 83.24, a: [-6,.3827,.9498], b: [30,.2859,.9055] }, tall: { base: 99.24, a: [-6,.2946,.8061], b: [30,.1063,.7847] } };
function streetcar(t) {
  // Each painting has its own camera, so its rails are worked out from two measured points.
  const r = rail[shape], d = u => r.base+.857*u, [ta, xa, ya] = r.a, [tb, xb, yb] = r.b;
  const ia = 1/d(ta), ib = 1/d(tb), i = 1/d(t), m = (i-ib)/(ia-ib);
  return { x: lerp(xb, xa, m), y: lerp(yb, ya, m), k: i/ia, x0: xa, y0: ya };
}
let born = 0, arrive = 0;
const tram = $('.tram'), cab = $('.cab'), walkers = $('.walk'), gong = $('.gong'), piece = $('.piece');
const nights = $$('.night', scene.street.el), sun = $('.sun'), moon = $('.moon');
const tags = $$('.tags b');
const fall = Array.from({ length: 22 }, (_, i) => {
  const el = document.createElement('i'), q = n => { const v = Math.sin(i*127.1+n*311.7)*43758.5; return v-Math.floor(v); };
  el.style.setProperty('--s', 9+q(1)*15); el.style.background = ['#e59a4a','#c9683f','#f0bb62','#a9503c'][i%4];
  $('.leaves').append(el);
  return { el, x: q(2), at: q(3), pace: .055+q(4)*.05, sway: 14+q(5)*40, spin: q(6)*6.3 };
});
let pool = null, nextDrop = 0, glass = $('.water'), struck = -Infinity, rung = false;
const beams = $$('.ripples i');
const lights = $$('.beams i');
// One slow sunset. More than one would flash when somebody scrolls fast.
const DAYS = [[0, 0], [.24, 0], [.62, .5], [1, .5]];
function ring(now) { struck = now; party.throw(now); }

const life = {
  office(s, u, now, c) {
    arrive = calm.matches ? 1 : settle((now-born)/5200);
    const v = look(s, c, 1), r = streetcar(lerp(62, -4, arrive)-u*26);
    tram.style.transform = `translate3d(${v.x+(r.x-r.x0*r.k)*s.w*v.q}px,${v.y+(r.y-r.y0*r.k)*s.h*v.q}px,0) scale(${v.q*r.k})`;
    title.style.opacity = 1-smooth(over(u, .1, .5));
    title.style.transform = calm.matches ? 'none' : `translate3d(${-mouse.x*5}px,${-u*H*.2-mouse.y*3}px,0) scale(${1+u*.35})`;
    sub.style.opacity = dusk.style.opacity = 1-smooth(over(u, .04, .26));
  },
  founders(s, u, now, c, time) {
    clouds(s, u, time, .04);
    const v = look(s, c, 1.02), seat = s[shape].heads || (shape === 'tall' ? [[.335, .435], [.645, .425]] : [[.392, .405], [.588, .395]]);
    tags.forEach((el, i) => {
      const bob = calm.matches ? 0 : Math.sin(now/900+i*2.2)*4;
      el.style.transform = `translate3d(${v.x+seat[i][0]*s.w*v.q}px,${Math.max(12, v.y+seat[i][1]*s.h*v.q+bob)}px,0)`;
    });
  },
  campus(s, u, now, c, time) {
    for (const l of s.layers) if (l.depth > 2) l.el.style.visibility = c.z**l.depth > 9 ? 'hidden' : '';
    clouds(s, u, time);
    for (const f of fall) {
      const p = (f.at+time*f.pace)%1, wind = Math.sin(time*.9+f.spin)*f.sway;
      f.el.style.transform = `translate3d(${((f.x+p*.22)%1)*(W+60)-30+wind}px,${p*(H+80)-40}px,0) rotate(${f.spin+time*1.4+wind*.03}rad) rotateY(${time*2.1+f.spin*3}rad)`;
      f.el.style.opacity = calm.matches ? 0 : Math.min(1, p*8, (1-p)*8);
    }
  },
  desk(s, u, now, c, time) {
    const p = s[shape], v = look(s, c, 1), [a, b] = p.screen, g = p.glow[2]*s.w;
    glass.style.transform = `translate3d(${v.x+a*s.w*v.q}px,${v.y+b*s.h*v.q}px,0) scale(${v.q})`;
    beams.forEach((el, i) => {
      el.style.width = el.style.height = `${g}px`;
      el.style.transform = `translate3d(${v.x+(p.glow[0]*s.w-g/2)*v.q+Math.sin(time*.43+i*2)*g*.022}px,${v.y+(p.glow[1]*s.h-g/2)*v.q+Math.cos(time*.37+i)*g*.02}px,0) scale(${v.q*(1+Math.sin(time*.5+i*1.7)*.03)}) rotate(${(i ? -1 : 1)*(4+Math.sin(time*.21)*3)}deg)`;
      el.style.opacity = .5+Math.sin(time*.8+i*Math.PI)*.22;
    });
    pool ||= water(glass);
    if (!pool) return;
    if (!calm.matches && now > nextDrop) { pool.drop(.18+Math.abs(Math.sin(now*.7))*.64, .2+Math.abs(Math.cos(now*.43))*.6, .8, now); nextDrop = now+1500+Math.abs(Math.sin(now))*1100; }
    pool.draw(calm.matches ? 4000 : now);
  },
  street(s, u, now, c, time) {
    // The day turns into a night that stays.
    const days = along(DAYS, u), dark = .5-.5*Math.cos(days*2*Math.PI);
    for (const el of nights) { el.style.opacity = dark; el.style.visibility = dark > .004 ? '' : 'hidden'; }
    clouds(s, u, time);
    for (const x of s.drift) x.el.style.opacity = 1-dark*.86;
    const size = Math.min(W, H)*.13;
    for (const [el, shift] of [[sun, .25], [moon, -.25]]) {
      const q = ((days+shift)%1+1)%1*2;    // 0 to 1 is above the roofs
      el.style.visibility = q < 1 ? 'visible' : 'hidden';
      el.style.width = el.style.height = `${size}px`;
      el.style.transform = `translate3d(${lerp(-.1, .99, q)*W-size/2}px,${H*(.36-.33*Math.sin(q*Math.PI))}px,0)`;
    }
  },
  bay(s, u, now, c, time) { clouds(s, u, time, .04); },
  hall(s, u, now, c) { move(walkers, look(s, c, 1.5), (.5-u)*s.w*.09, Math.abs(Math.sin(u*34))*-s.h*.0022); },
  stage(s, u, now, c, time) {
    lights.forEach((el, i) => { el.style.transform = `rotate(${[24, 0, -24][i]+Math.sin(time*.35+i*2.1)*9}deg)`; el.style.opacity = .32+Math.sin(time*.6+i)*.12; });
  },
  honours(s, u, now, c, time) { clouds(s, u, time, .02); },
  deal(s, u, now, c, time) {
    // The last piece comes down, stops short, and is taken away again.
    const near = smooth(over(u, .12, .46))*.74-smooth(over(u, .64, .95))*1.5, v = look(s, c, 1);
    move(piece, v, Math.sin(time*.8)*s.w*.0035+Math.sin(u*18)*s.w*.004, s.drop[shape]*s.h*near);
    clouds(s, u, time);
    shower.draw(calm.matches ? 0 : now);
  },
  wall(s, u, now, c, time) { clouds(s, u, time); move(cab, look(s, c, 1.12), lerp(.7, -1.75, u)*s.w); },
  bell(s, u, now, c) {
    const v = look(s, c, 1), [px, py] = shape === 'tall' ? [.5, .505] : [.5, .4576], hit = u > .494;
    if (hit && !rung) ring(now);
    rung = hit;
    const t = (now-struck)/1000, a = calm.matches || t > 9 ? 0 : 15*Math.exp(-t*.5)*Math.sin(t*5.2);
    gong.style.transformOrigin = '0 0';
    gong.style.transform = `translate3d(${v.x+px*s.w*v.q}px,${v.y+py*s.h*v.q}px,0) rotate(${a}deg) scale(${v.q}) translate3d(${-px*s.w}px,${-py*s.h}px,0)`;
    const size = (shape === 'tall' ? .27 : .17)*s.w*v.q;
    bubble.style.width = bubble.style.height = `${size}px`;
    bubble.style.transform = `translate3d(${v.x+px*s.w*v.q-size/2}px,${v.y+py*s.h*v.q}px,0)`;
    if (calm.matches) party.draw(Infinity); else party.draw(now);
  },
  city(s, u, now, c, time) { clouds(s, u, time, .03); },
};
scene.desk.el.addEventListener('pointermove', e => {
  if (!pool || calm.matches) return;
  const r = glass.getBoundingClientRect(), x = (e.clientX-r.left)/r.width, y = (e.clientY-r.top)/r.height, now = performance.now();
  if (x > 0 && x < 1 && y > 0 && y < 1 && now > (pool.touched || 0)+90) { pool.touched = now; pool.drop(x, y, .55, now); }
});
bubble.addEventListener('click', () => { ring(performance.now()); wake(); });

function paint(s, t, now) {
  const u = over(t, s.open, s.to), c = camera(s, u), time = calm.matches ? 0 : now/1000;
  for (const l of s.layers) if (l.el !== tram && l.el !== gong) move(l.el, look(s, c, l.depth));
  life[s.id]?.(s, u, now, c, time);
  // Words wait for a reader who has slowed down.
  for (const el of s.notes) el.classList.toggle('on', t >= el.from && t < el.until && (Math.abs(speed) < 4 || el.classList.contains('on')));
}

// ---- the dock
let spot = -1, speed = 0, task = 0, before = 0, leaping = false;
const go = y => { leaping = true; scrollTo({ top: Math.ceil(y*H), behavior: 'instant' }); wake(); };
const menu = navigation($('#nav'), stage, calm, {
  places: Object.fromEntries(scenes.map(s => [s.id, s.home+(s.home ? .3 : 0)])),
  leap: go,
  land() { wake(); },
});

// ---- one frame
function wake() { if (!task) task = requestAnimationFrame(tick); }
function tick(now) {
  task = 0;
  born ||= now;
  const dt = Math.min(.05, (now-before)/1000 || .016);
  before = now;
  const goal = clamp(scrollY/H, 0, END);
  const atOnce = calm.matches || leaping || spot < 0;
  if (atOnce) { spot = goal; speed = 0; leaping = false; }
  else {
    // A critically damped spring: it follows the scroll without overshooting.
    const w = 12, n = Math.ceil(dt/.008), h = dt/n;
    for (let i = 0; i < n; i++) { speed += (w*w*(goal-spot)-2*w*speed)*h; spot += speed*h; }
    if (Math.abs(goal-spot) < .0002 && Math.abs(speed) < .002) { spot = goal; speed = 0; }
  }
  const f = 1-Math.exp(-dt*5);
  mouse.x += (mouse.toX-mouse.x)*f; mouse.y += (mouse.toY-mouse.y)*f;
  const rolling = gather(spot, dt, now, atOnce);
  scenes.forEach((s, i) => {
    if (i === shown || spot > s.open-1.4 && spot < s.to+.5) ready(s); else park(s);
    const on = i === shown;
    s.el.classList.toggle('on', on);
    if (!on) return;
    if (stage.dataset.place !== s.id) { stage.dataset.place = s.id; menu(); }
    paint(s, spot, now);
  });
  weather(spot);
  const flying = traveller.draw(spot, now, calm.matches);
  hint.classList.toggle('off', spot > .05);
  if (rolling || spot !== goal || !calm.matches && (flying || arrive < 1) || Math.abs(mouse.x-mouse.toX)+Math.abs(mouse.y-mouse.toY) > .002) wake();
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
  const s = scene[location.hash.slice(1)];
  if (s) go(s.home+(s.home ? .3 : 0));
}
addEventListener('hashchange', visit);
measure();
visit();
window.story = { END, scenes: scenes.map(s => ({ id: s.id, start: s.open, full: s.home, go: s.close, end: s.to })) };
