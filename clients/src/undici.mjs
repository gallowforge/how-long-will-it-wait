import { request } from 'undici';
plain|const { statusCode, body } = await request(process.argv[2]);
usual|const { statusCode, body } = await request(process.argv[2], { headersTimeout: 5000, bodyTimeout: 5000 });
real|const { statusCode, body } = await request(process.argv[2], { signal: AbortSignal.timeout(5000) });
console.log(await body.text());
after|await new Promise((go) => setTimeout(go, 8000)); console.log('still alive');
