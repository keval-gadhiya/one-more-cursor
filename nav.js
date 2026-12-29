// The dock: seven chapters, each with a menu of its scenes and a picture of the
// one in focus. Choosing a scene closes the mist, moves the page behind it,
// and opens the mist again.
const GUTTER = 12;                                   // px between a menu and the screen edge
const HOVER = { open: 60, move: 70, leave: 220 };    // ms before the mouse opens, changes or closes a menu
const make = (tag, className, ...children) => {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.append(...children);
  return el;
};
const pause = ms => new Promise(done => setTimeout(done, ms));
const isMouse = event => event.pointerType === 'mouse';

function buildChapter(button, menu, index) {
  menu.id = `chapters-${index}`;
  menu.inert = true;
  button.setAttribute('aria-controls', menu.id);
  const view = make('div', 'view');
  const scenes = [...menu.querySelectorAll('a')].map(link => {
    const name = link.hash.slice(1), label = link.textContent.trim();
    const roll = make('span', 'roll', make('span', '', label));
    roll.dataset.text = label;
    link.replaceChildren(roll);
    const picture = new Image();
    picture.alt = '';
    const figure = make('figure', '', picture, make('figcaption', '', link.dataset.caption));
    view.append(figure);
    return { name, label, link, figure, picture };
  });
  menu.append(view);
  return { button, menu, scenes };
}

export function navigation(nav, stage, calm, { places, leap, land }) {
  const bar = nav.querySelector('.bar'), pill = nav.querySelector('.pill');
  const panel = nav.querySelector('.panel'), shade = stage.querySelector('.dim');
  const mist = stage.querySelector('.travel');
  const menus = panel.querySelectorAll('.list');
  const chapters = [...bar.querySelectorAll('button')].map((button,i) => buildChapter(button, menus[i], i));
  let opened = null, current = chapters[0], place = '', travelling = false, byMouse = true, timer = 0;

  const soon = (action, ms) => { clearTimeout(timer); timer = setTimeout(action, ms); };
  const stay = () => clearTimeout(timer);

  function movePill() {
    const { offsetLeft, offsetWidth } = (opened || current).button;
    pill.style.width = `${offsetWidth}px`;
    pill.style.transform = `translateX(${offsetLeft}px)`;
    // On a phone the bar is longer than the screen; keep the current stop in the middle.
    bar.scrollTo({ left: offsetLeft+offsetWidth/2-bar.clientWidth/2, behavior: calm.matches ? 'auto' : 'smooth' });
  }
  // Centre the menu over its button, but keep it on the screen.
  function placePanel() {
    const { button, menu } = opened;
    const dock = nav.getBoundingClientRect(), trigger = button.getBoundingClientRect();
    const centred = trigger.left+trigger.width/2-dock.left-menu.offsetWidth/2;
    const furthest = dock.width-GUTTER-menu.offsetWidth;
    panel.style.width = `${menu.offsetWidth}px`;
    panel.style.height = `${menu.offsetHeight}px`;
    panel.style.setProperty('--x', `${Math.round(Math.max(GUTTER, Math.min(furthest, centred)))}px`);
  }
  function preview(chapter, chosen) {
    for (const scene of chapter.scenes) {
      const on = scene === chosen;
      scene.link.classList.toggle('previewing', on);
      scene.figure.classList.toggle('on', on);
      scene.figure.setAttribute('aria-hidden', String(!on));
    }
  }
  function loadPictures() {
    for (const { scenes } of chapters) for (const { picture, link } of scenes) {
      if (!picture.src) picture.src = link.dataset.image;
    }
  }
  function setOpen(chapter, on) {
    chapter.menu.inert = !on;
    chapter.menu.classList.toggle('on', on);
    chapter.button.setAttribute('aria-expanded', String(on));
  }
  function open(chapter) {
    stay();
    if (travelling || chapter === opened) return;
    loadPictures();
    const before = opened;
    opened = chapter;
    preview(chapter, chapter.scenes.find(scene => scene.name === place) || chapter.scenes[0]);
    // Menus slide past each other in the direction the pointer moves.
    const side = before ? Math.sign(chapters.indexOf(chapter)-chapters.indexOf(before)) : 0;
    panel.style.setProperty('--side', side);
    if (before) setOpen(before, false);
    panel.classList.toggle('still', !before);
    chapter.menu.classList.add('waiting');
    setOpen(chapter, true);
    placePanel();
    panel.getBoundingClientRect();    // apply the starting pose before the transition
    chapter.menu.classList.remove('waiting');
    panel.classList.remove('still');
    nav.classList.add('open');
    shade.classList.add('on');
    movePill();
  }
  function close() {
    stay();
    if (!opened) return;
    setOpen(opened, false);
    opened = null;
    nav.classList.remove('open');
    shade.classList.remove('on');
    movePill();
  }

  async function travel({ name, label }) {
    if (travelling) return;
    travelling = true;
    close();
    document.activeElement?.blur();
    mist.querySelector('b').textContent = label;
    if (!calm.matches) {
      mist.classList.add('on');
      await pause(420);
    }
    leap(places[name]);
    await pause(calm.matches ? 40 : 360);
    land();
    mist.classList.remove('on');
    travelling = false;
  }

  nav.addEventListener('pointerdown', event => { byMouse = isMouse(event); }, true);
  for (const area of [bar, panel]) {
    area.addEventListener('pointerleave', event => { if (isMouse(event)) soon(close, HOVER.leave); });
  }
  panel.addEventListener('pointerenter', stay);
  for (const chapter of chapters) {
    const { button, scenes } = chapter;
    button.addEventListener('pointerenter', event => {
      if (!isMouse(event)) return;
      if (chapter === opened) stay();
      else soon(() => open(chapter), opened ? HOVER.move : HOVER.open);
    });
    button.addEventListener('click', event => {
      const fromKeyboard = event.detail === 0;
      // The mouse has already opened this menu by hovering, so its click keeps it.
      if (chapter === opened) { if (fromKeyboard || !byMouse) close(); return; }
      open(chapter);
      if (fromKeyboard) scenes[0].link.focus({preventScroll:true});
    });
    for (const scene of scenes) {
      for (const type of ['pointerenter', 'focus']) scene.link.addEventListener(type, () => preview(chapter, scene));
      scene.link.addEventListener('click', event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey) return;
        event.preventDefault();
        travel(scene);
      });
    }
  }
  shade.addEventListener('pointerdown', close);
  addEventListener('wheel', close, {passive:true});
  addEventListener('touchmove', close, {passive:true});

  const keys = {
    Escape() {
      if (!opened) return null;
      const { button } = opened;
      close();
      return button;
    },
    ArrowDown: target => step(target, 1),
    ArrowUp: target => step(target, -1),
    // The menus come before the dock's buttons in reading order only while open.
    Tab(target, back) {
      if (!opened) return null;
      const links = opened.scenes.map(scene => scene.link), { button } = opened;
      if (target === button && !back) return links[0];
      if (target === links[0] && back) return button;
      if (target !== links.at(-1) || back) return null;
      const next = chapters[chapters.indexOf(opened)+1]?.button || nav.querySelector('.visit');
      close();
      return next;
    },
  };
  function step(target, by) {
    const chapter = chapters.find(({ button }) => button === target);
    if (chapter) {
      open(chapter);
      return chapter.scenes.at(by > 0 ? 0 : -1).link;
    }
    const links = opened?.scenes.map(scene => scene.link) || [], at = links.indexOf(target);
    return at < 0 ? null : links.at((at+by)%links.length);
  }
  document.addEventListener('keydown', event => {
    const next = Object.hasOwn(keys, event.key) && keys[event.key](event.target, event.shiftKey);
    if (!next) return;
    event.preventDefault();
    next.focus({preventScroll:true});
  });
  nav.addEventListener('focusout', event => {
    if (event.relatedTarget && !nav.contains(event.relatedTarget)) close();
  });

  const measure = () => { if (opened) placePanel(); movePill(); };
  const sizes = new ResizeObserver(measure);
  for (const el of [nav, bar, ...menus]) sizes.observe(el);
  document.fonts.ready.then(measure);

  return () => {
    if (stage.dataset.place === place) return;
    place = stage.dataset.place;
    for (const chapter of chapters) for (const { name, link } of chapter.scenes) {
      if (name === place) { link.setAttribute('aria-current', 'location'); current = chapter; }
      else link.removeAttribute('aria-current');
    }
    if (!opened) movePill();
  };
}
