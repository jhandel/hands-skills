// Offline integration check in a reel workspace with Playwright, Chromium and FFmpeg.
// Run: node tests/training.mjs /path/to/prepared-reel
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join, resolve} from 'node:path';

const scripts = resolve(process.argv[2]);
const tmp = mkdtempSync(join(tmpdir(), 'reel test '));
const run = (bin, ...args) => execFileSync(bin, args, {cwd:tmp, stdio:'pipe'});
const save = data => writeFileSync(join(tmp,'input.json'), JSON.stringify(data));
const guide = () => run(process.execPath, join(scripts,'guide.mjs'), 'input.json', 'guide.pdf');
const video = () => run(process.execPath, join(scripts,'amp-training.mjs'),
  'input.json', 'test.mp4', 'test.srt', 'framed.mp4');

try {
  run('ffmpeg','-v','error','-f','lavfi','-i','color=c=white:s=640x360:d=3',
    '-f','lavfi','-i','sine=frequency=440:duration=3','-c:v','libx264','-c:a','aac','test.mp4');
  run('ffmpeg','-v','error','-i','test.mp4','-frames:v','1','frame.png');
  writeFileSync(join(tmp,'test.srt'),'1\n00:00:00,100 --> 00:00:02,700\nRead the result.\n');
  const step = {at:1,label:'Start',heading:'Read the record',text:'Open Details.',
    alt:'The chosen record is open.',image:'frame.png'};
  const lesson = {title:'Check a request', role:'Reviewer', number:'01', result:'The name matches.',
    intro:['Check a','request'], badge:'frame.png', steps:[step, {...step,at:2,role:'Deputy'}]};
  save([lesson,lesson]);
  guide();
  const pdf = readFileSync(join(tmp,'guide.pdf')).toString('latin1');
  assert.match(pdf, /^%PDF/);
  assert.equal(pdf.match(/\/Type\s*\/Page\b/g).length,4);
  assert.match(pdf, /\/StructTreeRoot/);
  save({...lesson,steps:[{...step,alt:''}]});
  assert.throws(guide,/Missing alt/);
  save({...lesson,steps:[{...step,text:'Too much text. '.repeat(300)}]});
  assert.throws(guide,/Shorten or split/);
  save({...lesson,steps:[step,step]});
  assert.throws(video,/increasing start time/);
  save(lesson);
  video();
  const media = JSON.parse(run('ffprobe','-v','error','-show_streams','-of','json','framed.mp4'));
  const picture = media.streams.find(s => s.codec_type === 'video');
  assert.deepEqual([picture.width,picture.height,picture.codec_name],[1920,1080,'h264']);
  assert.ok(Math.abs(Number(picture.duration)-3) < 0.1);
  assert.ok(media.streams.some(s => s.codec_type === 'audio'));
  console.log('Training exports passed');
} finally {
  rmSync(tmp,{recursive:true,force:true});
}
