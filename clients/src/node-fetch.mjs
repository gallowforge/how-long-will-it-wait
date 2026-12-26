import fetch from 'node-fetch';
plain|const response = await fetch(process.argv[2]);
usual|const response = await fetch(process.argv[2], { signal: AbortSignal.timeout(5000) });
real|const response = await fetch(process.argv[2], { signal: AbortSignal.timeout(5000) });
console.log(await response.text());
after|await new Promise((go) => setTimeout(go, 8000)); console.log('still alive');
