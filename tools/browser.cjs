// Launch a clean local Chromium profile. No browser download is required.
const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright-core');
async function openViewer({discrete=true}={}){
 const win=process.platform==='win32';
 const paths=[process.env.CHROME_PATH];
 if(win)for(const base of [process.env.ProgramFiles,process.env['ProgramFiles(x86)'],process.env.LOCALAPPDATA]){
  if(base)paths.push(path.join(base,'Google/Chrome/Application/chrome.exe'),path.join(base,'Microsoft/Edge/Application/msedge.exe'))
 }
 paths.push('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge','/usr/bin/google-chrome',
  '/usr/bin/chromium','/usr/bin/chromium-browser',chromium.executablePath());
 const executablePath=paths.find(p=>p&&fs.existsSync(p));
 if(!executablePath)throw Error('Set CHROME_PATH to the path of an installed Chrome or Edge browser.');
 const args=['--enable-gpu','--no-first-run','--disable-extensions','--disable-background-timer-throttling',
  '--disable-backgrounding-occluded-windows','--disable-background-networking'];
 if(win)args.push('--use-angle=d3d11');
 if(discrete&&win)args.push('--force_high_performance_gpu');
 return chromium.launch({executablePath,headless:true,args})
}
module.exports={openViewer};
