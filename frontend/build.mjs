import { copyFileSync, mkdirSync, writeFileSync } from 'node:fs';

const api = new URL(process.env.API_BASE_URL);
if (api.protocol !== 'https:' || api.href !== api.origin + '/') {
    throw new Error('Set API_BASE_URL to the HTTPS origin of your Render API.');
}
mkdirSync('dist', { recursive: true });
for (const file of ['index.html', 'script.js', 'style.css']) {
    copyFileSync(file, 'dist/' + file);
}
writeFileSync('dist/config.js', 'const API_BASE = ' + JSON.stringify(api.origin) + ';\n');
