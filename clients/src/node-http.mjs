import http from 'node:http';
plain|http.get(process.argv[2], (res) => {
usual|http.get(process.argv[2], { timeout: 5000 }, (res) => {
real|http.get(process.argv[2], { signal: AbortSignal.timeout(5000) }, (res) => {
  let rawData = '';
  res.on('data', (chunk) => { rawData += chunk; });
  res.on('end', () => { console.log(rawData); });
}).on('error', (e) => {
  console.error(`Got error: ${e.name}: ${e.message}`);
});
after|setTimeout(() => console.log('still alive'), 8000);
