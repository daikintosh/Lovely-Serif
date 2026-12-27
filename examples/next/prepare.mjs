// Keep this example runnable in both a checkout and the downloaded Web ZIP.
import { mkdir, copyFile } from 'node:fs/promises';

const here = new URL('./', import.meta.url);
await mkdir(new URL('./public/licenses/', here), { recursive: true });
await copyFile(new URL('../../fonts/LovelySerif-Regular.woff2', here),
               new URL('./app/LovelySerif-Regular.woff2', here));
for (const name of ['LICENSE', 'licenses/OFL-NanumMyeongjo.txt', 'licenses/OFL-NotoSerifCJK.txt']) {
  await copyFile(new URL('../../' + name, here), new URL('./public/' + name, here));
}
