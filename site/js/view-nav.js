import { h } from './dom.js';

const PAGES = { home: 'Home', readiness: 'Readiness', mistakes: 'Mistakes' };

/** Fills the bar above every page. Returns a function that highlights the page now open, if any. */
export function showNav(bar, { user, open, signOut }) {
  const buttons = Object.entries(PAGES).map(([page, name]) => [page, h('button', { onclick: () => open(page) }, name)]);
  bar.replaceChildren(
    h('strong', { class: 'brand' }, 'IAT Prep'),
    ...buttons.map(([, button]) => button),
    h('span', { class: 'muted who' }, user.name || user.email),
    h('button', { class: 'sign-out', onclick: signOut }, 'Sign out'));
  bar.hidden = false;
  return (current) => {
    for (const [page, button] of buttons) {
      if (page === current) button.setAttribute('aria-current', 'page');
      else button.removeAttribute('aria-current');
    }
  };
}
