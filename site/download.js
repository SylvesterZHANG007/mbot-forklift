// SPDX-License-Identifier: MIT
(() => {
  'use strict';
  if (window.offlineMotion) return;
  const parts = ['01_Twin_Mast', '02_Fork_125', '09_Seat_B', '10_Seat_A', 'H24_Skid'];
  const files = {
    step: parts.map(n => 'hardware/' + n + '.step'),
    stl: parts.map(n => 'hardware/' + n + '.stl'),
    plates: ['01_Mast', '02_Fork_and_Seats', '03_Skid'].map(n => 'hardware/' + n + '.3mf'),
    src: ['build.py', 'forklift.py', 'geometry.py', 'requirements.txt', 'check_parts.py', 'clearance.py'].map(n => 'src/' + n)
  };
  files.hardware = [...Object.values(files).flat(), 'README.md',
    ...['build.md', 'clearance.md', 'drive.png', 'pallet.png', 'parts.png', 'prototype.jpg', 'skid.png', 'stacking.png'].map(n => 'docs/' + n)];

  // ZIP32, STORE method. All names are ASCII. Use a fixed DOS date for reproducible archives.
  const table = Uint32Array.from({length: 256}, (_, c) => {
    for (let i = 0; i < 8; i++) c = (c >>> 1) ^ ((c & 1) ? 0xedb88320 : 0);
    return c;
  });
  const u16 = n => [n & 255, (n >>> 8) & 255];
  const u32 = n => [...u16(n), ...u16(n >>> 16)];
  async function archive(paths) {
    const read = async path => {
      const res = await fetch(new URL(path, location.href), {mode: 'same-origin', redirect: 'error'});
      if (!res.ok || /text\/html/i.test(res.headers.get('content-type'))) throw Error(path);
      return new Uint8Array(await res.arrayBuffer());
    };
    const contents = [];
    for (let i = 0; i < paths.length; i += 4) {
      contents.push(...await Promise.all(paths.slice(i, i + 4).map(read)));
    }
    const local = [], directory = [];
    let offset = 0, size = 0;
    contents.forEach((bytes, i) => {
      const name = new TextEncoder().encode('mbot-forklift/' + paths[i]);
      let crc = 0xffffffff;
      for (const b of bytes) crc = (crc >>> 8) ^ table[(crc ^ b) & 255];
      const length = u32(bytes.length);
      const fields = [20,0, 0,0, 0,0, 0,0, 33,0, ...u32(~crc), ...length, ...length, ...u16(name.length), 0,0];
      local.push(Uint8Array.of(80,75,3,4, ...fields), name, bytes);
      directory.push(Uint8Array.of(80,75,1,2, 20,0, ...fields, ...Array(10).fill(0), ...u32(offset)), name);
      offset += 30 + name.length + bytes.length;
      size += 46 + name.length;
    });
    const count = u16(paths.length);
    const end = Uint8Array.of(80,75,5,6, 0,0,0,0, ...count, ...count, ...u32(size), ...u32(offset), 0,0);
    return new Blob([...local, ...directory, end], {type: 'application/zip'});
  }

  if (location.protocol === 'file:') {
    for (const a of document.querySelectorAll('a[href*="/blob/main/"]')) {
      a.href = a.href.split('/blob/main/')[1];
    }
  }
  for (const link of document.querySelectorAll('a.primary, .links a[data-bundle]')) {
    const kind = link.dataset.bundle || 'hardware';
    if (!Object.hasOwn(files, kind)) continue;
    if (location.protocol === 'file:') {
      link.removeAttribute('download');
      link.href = kind === 'src' ? 'src/' : 'hardware/';
      if (kind === 'hardware') link.textContent = 'Browse hardware';
      continue;
    }
    if (!/^https?:$/.test(location.protocol)) continue;
    link.addEventListener('click', async event => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (link.hasAttribute('aria-busy')) return;
      const label = link.firstChild;
      const original = label.nodeValue;
      link.setAttribute('aria-busy', 'true');
      if (original) label.nodeValue = 'Preparing ZIP… ';
      try {
        const blob = await archive([...files[kind], 'LICENSE.md']);
        const a = document.createElement('a');
        a.download = 'mbot-forklift-' + kind + '.zip';
        a.href = URL.createObjectURL(blob);
        document.body.append(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      } catch {
        location.assign(link.href);
      } finally {
        if (original) label.nodeValue = original;
        link.removeAttribute('aria-busy');
      }
    });
  }
})();
