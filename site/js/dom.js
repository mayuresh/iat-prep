// Small DOM helpers. Text is always inserted as text, never as HTML.
import katex from '../vendor/katex/katex.mjs';
import '../vendor/katex/contrib/mhchem.mjs';
import { parseContent } from './content.js';

/** h('button', { class: 'primary', onclick: fn }, 'Start') */
export function h(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
    else if (value === true) node.setAttribute(key, '');
    else if (value !== false && value !== null && value !== undefined) node.setAttribute(key, value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}

function structure(smiles) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', 'smiles');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', 'Chemical structure');
  const showText = () => svg.replaceWith(document.createTextNode(smiles));
  // Drawn after insertion because the library measures the element on the page.
  requestAnimationFrame(() => {
    try {
      const drawer = new window.SmilesDrawer.SmiDrawer({ width: 210, height: 140, padding: 12 });
      drawer.draw(smiles, svg, 'light', null, showText);
    } catch {
      showText();
    }
  });
  return svg;
}

/** Turns question markup into nodes. */
export function content(text) {
  return parseContent(text).flatMap(({ type, value }) => {
    if (type === 'smiles') return [structure(value)];
    if (type === 'math') {
      const span = document.createElement('span');
      katex.render(value, span, { throwOnError: false });
      return [span];
    }
    return value.split('\n').flatMap((line, i) => (i ? [document.createElement('br'), line] : [line]));
  });
}

export function formatTime(seconds) {
  const s = Math.max(0, Math.round(seconds));
  const two = (n) => String(n).padStart(2, '0');
  return `${two(Math.floor(s / 3600))}:${two(Math.floor(s / 60) % 60)}:${two(s % 60)}`;
}
