import test from 'node:test';
import assert from 'node:assert/strict';
import worker from '../frontend/cloudflare/worker.mjs';

test('Pages proxy preserves session, CSRF origin, body and cookies without caching', async () => {
  const previous = globalThis.fetch;
  globalThis.fetch = async (request) => {
    assert.equal(request.url, 'https://halicmind.onrender.com/api/v1/auth/login');
    assert.equal(request.headers.get('Origin'), 'https://halicmind.pages.dev');
    assert.equal(request.headers.get('Cookie'), 'halicmind_session=test');
    assert.equal(request.headers.get('X-Forwarded-For'), null);
    assert.equal(await request.text(), 'username=test');
    return new Response('{}', { headers: { 'Set-Cookie': 'halicmind_session=new; HttpOnly; Secure; Path=/api/v1' } });
  };
  try {
    const response = await worker.fetch(new Request('https://halicmind.pages.dev/api/v1/auth/login', {
      method: 'POST', body: 'username=test', headers: {
        Origin: 'https://halicmind.pages.dev', Cookie: 'halicmind_session=test', 'X-Forwarded-For': 'spoofed',
      },
    }), { API_ORIGIN: 'https://halicmind.onrender.com' });
    assert.equal(response.headers.get('Cache-Control'), 'no-store');
    assert.match(response.headers.get('Set-Cookie'), /HttpOnly; Secure/);
  } finally { globalThis.fetch = previous; }
});

test('Static requests use Pages assets', async () => {
  const response = await worker.fetch(new Request('https://halicmind.pages.dev/assets/app.js'), {
    ASSETS: { fetch: async () => new Response('asset') },
  });
  assert.equal(await response.text(), 'asset');
});

test('Public FastAPI pages stay on the API origin and redirects stay on the site', async t => {
  const env={API_ORIGIN:'https://backend.test',ASSETS:{fetch:async()=>new Response('static')}};
  t.mock.method(globalThis,'fetch',async req=>new Response(req.url));
  for(const path of ['/docs','/docs/oauth2-redirect','/redoc','/openapi.json','/health']){
    const url='https://halicmind.com'+path;
    const result=await worker.fetch(new Request(url+'?v=1'),env);
    assert.equal(await result.text(),'https://backend.test'+path+'?v=1');
    assert.equal((await worker.fetch(new Request(url+'/'),env)).headers.get('location'),url);
    assert.equal((await worker.fetch(new Request(url,{method:'POST'}),env)).status,405);
  }
  assert.equal(await (await worker.fetch(new Request('https://halicmind.com/docs-extra'),env)).text(),'static');
});
