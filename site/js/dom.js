// Small DOM helpers. Text is inserted as text; HTML from the past-papers file goes through safeHtml().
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

const SAFE_TAGS = new Set(('p div span strong em b i sub sup br ul ol li table thead tbody tr th td img math mrow mi mo mn '
  + 'mtext mspace msub msup msubsup mfrac msqrt mroot mover munder munderover mtable mtr mtd mstyle semantics').split(' '));
const SAFE_ATTRIBUTES = new Set(('alt width height colspan start mathvariant display displaystyle scriptlevel stretchy fence '
  + 'separator lspace rspace accent linethickness columnalign columnspacing rowspacing').split(' '));

/** Copies only known tags and attributes, so a tampered file cannot run code. */
function safeHtml(html) {
  const copy = (node) => {
    if (node.nodeType === Node.TEXT_NODE) return [document.createTextNode(node.nodeValue)];
    if (node.nodeType !== Node.ELEMENT_NODE || !SAFE_TAGS.has(node.localName)) return [];
    const clean = document.createElementNS(node.namespaceURI, node.localName);
    for (const { name, value } of node.attributes) {
      const picture = name === 'src' && value.startsWith('data:image/svg+xml;base64,');
      if (picture || SAFE_ATTRIBUTES.has(name)) clean.setAttribute(name, value);
    }
    clean.append(...[...node.childNodes].flatMap(copy));
    return [clean];
  };
  const page = new DOMParser().parseFromString(html, 'text/html');
  return [...page.body.childNodes].flatMap(copy);
}

/** Turns question text into nodes. `question.html` marks past papers, which are HTML with MathML. */
export function content(text, question) {
  if (question?.html) return safeHtml(text);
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
