// Open a visible browser so the PERSON signs in (test account), then save the session for record.mjs:
//   node save-login.mjs https://app.example.org/login state.json      → then: node record.mjs --state=state.json
// Claude never types the password; the person does, in the window this opens. Keep state.json out of git.
import {launch} from './browser.mjs';import readline from 'node:readline/promises';
const [url,out='state.json']=process.argv.slice(2);if(!url){console.error('usage: node save-login.mjs URL [state.json]');process.exit(1);}
const b=await launch({headless:false}),c=await b.newContext(),p=await c.newPage();await p.goto(url);
if(process.stdin.isTTY){await readline.createInterface({input:process.stdin,output:process.stdout}).question('Sign in in the browser window, then press Enter here… ');}
else{// No terminal to press Enter in (Claude ran this): save every 2 s until the person closes the window.
  console.log('Sign in in the browser window, then close it.');let open=true;p.on('close',()=>open=false);b.on('disconnected',()=>open=false);
  while(open){await c.storageState({path:out}).catch(()=>{});await new Promise(r=>setTimeout(r,2000));}console.log('saved',out);process.exit(0);}
await c.storageState({path:out});console.log('saved',out);await b.close();
