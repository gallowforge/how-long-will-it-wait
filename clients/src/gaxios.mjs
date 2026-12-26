import { request } from 'gaxios';
plain|const res = await request({ url: process.argv[2] });
usual|const res = await request({ url: process.argv[2], timeout: 5000 });
real|const res = await request({ url: process.argv[2], signal: AbortSignal.timeout(5000) });
console.log(res.data);
after|await new Promise((go) => setTimeout(go, 8000)); console.log('still alive');
