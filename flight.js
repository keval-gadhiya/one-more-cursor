// The traveller. One paper cursor flies through the whole story, the way a
// train runs through a journey, and draws its path behind it. At some moments
// others join. Where it is depends only on the scroll position.
const COLOURS = 6, FLOCK = 30, TRAIL = 44;
const clamp = (t, a = 0, b = 1) => Math.max(a, Math.min(b, t));
const smooth = t => { t = clamp(t); return t*t*(3-2*t); };
const chance = (i, n) => { const v = Math.sin(i*127.1+n*311.7)*43758.5453; return v-Math.floor(v); };

/** Reads a list of [time, value] and eases between its entries. */
export function along(list, t) {
  if (t <= list[0][0]) return list[0][1];
  for (let i = 1; i < list.length; i++) {
    const [b, vb] = list[i], [a, va] = list[i-1];
    if (t < b) return va+(vb-va)*smooth((t-a)/(b-a));
  }
  return list.at(-1)[1];
}

export function flight(canvas) {
  const pen = canvas.getContext('2d'), sprites = [];
  const birds = Array.from({ length: FLOCK }, (_, i) => ({
    lag: .03+chance(i, 1)*.34, side: (chance(i, 2)-.5)*2, up: (chance(i, 3)-.5)*2, colour: 1+i%(COLOURS-1),
    size: .42+chance(i, 4)*.4, x: chance(i, 5), y: chance(i, 6), phase: chance(i, 7)*6.28, pace: .5+chance(i, 8)*.8,
  }));
  let W = 1, H = 1, unit = 1, keys = [], crowd = [[0, 0]], scatter = [[0, 0]], drawn = false;

  function load() {
    if (sprites.length) return;
    for (let i = 0; i < COLOURS; i++) { const im = new Image(); im.src = `art/cursor-${i}.webp`; sprites.push(im); }
  }
  /** keys: [time, x, y, size] in screen pixels, in order of time. */
  function plot(next, w, h, people, spread) {
    W = w; H = h; unit = Math.min(W, H*1.25)*.105+26; crowd = people; scatter = spread;
    keys = next.map(([t, x, y, k], i) => {
      const a = next[Math.max(0, i-1)], b = next[Math.min(next.length-1, i+1)], d = Math.max(1e-3, b[0]-a[0]);
      return { t, x, y, k, dx: (b[1]-a[1])/d, dy: (b[2]-a[2])/d };
    });
    const sharp = Math.min(devicePixelRatio, 2);
    canvas.width = Math.round(W*sharp); canvas.height = Math.round(H*sharp);
    canvas.style.width = `${W}px`; canvas.style.height = `${H}px`;
    pen.setTransform(sharp, 0, 0, sharp, 0, 0);
  }
  function at(t) {
    let i = 1;
    while (i < keys.length-1 && keys[i].t < t) i++;
    const a = keys[i-1], b = keys[i], d = b.t-a.t, u = clamp((t-a.t)/d), v = u*u, w = v*u;
    const h0 = 2*w-3*v+1, h1 = w-2*v+u, h2 = 3*v-2*w, h3 = w-v;
    const g0 = 6*v-6*u, g1 = 3*v-4*u+1, g3 = 3*v-2*u;
    return {
      x: h0*a.x+h1*d*a.dx+h2*b.x+h3*d*b.dx, y: h0*a.y+h1*d*a.dy+h2*b.y+h3*d*b.dy, k: a.k+(b.k-a.k)*smooth(u),
      vx: g0*(a.x-b.x)/d+g1*a.dx+g3*b.dx, vy: g0*(a.y-b.y)/d+g1*a.dy+g3*b.dy,
    };
  }
  function cursor(i, x, y, angle, size, alpha = 1, bank = 1) {
    const im = sprites[i];
    if (!im?.complete || !im.naturalWidth || alpha < .01) return;
    pen.save();
    pen.globalAlpha = alpha;
    pen.translate(x, y); pen.rotate(angle); pen.scale(1, bank);
    pen.drawImage(im, -size*.5, -size*.5, size, size);
    pen.restore();
  }
  /** Returns true while something moves on its own. */
  function draw(t, now, calm) {
    if (drawn) pen.clearRect(0, 0, W, H);
    drawn = false;
    if (!keys.length || t < keys[0].t) return false;
    load();
    drawn = true;
    const time = calm ? 0 : now/1000, me = at(t), n = along(crowd, t), wide = along(scatter, t);
    const bob = Math.sin(time*1.5)*unit*.05;
    if (!calm) {
      // the path, thinner and fainter with age, with square anchors where it turns
      pen.lineCap = 'round'; pen.strokeStyle = '#fff3e0';
      let p = at(t);
      for (let i = 1; i < TRAIL; i++) {
        const q = at(t-i*.0125), age = 1-i/TRAIL;
        pen.globalAlpha = .75*age*age; pen.lineWidth = 1+unit*.045*age*me.k;
        pen.beginPath(); pen.moveTo(p.x, p.y+bob*age); pen.lineTo(q.x, q.y+bob*age); pen.stroke();
        p = q;
      }
      for (const q of keys) {
        const age = 1-(t-q.t)/(TRAIL*.0125);
        if (age <= 0 || age > .86) continue;
        const s = 7+unit*.03;
        pen.globalAlpha = Math.min(1, age*1.6); pen.fillStyle = '#fffaf0'; pen.strokeStyle = '#46203f'; pen.lineWidth = 1.5;
        pen.beginPath(); pen.rect(q.x-s/2, q.y-s/2, s, s); pen.fill(); pen.stroke();
      }
      pen.globalAlpha = 1;
    }
    for (let i = Math.min(FLOCK, Math.ceil(n))-1; i >= 0; i--) {
      const b = birds[i], q = at(t-b.lag), fan = unit*(1.1+2.6*clamp(n/FLOCK));
      const hx = W*(.04+.92*b.x), hy = H*(.05+.6*b.y);
      const sx = Math.sin(time*b.pace+b.phase)*unit*.22, sy = Math.cos(time*b.pace*.8+b.phase)*unit*.18;
      const x = q.x+b.side*fan+(hx-q.x-b.side*fan)*wide+sx, y = q.y+b.up*fan*.7+(hy-q.y-b.up*fan*.7)*wide+sy;
      const face = Math.atan2(q.vy, q.vx), rest = -2.36+Math.sin(time*b.pace+b.phase)*.25;
      const turn = Math.atan2(Math.sin(rest-face), Math.cos(rest-face));
      cursor(b.colour, x, y, face+turn*wide, unit*b.size*(1-.25*wide), clamp(n-i), .86+.14*Math.sin(time*2+b.phase));
    }
    cursor(0, me.x, me.y+bob, Math.atan2(me.vy, me.vx), unit*1.25*me.k, 1, .9+.1*Math.sin(time*1.9));
    return !calm;
  }
  return { plot, draw, at };
}
