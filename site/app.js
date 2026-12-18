// SPDX-License-Identifier: MIT
// The CAD frames in intro, stack, install and travel are covered by LICENSE.md.
(() => {
  'use strict';
  const $ = (selector, parent = document) => parent.querySelector(selector);
  const $$ = (selector, parent = document) => Array.from(parent.querySelectorAll(selector));
  const clamp = n => Math.max(0, Math.min(1, n));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const stories = $$('.story');
  const [hero, assembly, travel, features] = stories;
  const navigation = $('#navigation'), menu = $('#menu');
  function toggleMenu(open) {
    navigation.classList.toggle('open', open);
    menu.setAttribute('aria-expanded', open);
  }
  menu.addEventListener('click', () => toggleMenu(!navigation.classList.contains('open')));
  document.addEventListener('click', e => { if (!menu.contains(e.target)) toggleMenu(false); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && navigation.classList.contains('open')) {
      toggleMenu(false);
      menu.focus();
    }
  });

  // Each CAD frame can be decoded independently, in either direction.
  const sources = {stack: [], install: [], travel: []};
  const requested = new Set(), cache = new Map();
  const sliders = [$('.scrubber', hero), $('.scrubber', assembly), $('#travel-control')];
  // The pinion and skid close-ups each have 90 frames instead of 60.
  const stepStarts = [0, 60, 120, 180, 240, 330];
  const focus = [0, 72, 142, 196, 306, 384, 420];
  const scenes = ['stack','install','travel'].map((name, i) => {
    const canvas = $('canvas', stories[i]);
    return {name, canvas, ctx: canvas.getContext('2d'), max: Number(sliders[i].max),
            desired: -1, shown: -1, direction: 1};
  });
  function loadScene(id) {
    if (window.offlineMotion || requested.has(id)) return;
    requested.add(id);
    const tag = document.createElement('script');
    tag.src = 'site/' + id + '.js' + (id.startsWith('install') ? '?v=421' : '');
    tag.onload = () => tag.remove();
    tag.onerror = () => {
      tag.remove();
      requested.delete(id);
      setTimeout(() => loadScene(id), 3500);
    };
    document.head.append(tag);
  }
  // Stream seven packets. A direct step selection requests its own packet first.
  function loadAssembly(frame) {
    if (window.offlineMotion || frame < 0 || frame > scenes[1].max) return;
    const packet = Math.min(6, Math.floor(frame / 60));
    loadScene(packet ? 'install-' + (packet + 1) : 'install');
  }
  window.storeFrames = (name, start, frames) => {
    frames.forEach((url, index) => { sources[name][start + index] = url; });
    const scene = scenes.find(item => item.name === name);
    if (scene.desired >= start && scene.desired < start + frames.length) paint(scene);
  };
  function draw(scene, i, image) {
    if (scene.shown === i) return;
    // During fast scrolling a decoded intermediate frame can still be useful.
    // Never let a late callback pull the animation away from its target.
    if (scene.desired !== i && (scene.name !== 'install' || scene.shown < 0 ||
        (i - scene.shown) * (scene.desired - i) <= 0)) return;
    const {ctx, canvas} = scene;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(image, 0, 0);
    canvas.classList.add('painted');
    scene.shown = i;
  }
  function decode(scene, i) {
    const url = sources[scene.name][i];
    if (!url) return;
    const key = scene.name + i;
    let image = cache.get(key);
    if (image) {
      cache.delete(key);
      if (image.complete && image.naturalWidth) draw(scene, i, image);
    } else {
      image = new Image();
      image.decoding = 'async';
      image.onload = () => draw(scene, i, image);
      image.src = url;
    }
    cache.set(key, image);
    if (cache.size > 14) cache.delete(cache.keys().next().value);
  }
  function paint(scene) {
    const i = scene.desired;
    const intro = scene.name === 'stack' && i < 24;
    if (scene.name === 'install') {
      loadAssembly(i);
      loadAssembly(i + 36 * scene.direction);
      if (i > 365) loadScene('travel');
    } else {
      loadScene(intro ? 'intro' : scene.name);
    }
    if (!sources[scene.name][i]) return;
    decode(scene, i);
    const ahead = scene.name === 'install' ? 4 : 2;
    for (let j = 1; j <= ahead; j++) decode(scene, i + j * scene.direction);
    if (scene.name === 'install') decode(scene, i - scene.direction);
    // Start on a small packet and prefetch the next chapter near its entrance.
    if (intro) loadScene('stack');
    if (scene.name === 'stack' && i > scene.max * .6) loadAssembly(0);
  }
  const stops = $$('.stops button', hero);
  const stages = stops.map(button => Number(button.dataset.frame));
  const steps = $$('.glass li'), nextStep = $('.next', assembly), prevStep = $('.prev', assembly);
  const presets = $$('.presets button'), readout = $('#reading'), rule = $('.rule');
  const deck = $('.deck'), nextCard = $('.next', features), prevCard = $('.prev', features);
  const pages = $$('.bar nav a');
  let activeStep = -1, activePage = -1, deckDistance = 0, cardPitch = 0, cardPosition = 0;
  function selectStep(i) {
    if (activeStep === i) return;
    activeStep = i;
    $('#step-count').textContent = '0' + (i + 1) + ' / 06';
    steps.forEach((li, index) => {
      li.classList.toggle('active', i === index);
      const button = $('button', li);
      button.setAttribute('aria-expanded', i === index);
      if (i === index) button.setAttribute('aria-current', 'step');
      else button.removeAttribute('aria-current');
    });
  }
  function syncFrame(index, frame) {
    const scene = scenes[index];
    if (frame === scene.desired) return;
    scene.direction = frame < scene.desired ? -1 : 1;
    scene.desired = frame;
    paint(scene);
    sliders[index].value = frame;
    sliders[index].style.setProperty('--pct', frame * 100 / scene.max + '%');
    if (index === 0) {
      stops.forEach((button, n) => {
        button.classList.toggle('done', frame >= stages[n]);
        if (frame >= stages[n] && frame < (stages[n+1] ?? Infinity)) {
          button.setAttribute('aria-current','step');
        } else button.removeAttribute('aria-current');
      });
    }
    if (index === 1) {
      selectStep(stepStarts.filter(start => frame >= start).length - 1);
      nextStep.disabled = frame === scene.max;
      prevStep.disabled = frame === 0;
    }
    if (index === 2) {
      readout.textContent = frame;
      rule.style.setProperty('--lift', frame * 100 / 130 + '%');
      presets.forEach(btn => btn.setAttribute('aria-pressed', Number(btn.dataset.height) === frame));
    }
  }
  function cards(fraction) {
    cardPosition = fraction * deckDistance;
    deck.style.transform = 'translate3d(' + (-cardPosition) + 'px,0,0)';
    $('.page-line i').style.transform = 'translateX(' + (400 * fraction) + '%)';
    nextCard.disabled = fraction > .999;
    prevCard.disabled = fraction < .001;
  }

  // All inputs set the native page position. No wheel interception, so touch,
  // the scrollbar, trackpads, keyboard navigation and deep links stay in sync.
  const ranges = [], positions = [null, null, null, null];
  let task = 0, lastTime = 0, assemblySpeed = 0;
  // Critically damp wheel notches, without changing native page scrolling.
  function followAssembly(current, target, dt) {
    const distance = current - target;
    if (reduced.matches || Math.abs(distance) < .00025 || Math.abs(distance) > .65) {
      assemblySpeed = 0;
      return target;
    }
    if (distance * assemblySpeed > 0) assemblySpeed = 0;
    const rate = 1 / 52, decay = Math.exp(-rate * dt);
    const slope = assemblySpeed + rate * distance;
    const remaining = (distance + slope * dt) * decay;
    if (remaining * distance <= 0) {
      assemblySpeed = 0;
      return target;
    }
    assemblySpeed = (assemblySpeed - slope * rate * dt) * decay;
    return target + remaining;
  }
  function schedule() { if (!task) task = requestAnimationFrame(update); }
  function measure() {
    deckDistance = Math.max(0, deck.offsetWidth - features.clientWidth);
    cardPitch = deck.children[1].offsetLeft - deck.children[0].offsetLeft;
    features.style.setProperty('--run', Math.max(deckDistance, 500) + 'px');
    stories.forEach((story, index) => {
      ranges[index] = {start: story.getBoundingClientRect().top + scrollY,
                       span: story.offsetHeight - $('.pin', story).offsetHeight};
    });
    schedule();
  }
  function update(time) {
    task = 0;
    const dt = Math.min(34, time - lastTime || 16);
    const alpha = reduced.matches ? 1 : 1 - Math.exp(-dt / 56);
    lastTime = time;
    let selected = 0;
    for (const [index, story] of stories.entries()) {
      const {start, span} = ranges[index];
      const offset = scrollY - start;
      if (offset > -innerHeight * .4) selected = index;
      if (offset < -innerHeight * 1.1 || offset > span + innerHeight * 1.1) {
        positions[index] = null;
        continue;
      }
      const target = clamp(offset / span);
      const current = positions[index] ?? target;
      const delta = target - current;
      const fraction = index === 1 ? followAssembly(current, target, dt)
        : Math.abs(delta) < .0006 || Math.abs(delta) > .65 ? target : current + delta * alpha;
      positions[index] = fraction;
      if (fraction !== target) schedule();
      if (index === 3) cards(fraction);
      else syncFrame(index, Math.round(fraction * scenes[index].max));
    }
    if ($('#files').getBoundingClientRect().top < innerHeight * .5) selected = 4;
    if (activePage !== selected) {
      activePage = selected;
      pages.forEach((page, i) => {
        if (i === selected) page.setAttribute('aria-current', 'location');
        else page.removeAttribute('aria-current');
      });
    }
  }
  function go(index, fraction, instant = false) {
    const {start, span} = ranges[index];
    const value = clamp(fraction);
    if (index === 1) {
      loadAssembly(Math.round(value * scenes[1].max));
      assemblySpeed = 0;
    }
    if (instant) positions[index] = value;
    window.scrollTo({top: start + span * value, behavior: instant || reduced.matches ? 'instant' : 'smooth'});
    schedule();
  }
  sliders.forEach((slider, index) => slider.addEventListener('input', () => {
    go(index, slider.valueAsNumber / scenes[index].max, true);
  }));
  stops.forEach((button, n) => {
    button.addEventListener('click', () => go(0, stages[n] / scenes[0].max));
  });
  $('.advance').addEventListener('click', () => {
    const frame = stages.find(f => f > scenes[0].desired);
    if (frame) go(0, frame / 191);
    else go(1, 0);
  });
  steps.forEach((step, index) => {
    $('button', step).addEventListener('click', () => go(1, focus[index] / scenes[1].max));
  });
  prevStep.addEventListener('click', () => {
    const frame = focus.slice().reverse().find(f => f < scenes[1].desired);
    go(1, (frame ?? 0) / scenes[1].max);
  });
  nextStep.addEventListener('click', () => {
    const frame = focus.find(f => f > scenes[1].desired);
    go(1, (frame ?? scenes[1].max) / scenes[1].max);
  });
  presets.forEach(btn => btn.addEventListener('click', () => go(2, Number(btn.dataset.height) / 130)));
  nextCard.addEventListener('click', () => go(3, (cardPosition + cardPitch) / deckDistance));
  prevCard.addEventListener('click', () => go(3, (cardPosition - cardPitch) / deckDistance));
  window.addEventListener('scroll', schedule, {passive: true});
  window.addEventListener('resize', measure);
  window.addEventListener('pageshow', measure);
  document.fonts.ready.then(measure);
  measure();
})();
