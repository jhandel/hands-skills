// Frame a timed, uncropped desktop cut using the same steps as guide.mjs.
import {copyFile, mkdtemp, readFile, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {dirname, join, resolve} from 'node:path';
import {execFileSync} from 'node:child_process';
import {launch} from './browser.mjs';

const [source, movie, srt, output] = process.argv.slice(2);
if (!output || !output.toLowerCase().endsWith('.mp4')) {
  throw Error('Usage: node amp-training.mjs lesson.json clean.mp4 timed.srt finished.mp4');
}
const {steps, badge, intro, number, role} = JSON.parse(await readFile(source, 'utf8'));
const duration = Number(execFileSync('ffprobe', [
  '-v','error','-show_entries','format=duration','-of','csv=p=0',movie
]));
if (!(duration > 0) || !Array.isArray(steps) || !steps.length || steps.length > 10 ||
    !Array.isArray(intro) || intro.length !== 2 || !badge || !role || !number) {
  throw Error('Expected a two-line intro, badge, role, lesson number and 1–10 steps');
}
let previous = 0;
for (const step of steps) {
  if (!step.label || !Number.isFinite(step.at) || step.at <= previous || step.at >= duration) {
    throw Error('Each step needs a short label and an increasing start time in seconds after the intro');
  }
  previous = step.at;
}
const logo = await readFile(resolve(dirname(source), badge), 'base64');
const folder = await mkdtemp(join(tmpdir(), 'amp-training-'));
try {
  const browser = await launch({headless:true});
  try {
    const page = await browser.newPage({viewport:{width:1920, height:1080}});
    await page.context().setOffline(true);
    await page.setContent('<style>body{margin:0}</style><canvas width="1920" height="1080"></canvas>');
    const list = [];
    // Only the chapter backgrounds are static. FFmpeg keeps the screen and audio continuous.
    for (let index = -1; index < steps.length; index++) {
      await page.evaluate(async ({index, logo, steps, intro, number, role, duration}) => {
        const ctx = document.querySelector('canvas').getContext('2d');
        const badge = new Image();
        badge.src = 'data:image/png;base64,' + logo;
        await badge.decode();
        const gold = '#ffbd18', paper = '#fcf9ef', mint = '#96d9ca';
        const bg = ctx.createLinearGradient(0,0,370,1120);
        bg.addColorStop(0,'#172f39');
        bg.addColorStop(.64,'#09202b');
        bg.addColorStop(1,'#05131c');
        function box(x,y,w,h,color) {
          ctx.fillStyle = color;
          ctx.fillRect(x,y,w,h);
        }
        function text(value,x,y,width,font,color) {
          ctx.font = font;
          ctx.fillStyle = color;
          if (ctx.measureText(value).width > width * 1.2) throw Error('Shorten label: ' + value);
          ctx.fillText(value,x,y,width);
        }
        box(0,0,1920,1080,bg);
        if (index < 0) {
          ctx.drawImage(badge,56,92,143,143);
          text('AMP',224,177,310,'bold 86px Ubuntu',paper);
          text('TRAINING   /   ' + number,226,226,355,'bold 29px Ubuntu',mint);
          text(intro[0],52,440,545,'83px P052',paper);
          text(intro[1],52,546,545,'italic 91px P052',gold);
          box(58,615,102,5,gold);
          text(role,58,703,520,'42px Ubuntu',paper);
          text('Ansteorra',58,761,520,'36px Ubuntu',mint);
        } else {
          ctx.drawImage(badge,22,25,95,95);
          text('AMP',135,74,160,'bold 49px Ubuntu',paper);
          text('TRAINING  /  ' + number,138,111,175,'bold 21px Ubuntu',mint);
          box(21,145,282,56,'#96d9ca24');
          const currentRole = (steps[index].role || role).toUpperCase();
          text(currentRole,38,181,250,'bold 26px Ubuntu',mint);
          text('STEPS',31,266,240,'bold 22px Ubuntu',mint);
          const gap = Math.min(76,575 / Math.max(steps.length - 1,1));
          box(47,318,2,gap*(steps.length-1),'#8ca8ad');
          box(47,318,3,gap*index,gold);
          steps.forEach(({label},i) => {
            const y = 318 + gap*i;
            const active = index === i;
            if (active) box(19,y-26,286,52,'#ffbd1828');
            ctx.beginPath();
            ctx.arc(48,y,active ? 12 : 8,0,Math.PI*2);
            ctx.fillStyle = i < index ? gold : '#071924';
            ctx.fill();
            ctx.strokeStyle = i <= index ? gold : '#abc1c4';
            ctx.lineWidth = active ? 5 : 2;
            ctx.stroke();
            text(label,76,y+9,221,(active ? 'bold ' : '')+'27px Ubuntu',active ? gold : paper);
          });
        }
        box(22,942,1877,2,'#597074');
        const seconds = Math.floor(duration);
        text('/  '+Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0'),
          112,1032,115,'24px Ubuntu','#b3c6cb');
      }, {index,logo,steps,intro,number,role,duration});
      const file = (index + 1) + '.png';
      await page.screenshot({path:join(folder,file)});
      const length = (steps[index+1]?.at ?? duration) - (steps[index]?.at ?? 0);
      list.push("file '" + file + "'", 'duration ' + length.toFixed(4));
    }
    list.push("file '" + steps.length + ".png'");
    await writeFile(join(folder,'frames.txt'),list.join('\n')+'\n');
  } finally {
    await browser.close();
  }
  await copyFile(srt, join(folder,'timed.srt'));
  const cut = steps[0].at;
  const captions = 'FontName=Ubuntu,FontSize=13,Outline=0.6,Shadow=0.3,MarginL=48,MarginR=14,MarginV=5';
  const filter = [
    '[0:v]fps=24,setsar=1,split[small][big]',
    '[small]scale=1260:916:force_original_aspect_ratio=decrease:force_divisible_by=2[opening]',
    '[big]scale=1576:916:force_original_aspect_ratio=decrease:force_divisible_by=2[screen]',
    '[1:v]fps=24[bg]',
    "[bg][opening]overlay=x=640:y=(954-h)/2:enable='lt(t,"+cut+")'[first]",
    "[first][screen]overlay=x=324:y=(954-h)/2:enable='gte(t,"+cut+")'[main]",
    'color=0xffbd18:s=1878x4:r=24[bar]',
    '[main][bar]overlay=x=-1856+1878*t/'+duration+':y=942:shortest=1,' +
      String.raw`drawtext=font=Ubuntu:fontsize=26:fontcolor=0xffbd18:x=28:y=1010:text='%{eif\:trunc(t/60)\:d}\:%{eif\:mod(trunc(t)\,60)\:d\:2}',` +
      "subtitles=timed.srt:force_style='"+captions+"',format=yuv420p[out]"
  ].join(';');
  execFileSync('ffmpeg', ['-nostdin','-v','error','-n','-i',resolve(movie),
    '-f','concat','-i','frames.txt','-filter_complex',filter,'-map','[out]','-map','0:a?',
    '-t',String(duration),'-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac',
    '-movflags','+faststart',resolve(output)], {cwd:folder,stdio:'inherit'});
} finally {
  await rm(folder, {recursive:true,force:true});
}
