import axios from 'axios';
plain|const response = await axios.get(process.argv[2]);
usual|const response = await axios.get(process.argv[2], { timeout: 5000 });
real|const response = await axios.get(process.argv[2], { signal: AbortSignal.timeout(5000) });
console.log(response.data);
after|await new Promise((go) => setTimeout(go, 8000)); console.log('still alive');
