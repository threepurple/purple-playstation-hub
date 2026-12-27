import * as THREE from './three.module.js';

let scenes = [];
let sharedRenderer = null;
let sharedScene = null;
let renderFrameId = null;
const bodyParts = new Map();
let lastPlayers = [];
let localPlayerNumber = 1;
let lastRenderAt = 0;

function material(color, roughness = 0.9) { return new THREE.MeshStandardMaterial({ color, roughness }); }
const boxGeometries = new Map();
const mats = {
  ground: material('#78705b'), road: material('#827763'), grass: material('#586c4e'),
  wall: [material('#9b876c'), material('#786958'), material('#aa977b')], roof: material('#4e4744'),
  wood: material('#5d4937'), glass: material('#657880'), uniform: [material('#49533e'), material('#4f5b43'), material('#555744'), material('#435043')],
  skin: material('#bd9b78'), boot: material('#332f2b'), gun: material('#393632'), metal: material('#565752'),
  crate: material('#6d573b'), tent: material('#77775f'),
};

function box(parent, size, pos, mat, cast = true) {
  const key = size.map(v => Number(v).toFixed(3)).join(',');
  let geometry = boxGeometries.get(key);
  if (!geometry) { geometry = new THREE.BoxGeometry(...size); boxGeometries.set(key, geometry); }
  const mesh = new THREE.Mesh(geometry, mat);
  mesh.position.set(...pos); mesh.castShadow = cast; mesh.receiveShadow = true; parent.add(mesh); return mesh;
}
function buildHouse(scene, x, z, scale, style) {
  const root = new THREE.Group(); root.position.set(x, 0, z); root.scale.setScalar(scale); scene.add(root);
  const width = 5 + (style % 2) * 1.1, depth = 4.5, height = 3.2 + (style % 3) * 1.1;
  box(root, [width, height, depth], [0, height / 2, 0], mats.wall[style % mats.wall.length]);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(width * .83, 2.2, 4), mats.roof);
  roof.position.y = height + 1; roof.rotation.y = Math.PI / 4; roof.scale.z = .88; roof.castShadow = true; root.add(roof);
  for (const side of [-1, 1]) {
    const wx = side * width * .26;
    box(root, [.72, .95, .08], [wx, height * .62, depth / 2 + .05], mats.glass, false);
    box(root, [.09, 1.12, .12], [wx, height * .62, depth / 2 + .11], mats.wood, false);
    box(root, [.9, .09, .12], [wx, height * .62, depth / 2 + .11], mats.wood, false);
  }
  box(root, [1.05, 2.05, .12], [0, 1.02, depth / 2 + .07], mats.wood, false);
  for(let floor=1;floor<Math.ceil(height/3.3);floor++){
    const fy=Math.min(height-.55,floor*3.05);
    for(const side of [-1,1]) box(root,[.68,.86,.08],[side*width*.26,fy,depth/2+.055],mats.glass,false);
    box(root,[width+.16,.12,depth+.12],[0,fy-1.15,0],mats.wood,false);
  }
  return root;
}
function buildTree(scene, x, z, s) {
  const group = new THREE.Group(); group.position.set(x, 0, z); scene.add(group);
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(.22 * s, .38 * s, 2.5 * s, 6), mats.wood); trunk.position.y = 1.25 * s; trunk.castShadow = true; group.add(trunk);
  for (let i = 0; i < 3; i++) {
    const crown = new THREE.Mesh(new THREE.IcosahedronGeometry((1.4 - i * .18) * s, 0), [mats.grass, mats.uniform[0], mats.wall[0]][i]);
    crown.position.set(0, (2.5 + i * .68) * s, 0); crown.scale.y = .82; crown.castShadow = true; group.add(crown);
  }
}
function buildSoldier(scene, player) {
  const root = new THREE.Group(); root.userData.playerNumber = player.number; scene.add(root);
  const uniform = mats.uniform[(player.number - 1) % mats.uniform.length];
  const torso = new THREE.Mesh(new THREE.BoxGeometry(.82, 1.12, .48), uniform); torso.position.y = 1.65; torso.castShadow = true; root.add(torso);
  const pack = new THREE.Mesh(new THREE.BoxGeometry(.62, .82, .28), mats.wood); pack.position.set(0, 1.76, -.34); pack.castShadow = true; root.add(pack);
  const head = new THREE.Mesh(new THREE.SphereGeometry(.3, 10, 8), mats.skin); head.position.y = 2.42; head.castShadow = true; root.add(head);
  const helmet = new THREE.Mesh(new THREE.SphereGeometry(.34, 10, 6, 0, Math.PI * 2, 0, Math.PI * .53), material('#555a47')); helmet.position.y = 2.57; helmet.castShadow = true; root.add(helmet);
  const arms = [], legs = [];
  for (const side of [-1, 1]) {
    const armPivot = new THREE.Group(); armPivot.position.set(side * .55, 2.02, .02); root.add(armPivot);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(.28, .88, .3), uniform); arm.position.y = -.37; arm.castShadow = true; armPivot.add(arm); arms.push(armPivot);
    const legPivot = new THREE.Group(); legPivot.position.set(side * .22, 1.15, 0); root.add(legPivot);
    const leg = new THREE.Mesh(new THREE.BoxGeometry(.34, .95, .38), uniform); leg.position.y = -.44; leg.castShadow = true; legPivot.add(leg);
    const boot = new THREE.Mesh(new THREE.BoxGeometry(.38, .22, .58), mats.boot); boot.position.set(0, -.87, .08); legPivot.add(boot); legs.push(legPivot);
  }
  const rifle = new THREE.Group(); rifle.position.set(.18, 1.86, .35); rifle.rotation.x = -.08; root.add(rifle);
  box(rifle, [.12, .14, 1.32], [0, 0, .35], mats.gun, false); box(rifle, [.16, .22, .32], [0, -.12, -.22], mats.wood, false);
  box(rifle, [.035, .035, .38], [0, .095, .48], mats.metal, false);
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(.68, 16), new THREE.MeshBasicMaterial({ color: '#15140f', transparent: true, opacity: .3 })); shadow.rotation.x = -Math.PI / 2; shadow.position.y = .025; root.add(shadow);
  const tag = new THREE.Sprite(new THREE.SpriteMaterial({ color: player.number === 1 ? '#f3c45f' : '#e5d7b0' })); tag.scale.set(.25, .25, 1); tag.position.set(0, 3.1, 0); root.add(tag);
  bodyParts.set(player.number, { root, torso, arms, legs, rifle }); return root;
}
function makeScene(canvas) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#b6a98d'); scene.fog = new THREE.Fog('#b6a98d', 40, 140);
  const camera = new THREE.PerspectiveCamera(67, 1, .1, 180);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.35)); renderer.shadowMap.enabled = false; renderer.outputColorSpace = THREE.SRGBColorSpace;
  scene.add(new THREE.HemisphereLight('#d8d8d0', '#514739', 2.1));
  const sun = new THREE.DirectionalLight('#ffe0a3', 2.4); sun.position.set(-18, 34, 20); scene.add(sun);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(150, 150), mats.ground); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  for (let i = -4; i <= 4; i++) {
    box(scene, [7.8, .12, 150], [i * 9, .07, 0], i === 0 ? mats.road : mats.grass, false);
    box(scene, [150, .12, 7.8], [0, .08, i * 9], mats.grass, false);
  }
  const roadLine = material('#c7b48c');
  box(scene,[.12,.03,130],[0,.15,0],roadLine,false);
  for(let z=-62;z<65;z+=5) box(scene,[.16,.04,2.5],[0,.17,z],mats.wall[0],false);
  const houses = [[-18,-19,1,0],[-18,-7,.82,1],[-18,16,1.08,2],[18,-20,.92,2],[19,-5,1.1,0],[18,18,.9,1],[-5,-31,.75,1],[7,31,1.2,2]];
  houses.forEach(([x,z,s,t]) => buildHouse(scene,x,z,s,t));
  const poleMat=material('#554c40');for(const [x,z] of [[-10,-24],[10,-24],[-10,24],[10,24]]){box(scene,[.18,4,.18],[x,2,z],poleMat,false);const lamp=new THREE.Mesh(new THREE.BoxGeometry(.8,.25,.6),material('#e7d1a2'));lamp.position.set(x,3.8,z);scene.add(lamp)}
  for (let i = 0; i < 18; i++) { const side = i % 2 ? -1 : 1; buildTree(scene, side * (27 + (i % 4) * 4), -31 + i * 3.8, .8 + (i % 3) * .14); }
  for (let i = 0; i < 8; i++) {
    const crate = new THREE.Group(); crate.position.set(-6 + (i % 4) * 4, 0, -4 + Math.floor(i / 4) * 5); scene.add(crate);
    box(crate,[1.35,.9,1.1],[0,.45,0],mats.crate); box(crate,[1.4,.08,.09],[0,.45,.57],mats.wood,false); box(crate,[.08,.95,1.15],[0,.45,0],mats.wood,false);
  }
  const fenceMat = mats.wood;
  for (let i = 0; i < 18; i++) { const x = -22 + i * 2.6; box(scene,[.12,1.2,.12],[x,.6,25],fenceMat,false); }
  box(scene,[48,.1,.12],[0,.68,25],fenceMat,false);
  return { scene, camera, renderer, player: null, lastWidth: 0, lastHeight: 0 };
}
function syncCharacters(players) {
  const scene = sharedScene; if (!scene) return;
  const alive = new Set(players.map(p => p.number));
  for (const [id, part] of bodyParts) if (!alive.has(id)) { part.root.parent.remove(part.root); bodyParts.delete(id); }
  for (const p of players) if (!bodyParts.has(p.number)) buildSoldier(scene, p);
  for (const p of players) {
    const part = bodyParts.get(p.number); if (!part) continue;
    const pos = p.position || { x: 50, y: 50 };
    part.root.position.set((pos.x - 50) * .55, 0, (pos.y - 50) * .55);
    part.root.rotation.y = Math.PI + (p.view_yaw || 0);
    const iv = p.input || { x: 0, y: 0, buttons: [] };
    const moving = Math.hypot(iv.x || 0, iv.y || 0) > .12;
    const swing = moving ? Math.sin(performance.now() * .012 + p.number) * .52 : 0;
    part.legs[0].rotation.x = swing; part.legs[1].rotation.x = -swing;
    part.arms[0].rotation.x = -swing * .48; part.arms[1].rotation.x = swing * .48;
  }
}
function cameraFor(view, player) {
  const pos = player?.position || { x: 50, y: 50 };
  const target = new THREE.Vector3((pos.x - 50) * .55, 1.35, (pos.y - 50) * .55);
  if (view.phone && view.manualYaw === undefined) view.manualYaw = player?.view_yaw || 0;
  const yaw = view.phone ? (view.manualYaw ?? 0) : (player?.view_yaw || 0);
  const direction = new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw));
  if (view.phone) {
    view.camera.position.copy(target).add(new THREE.Vector3(0, 1.42, 0));
    view.camera.rotation.y = view.manualYaw ?? yaw;
    view.camera.rotation.x = view.pitch || 0;
  } else {
    view.camera.position.copy(target).add(new THREE.Vector3(0, 3.4, 0)).add(direction.clone().multiplyScalar(-7));
    view.camera.lookAt(target.clone().add(direction.multiplyScalar(5)));
  }
}
function frame(time) {
  renderFrameId = requestAnimationFrame(frame);
  if (!sharedRenderer || !scenes.length || time - lastRenderAt < 33) return;
  lastRenderAt = time;
  const players = lastPlayers; syncCharacters(players);
  const canvas = scenes[0].canvas;
  const rect = canvas.getBoundingClientRect();
  const width = Math.max(1, Math.floor(rect.width)), height = Math.max(1, Math.floor(rect.height));
  if (!width || !height || canvas.clientWidth === 0) return;
  const resized = width !== scenes[0].lastWidth || height !== scenes[0].lastHeight;
  if (resized) {
    sharedRenderer.setSize(width, height, false);
    for (const view of scenes) { view.lastWidth = width; view.lastHeight = height; }
  }
  const buffer = sharedRenderer.getDrawingBufferSize(new THREE.Vector2());
  const bw = Math.floor(buffer.x), bh = Math.floor(buffer.y);
  sharedRenderer.setScissorTest(true);
  for (const view of scenes) {
    const player = view.phone ? (players.find(p => p.number === localPlayerNumber && p.connected && p.number >= 5) || null) : (players.find(p => p.number === view.playerNumber && p.connected && p.number <= 4) || null);
    view.player = player;
    let vx = 0, vy = 0, vw = bw, vh = bh;
    if (view.quadrant >= 0) {
      const halfW = Math.floor(bw / 2), halfH = Math.floor(bh / 2);
      vw = view.quadrant % 2 === 0 ? halfW : bw - halfW;
      vh = view.quadrant < 2 ? bh - halfH : halfH;
      vx = view.quadrant % 2 === 0 ? 0 : halfW;
      vy = view.quadrant < 2 ? halfH : 0;
    }
    sharedRenderer.setViewport(vx, vy, vw, vh);
    sharedRenderer.setScissor(vx, vy, vw, vh);
    sharedRenderer.clear(true, true, true);
    if (!player) continue;
    view.camera.aspect = vw / Math.max(1, vh);
    view.camera.updateProjectionMatrix();
    cameraFor(view, player);
    sharedRenderer.render(sharedScene, view.camera);
  }
  sharedRenderer.setScissorTest(false);
}
function init(mode = 'console') {
  if (renderFrameId !== null) cancelAnimationFrame(renderFrameId);
  if (sharedRenderer) sharedRenderer.dispose();
  scenes = []; sharedRenderer = null; sharedScene = null; bodyParts.clear(); boxGeometries.clear();
  const canvas = document.getElementById(mode === 'controller' ? 'phone3d' : 'quadCanvas');
  if (!canvas) return;
  const base = makeScene(canvas);
  sharedScene = base.scene; sharedRenderer = base.renderer;
  sharedRenderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, mode === 'controller' ? 1 : 1.05));
  sharedRenderer.autoClear = false;
  if (mode === 'controller') {
    const camera = new THREE.PerspectiveCamera(75, 1, .1, 180); camera.rotation.order = 'YXZ';
    scenes.push({ canvas, scene: sharedScene, camera, renderer: sharedRenderer, playerNumber: -1, quadrant: -1, phone: true, manualYaw: 0, pitch: 0, lastWidth: 0, lastHeight: 0 });
  } else {
    for (let n = 1; n <= 4; n++) scenes.push({ canvas, scene: sharedScene, camera: new THREE.PerspectiveCamera(67, 1, .1, 180), renderer: sharedRenderer, playerNumber: n, quadrant: n - 1, phone: false, lastWidth: 0, lastHeight: 0 });
  }
  renderFrameId = requestAnimationFrame(frame);
}
window.Purple3D = { initFor(mode) { if (!sharedRenderer) init(mode); }, update(players, playerNumber) { lastPlayers = players || []; if (playerNumber) localPlayerNumber = playerNumber; }, look(deltaX, deltaY = 0) { const view = scenes.find(v => v.phone); if (!view) return; view.manualYaw = (view.manualYaw || 0) + deltaX * .008; view.pitch = Math.max(-.45, Math.min(.45, (view.pitch || 0) + deltaY * .006)); }, shutdown() { if (renderFrameId !== null) cancelAnimationFrame(renderFrameId); renderFrameId = null; if (sharedRenderer) sharedRenderer.dispose(); sharedRenderer = null; sharedScene = null; scenes = []; bodyParts.clear(); boxGeometries.clear(); lastPlayers = []; } };
window.dispatchEvent(new Event('purple3dready'));

