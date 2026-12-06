// 글꼴 연결(src/fonts.css) 확인. 나눔스퀘어OTF는 모양이 없는 글자도 cmap에 올려 두었으므로
// unicode-range로 모양이 있는 글자에만 쓴다. 범위가 빠지면 그 글자가 빈칸으로 그려진다.
//   node fonts.test.mjs
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';

const read = (name) => readFileSync(new URL(`./src/${name}`, import.meta.url), 'utf8');
const faces = [...read('fonts.css').matchAll(/@font-face\s*{([^}]*)}/g)].map((match) => match[1]);
assert.equal(faces.length, 2);

for (const face of faces) {
  const value = /unicode-range:\s*([^;]+);/.exec(face)?.[1];
  assert.ok(value, '@font-face에 unicode-range가 없습니다');
  const ranges = value.split(',').map((part) => {
    const [low, high = low] = part.trim().replace(/^U\+/i, '').split('-');
    return [parseInt(low, 16), parseInt(high, 16)];
  });
  const covers = (ch) => ranges.some(([low, high]) => low <= ch.codePointAt(0) && ch.codePointAt(0) <= high);
  // 모양이 있는 글자와 공백은 이 글꼴이 그린다.
  for (const ch of [' ', 'A', '7', '가', '힘', '→', '●']) assert.ok(covers(ch), `${ch}가 범위에 없습니다`);
  // 모양이 없는 글자는 범위 밖이어야 대체 글꼴이 그린다. •는 Chromium이 비밀번호를 가릴 때 쓰는 글자다.
  for (const ch of ['•', '漢', '字', '힣', 'ー', '≈']) assert.ok(!covers(ch), `${ch}가 범위에 있습니다`);
}

// 범위 없는 연결이 다른 CSS에 남아 있으면 그쪽이 빈 글리프를 다시 끌어온다.
for (const name of readdirSync(new URL('./src/', import.meta.url))) {
  if (name.endsWith('.css') && name !== 'fonts.css') {
    assert.ok(!/@font-face\s*{/.test(read(name)), `${name}에 @font-face 규칙이 있습니다`);
  }
}
console.log('fonts: ok');
