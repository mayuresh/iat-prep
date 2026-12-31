import { h } from './dom.js';

const PROBLEMS = {
  'auth/popup-blocked': 'The browser blocked the Google window. Allow pop-ups for this site, then try again.',
  'auth/network-request-failed': 'No internet connection. Try again when you are online.',
};
const CLOSED = ['auth/popup-closed-by-user', 'auth/cancelled-popup-request'];

export function showSignIn(show, { signIn }) {
  const message = h('p', { class: 'error', role: 'alert' });
  const button = h('button', {
    class: 'primary',
    onclick: async () => {
      button.disabled = true;
      message.textContent = '';
      try {
        await signIn(); // the app moves on by itself once Google confirms
      } catch (error) {
        if (!CLOSED.includes(error.code)) {
          console.error(error);
          message.textContent = PROBLEMS[error.code] ?? `Sign-in did not work: ${error.message}`;
        }
      }
      button.disabled = false;
    },
  }, 'Sign in with Google');
  show(h('div', { class: 'page sign-in' },
    h('h1', {}, 'IAT Prep'),
    h('p', {}, 'Practice papers for the IISER Aptitude Test.'),
    h('section', { class: 'panel' },
      h('p', {}, 'Sign in so that your results are saved and you can see them on any device.'),
      button, message,
      h('p', { class: 'muted' }, 'We save your test answers, times and marks. Other students cannot see them. ',
        'The person who runs this site can see your name, email address and results.'))));
}
