// Decides what happens when someone moves to another page. No page content here, so it can be tested.

/**
 * hold(guard): while a guard is set, go(action) hands the action to it instead of running it.
 *   A test in progress uses this to ask first; it calls the action only if the answer is yes.
 * claim(): call when starting to open a page. Returns a function that says whether that page is
 *   still wanted, so a slow load cannot replace a page opened after it.
 */
export function createNavigation() {
  let guard = null;
  let turn = 0;
  return {
    hold(next) { guard = next; },
    go(action) {
      const run = () => { guard = null; action(); };
      if (guard) guard(run);
      else run();
    },
    claim() {
      turn += 1;
      return this.latest();
    },
    /** The same answer for the page claimed last. */
    latest() {
      const mine = turn;
      return () => mine === turn;
    },
  };
}
