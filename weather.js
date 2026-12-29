// Small weather on a canvas: rain for the deal, paper bits for the bell.
const chance = (i, n) => { const v = Math.sin(i*127.1+n*311.7)*43758.5453; return v-Math.floor(v); };
const wrap = v => v-Math.floor(v);

export function rain(canvas) {
  const pen = canvas.getContext('2d');
  const drops = Array.from({ length: 150 }, (_, i) => ({ x: chance(i, 1), y: chance(i, 2), near: .35+.65*chance(i, 3) }));
  return {
    size(w, h) { canvas.width = w; canvas.height = h; },
    draw(now) {
      const { width: w, height: h } = canvas, time = now/1000;
      pen.clearRect(0, 0, w, h);
      pen.strokeStyle = '#dfe2f5'; pen.lineCap = 'round';
      for (const near of [0, 1, 2]) {
        pen.globalAlpha = .2+near*.13; pen.lineWidth = .8+near*.6;
        pen.beginPath();
        for (const d of drops) {
          if (Math.min(2, Math.floor(d.near*3)) !== near) continue;
          const y = wrap(d.y+time*(.75+d.near*.95))*(h+80)-60, x = wrap(d.x-time*.03)*(w+60)-y*.06, l = 14+d.near*34;
          pen.moveTo(x, y); pen.lineTo(x-l*.06, y+l);
        }
        pen.stroke();
      }
    },
  };
}

const PAPER = ['#f2705a', '#f7b14e', '#63b58a', '#a58be6', '#f6bccb', '#fff3e0'];
export function confetti(canvas) {
  const pen = canvas.getContext('2d');
  const bits = Array.from({ length: 130 }, (_, i) => ({
    x: chance(i, 1), wait: chance(i, 2)*1.6, fall: .13+chance(i, 3)*.14, sway: chance(i, 4)*6.28, size: 6+chance(i, 5)*9, turn: 1+chance(i, 6)*4, colour: PAPER[i%PAPER.length],
  }));
  let start = -Infinity;
  return {
    size(w, h) { canvas.width = w; canvas.height = h; },
    throw(now) { start = now; },
    draw(now) {
      const { width: w, height: h } = canvas, t = (now-start)/1000;
      pen.clearRect(0, 0, w, h);
      if (t > 11) return;
      for (const b of bits) {
        const age = t-b.wait;
        if (age < 0) continue;
        const y = age*b.fall*h-20;
        if (y > h) continue;
        pen.setTransform(1, 0, 0, 1, b.x*w+Math.sin(age*1.6+b.sway)*26, y);
        pen.rotate(age*b.turn*.6+b.sway); pen.scale(1, Math.cos(age*b.turn+b.sway));
        pen.fillStyle = b.colour; pen.fillRect(-b.size/2, -b.size*.3, b.size, b.size*.6);
      }
      pen.setTransform(1, 0, 0, 1, 0, 0);
    },
  };
}
