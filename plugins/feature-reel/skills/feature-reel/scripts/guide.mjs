// Run in the reel workspace. Input paths are relative to the lesson JSON.
import {readFile, writeFile} from 'node:fs/promises';
import {dirname, extname, resolve} from 'node:path';
import {launch} from './browser.mjs';

const [source, output] = process.argv.slice(2);
if (!source || extname(output || '').toLowerCase() !== '.pdf') {
  throw Error('Usage: node guide.mjs lesson.json lesson.pdf');
}
const book = JSON.parse(await readFile(source, 'utf8'));
const lessons = Array.isArray(book) ? book : [book];
if (!lessons.length) throw Error('No lessons');
function required(value, field) {
  if (typeof value !== 'string' || !value.trim()) throw Error('Missing ' + field);
  return value;
}
async function localImage(file) {
  const type = {'.jpg': 'jpeg', '.jpeg': 'jpeg', '.png': 'png'}[extname(file).toLowerCase()];
  if (!type) throw Error('Expected a local JPEG or PNG');
  const data = await readFile(resolve(dirname(source), file));
  return 'data:image/' + type + ';base64,' + data.toString('base64');
}
for (const lesson of lessons) {
  for (const field of ['title', 'role', 'result']) required(lesson[field], field);
  if (!Array.isArray(lesson.steps) || !lesson.steps.length) throw Error('No steps in ' + lesson.title);
  if (lesson.badge) lesson.badge = await localImage(lesson.badge);
  for (const step of lesson.steps) {
    for (const field of ['heading', 'text', 'image', 'alt']) required(step[field], field);
    step.image = await localImage(step.image);
  }
}
const browser = await launch({headless: true});
try {
  const page = await browser.newPage();
  await page.context().setOffline(true);
  await page.emulateMedia({media: 'print'});
  await page.setContent(`<!doctype html><html lang="en"><meta charset="utf-8"><style>
    @page {size: letter landscape; margin: 0}
    * {box-sizing:border-box}
    body {margin:0; font:18px/1.38 Ubuntu,Arial,sans-serif; color:#071924}
    section {width:11in; height:8.5in; padding:30px 50px; break-after:page; display:flex;
      flex-direction:column; gap:10px; border-top:9px solid #ffbd18; print-color-adjust:exact}
    section:last-child {break-after:auto}
    header,footer {display:flex; align-items:center; gap:16px; font-weight:600; font-size:16px}
    header {border-bottom:1px solid #73898e; padding-bottom:10px}
    header img {width:36px;height:36px}
    header span:last-child,footer span:last-child {margin-left:auto;white-space:nowrap}
    h1,h2,p {margin:0}
    h1 {font-size:21px}
    h2 {font: bold 31px/1.2 P052,Georgia,serif}
    .screen {width:100%; height:464px; flex:none; object-fit:contain; border:1px solid #73898e}
    footer {margin-top:auto; border-top:2px solid #b6c6c9; padding-top:10px}
    strong {color:#215653}
  </style><body></body></html>`);
  await page.evaluate(async lessons => {
    document.title = lessons.length === 1 ? lessons[0].title : lessons[0].series || 'Training handbook';
    function add(parent, tag, text) {
      const el = document.createElement(tag);
      if (text) el.textContent = text;
      parent.append(el);
      return el;
    }
    for (const lesson of lessons) {
      for (const [i, step] of lesson.steps.entries()) {
        const sheet = add(document.body, 'section');
        const head = add(sheet, 'header');
        if (lesson.badge) {
          const badge = add(head, 'img');
          badge.alt = '';
          badge.src = lesson.badge;
        }
        add(head, 'strong', [lesson.series, lesson.number].filter(Boolean).join('  /  '));
        add(head, i === 0 ? 'h1' : 'span', lesson.title);
        add(head, 'span', step.role || lesson.role);
        add(sheet, 'h2', (i + 1) + '. ' + step.heading);
        add(sheet, 'p', step.text);
        const image = add(sheet, 'img');
        image.className = 'screen';
        image.alt = step.alt;
        image.src = step.image;
        const foot = add(sheet, 'footer');
        const last = i === lesson.steps.length - 1;
        add(foot, 'strong', last ? 'Check' : 'Next');
        add(foot, 'span', last ? lesson.result : lesson.steps[i + 1].heading);
        add(foot, 'span', 'Step ' + (i + 1) + ' of ' + lesson.steps.length);
      }
    }
    await Promise.all(Array.from(document.images, img => img.decode()));
    await document.fonts.ready;
    for (const sheet of document.querySelectorAll('section')) {
      if (sheet.scrollHeight > sheet.clientHeight || sheet.scrollWidth > sheet.clientWidth ||
          sheet.lastChild.getBoundingClientRect().bottom > sheet.getBoundingClientRect().bottom - 18) {
        throw Error('Shorten or split this step: ' + sheet.querySelector('h2').textContent);
      }
    }
  }, lessons);
  const pdf = await page.pdf({preferCSSPageSize:true, printBackground:true, tagged:true, outline:true});
  await writeFile(output, pdf);
  console.log(output, lessons.reduce((sum, lesson) => sum + lesson.steps.length, 0), 'steps');
} finally {
  await browser.close();
}
