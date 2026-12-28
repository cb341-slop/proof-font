// Codex (OpenAI): keep specimens in place when their typography changes.
for (const sample of document.querySelectorAll('.proof, .specimen, .statement')) {
  const wrapper = document.createElement('div');
  wrapper.className = 'stable-sample';
  sample.before(wrapper);
  wrapper.append(sample);

  const mirrors = [];
  for (const font of ['mono', 'serif']) {
    const colors = sample.matches('.statement') ? ['off'] : ['on', 'off'];
    for (const color of colors) {
      const mirror = document.createElement(sample.localName);
      mirror.className = `${sample.className} layout-mirror`;
      mirror.dataset.font = font;
      mirror.dataset.color = color;
      mirror.setAttribute('aria-hidden', 'true');
      mirror.inert = true;
      wrapper.append(mirror);
      mirrors.push(mirror);
    }
  }

  function syncMirrors() {
    for (const mirror of mirrors) {
      mirror.replaceChildren(...Array.from(sample.childNodes, node => node.cloneNode(true)));
    }
  }

  syncMirrors();
  sample.addEventListener('input', syncMirrors);
}
