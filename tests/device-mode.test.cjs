const test=require("node:test");
const assert=require("node:assert/strict");
const {detect}=require("../static/device-mode.js");

test("mobile Android UA selects controller",()=>{
  const r=detect({userAgent:"Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36",screenWidth:412,screenHeight:915});
  assert.equal(r.mode,"controller");
});
test("Android phone without Mobile token uses compact touch screen",()=>{
  const r=detect({userAgent:"Mozilla/5.0 (Linux; Android 14; moto g86 5G) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",maxTouchPoints:5,coarsePointer:true,screenWidth:393,screenHeight:873});
  assert.equal(r.mode,"controller");
});
test("Android TV with large screen remains console",()=>{
  const r=detect({userAgent:"Mozilla/5.0 (Linux; Android 12; Android TV) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",maxTouchPoints:1,coarsePointer:true,screenWidth:1920,screenHeight:1080});
  assert.equal(r.mode,"console");
});
test("desktop remains console",()=>{
  assert.equal(detect({userAgent:"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0",screenWidth:1920,screenHeight:1080}).mode,"console");
});
test("explicit URL mode overrides automatic detection",()=>{
  assert.equal(detect({search:"?mode=console",userAgent:"iPhone",screenWidth:390,screenHeight:844}).mode,"console");
  assert.equal(detect({search:"?mode=controller",userAgent:"Windows",screenWidth:1920,screenHeight:1080}).mode,"controller");
});
test("redesigned hub includes room code, QR, player list and mobile controller",()=>{
  const html=require("node:fs").readFileSync(require("node:path").join(__dirname,"..","index.html"),"utf8");
  assert.match(html,/id="roomCode"/);
  assert.match(html,/id="qrImage"/);
  assert.match(html,/id="playerList"/);
  assert.match(html,/params.get\('mode'\)==='controller'/);
  assert.match(html,/new Peer\('pph-'\+room/);
  assert.match(html,/data-key/);
});
test("lobby controls are wired to actions",()=>{
  const html=require("node:fs").readFileSync(require("node:path").join(__dirname,"..","index.html"),"utf8");
  assert.match(html,/\$\('startBtn'\)\.addEventListener\('click'/);
  assert.match(html,/\$\('cancelBtn'\)\.addEventListener\('click'/);
  assert.match(html,/\$\('newRoomBtn'\)\.addEventListener\('click'/);
  assert.match(html,/document\.querySelectorAll\('\[data-game\]'\)/);
});

test("starting Veinha vs Bebes launches the game and transfers the same room to phones",()=>{
  const fs=require("node:fs"),path=require("node:path");
  const hub=fs.readFileSync(path.join(__dirname,"..","index.html"),"utf8");
  const game=fs.readFileSync(path.join(__dirname,"..","veinha-vs-bebes.html"),"utf8");
  assert.match(hub,/veinha-vs-bebes\.html\?host=1&room=/);
  assert.match(hub,/u\.searchParams\.set\('controller','1'\)/);
  assert.match(hub,/type==='started'/);
  assert.match(game,/get\('room'\)\|\|randomCode\(\)/);
});
