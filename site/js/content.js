// Question text markup: $maths$ (KaTeX, with \ce{} for chemistry),
// [[smiles:CCO]] for a structure, \$ for a dollar sign, newline for a line break.
export function parseContent(text) {
  const tokens = [];
  let last = 0;
  const pattern = /\\\$|\$((?:\\.|[^$\\])+)\$|\[\[smiles:(.+?)\]\](?!\])/g;
  const pushText = (value) => {
    if (!value) return;
    const previous = tokens.at(-1);
    if (previous?.type === 'text') previous.value += value;
    else tokens.push({ type: 'text', value });
  };
  for (const m of text.matchAll(pattern)) {
    pushText(text.slice(last, m.index));
    if (m[1] !== undefined) tokens.push({ type: 'math', value: m[1] });
    else if (m[2] !== undefined) tokens.push({ type: 'smiles', value: m[2] });
    else pushText('$');
    last = m.index + m[0].length;
  }
  pushText(text.slice(last));
  return tokens;
}
