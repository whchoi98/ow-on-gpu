// 로그인 요청 확인. 사용자 풀은 이메일 형식의 ID만 받으므로 @ 없이 입력한 짧은 ID에는 정해 둔 도메인을 붙여 보낸다.
// 화면 없이 fetch를 가로채 Cognito로 가는 본문만 본다.
//   node auth.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { signIn } from './src/auth.js';

const sent = [];
globalThis.fetch = async (url, init) => {
  if (url === '/config.json') return Response.json({ region: 'ap-northeast-2', userPoolClientId: 'client' });
  sent.push(JSON.parse(init.body));
  return Response.json({ AuthenticationResult: { AccessToken: 'token' } });
};

// 짧은 ID는 도메인을 붙여 보내고, 화면에 보이는 계정은 입력한 그대로 둔다.
let session = await signIn('demo1', 'pw');
assert.equal(sent.at(-1).AuthParameters.USERNAME, 'demo1@example.com');
assert.equal(session.email, 'demo1');

// 이메일로 입력한 ID는 그대로 보낸다.
session = await signIn('user@corp.example', 'pw');
assert.equal(sent.at(-1).AuthParameters.USERNAME, 'user@corp.example');
assert.equal(session.email, 'user@corp.example');

// 입력 칸이 type="email"이면 브라우저가 @ 없는 ID의 제출을 막는다.
const form = readFileSync(new URL('./src/SignIn.jsx', import.meta.url), 'utf8');
assert.ok(!/type="email"/.test(form), '로그인 입력 칸이 type="email"입니다');
console.log('auth: ok');
