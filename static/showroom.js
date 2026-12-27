import * as THREE from './three.module.js';
import { GLTFLoader } from './GLTFLoader.js';

const canvas = document.getElementById('view');
const statusEl = document.getElementById('status');
const itemsEl = document.getElementById('items');
const filesEl = document.getElementById('files');
const dropEl = document.getElementById('drop');
const scene = new THREE.Scene();
scene.background = new THREE.Color('#17101f');
scene.fog = new THREE.Fog('#17101f', 24, 90);
const camera = new THREE.PerspectiveCamera(45, 1, .05, 500);
camera.position.set(10, 8, 14);
const renderer = new THREE.WebGLRenderer({canvas, antialias:false, alpha:false, powerPreference:'low-power'});
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.5));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = false;
scene.add(new THREE.HemisphereLight('#e6dcff','#53415d',2.2));
const key = new THREE.DirectionalLight('#fff0d5',2.1); key.position.set(-8,16,10); scene.add(key);
const fill = new THREE.DirectionalLight('#b58cff',.8); fill.position.set(10,6,-8); scene.add(fill);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(100,100),new THREE.MeshStandardMaterial({color:'#292033',roughness:1}));
floor.rotation.x=-Math.PI/2; floor.position.y=-.035; scene.add(floor);
const grid = new THREE.GridHelper(80,80,'#795b8e','#493752'); grid.position.y=-.02; scene.add(grid);
const loader = new GLTFLoader();
const entries = [];
let yaw=.65, pitch=.38, distance=18, dragging=false, lastX=0,lastY=0, raf=0;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function cameraUpdate(){
 pitch=clamp(pitch,.08,1.35); distance=clamp(distance,2,70);
 camera.position.set(Math.sin(yaw)*Math.cos(pitch)*distance,Math.sin(pitch)*distance,Math.cos(yaw)*Math.cos(pitch)*distance);
 camera.lookAt(0,1.2,0);
}
function resize(){
 const r=canvas.getBoundingClientRect(); const w=Math.max(1,Math.floor(r.width)),h=Math.max(1,Math.floor(r.height));
 renderer.setSize(w,h,false); camera.aspect=w/h; camera.updateProjectionMatrix();
}
function loop(){raf=requestAnimationFrame(loop);renderer.render(scene,camera)}
function say(msg,kind=''){statusEl.textContent=msg;statusEl.className=kind}
function disposeObject(root){
 root.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material){for(const m of (Array.isArray(o.material)?o.material:[o.material])){for(const v of Object.values(m))if(v?.isTexture)v.dispose();m.dispose();}}});
}
function measure(root){
 root.updateMatrixWorld(true);
 const box=new THREE.Box3().setFromObject(root);
 const size=new THREE.Vector3();box.getSize(size);
 let meshes=0,triangles=0,vertices=0;
 root.traverse(o=>{if(o.isMesh){meshes++;const g=o.geometry;if(g){const count=g.index?g.index.count:g.attributes.position?.count||0;triangles+=Math.floor(count/3);vertices+=g.attributes.position?.count||0;}}});
 return {box,size,meshes,triangles,vertices};
}
function renderList(){
 itemsEl.replaceChildren();
 if(!entries.length){const d=document.createElement('div');d.className='item';d.innerHTML='<strong>Nenhum modelo ainda</strong><small>Adicione um GLB para começar a comparação.</small>';itemsEl.append(d);return;}
 entries.forEach((e,i)=>{
  const d=document.createElement('article');d.className='item';
  const title=document.createElement('strong');title.textContent=e.name;
  const info=document.createElement('small');
  info.textContent=`Dimensões: ${e.stats.size.x.toFixed(2)} × ${e.stats.size.y.toFixed(2)} × ${e.stats.size.z.toFixed(2)}\nMeshes: ${e.stats.meshes} · Triângulos: ${e.stats.triangles.toLocaleString('pt-BR')} · Vértices: ${e.stats.vertices.toLocaleString('pt-BR')}\nAnimações: ${e.animations.length}`;
  info.style.whiteSpace='pre-line';
  const btn=document.createElement('button');btn.type='button';btn.textContent='Remover modelo';btn.onclick=()=>removeEntry(i);
  d.append(title,info,btn);itemsEl.append(d);
 });
}
function removeEntry(index){const [e]=entries.splice(index,1);scene.remove(e.group);disposeObject(e.group);renderList();arrange();say('Modelo removido.')}
function arrange(){
 const spacing=5.5;
 const rowCount=Math.ceil(entries.length/4);
 entries.forEach((e,i)=>{
  const col=i%4,row=Math.floor(i/4);
  const itemsInRow=Math.min(4,entries.length-row*4);
  const colCenter=(itemsInRow-1)/2;
  e.group.position.set((col-colCenter)*spacing,0,(row-(rowCount-1)/2)*spacing);
  e.pedestal.position.set(e.group.position.x,0,e.group.position.z);
 });
}
function loadFile(file){
 const isGlb=file.name.toLowerCase().endsWith('.glb');
 const reader=new FileReader();
 reader.onerror=()=>say('Falha ao ler '+file.name,'warn');
 reader.onload=()=>{
  const data=reader.result;
  const done=gltf=>{
   const root=gltf.scene||gltf.scenes?.[0];
   if(!root){say('Arquivo sem cena principal: '+file.name,'warn');return;}
   const stats=measure(root);
   const maxDim=Math.max(stats.size.x,stats.size.y,stats.size.z)||1;
   const scale=3.2/maxDim;
   root.scale.multiplyScalar(scale);
   const center=new THREE.Vector3();stats.box.getCenter(center);
   root.position.sub(center.multiplyScalar(scale));
   root.position.y-=stats.size.y*scale/2;
   const group=new THREE.Group();group.add(root);
   const pedestal=new THREE.Mesh(new THREE.CylinderGeometry(1.7,1.9,.22,8),new THREE.MeshStandardMaterial({color:'#5b3474',metalness:.2,roughness:.65}));
   pedestal.position.y=-.12;group.add(pedestal);
   scene.add(group);
   const entry={name:file.name,group,pedestal,stats,animations:gltf.animations||[]};
   entries.push(entry);arrange();renderList();
   say(`Carregado: ${file.name} · ${stats.triangles.toLocaleString('pt-BR')} triângulos`,'good');
  };
  try{
   if(isGlb)loader.parse(data,'',done,error=>say('Erro no GLB: '+error.message,'warn'));
   else{
    const textData=new TextDecoder().decode(data);
    loader.parse(textData,'',done,error=>say('Erro no GLTF: '+error.message,'warn'));
   }
  }catch(err){say('Não foi possível abrir '+file.name+': '+err.message,'warn')}
 };
 if(isGlb)reader.readAsArrayBuffer(file);else reader.readAsArrayBuffer(file);
}
function addFiles(list){
 const candidates=[...list].filter(f=>/\\.gl(b|tf)$/i.test(f.name));
 if(!candidates.length){say('Nenhum arquivo GLB/GLTF reconhecido.','warn');return;}
 const slots=Math.max(0,12-entries.length);
 const files=candidates.slice(0,slots).filter(f=>f.size<=30*1024*1024);
 const skipped=candidates.length-files.length;
 if(!files.length){say(entries.length>=12?'Limite de 12 modelos atingido. Remova um antes de adicionar outro.':'Arquivos acima de 30 MB ou nenhum espaço disponível.','warn');return;}
 files.forEach(loadFile);
 if(skipped)say(files.length+' arquivo(s) na fila. '+skipped+' ignorado(s): limite de 12 modelos ou 30 MB por arquivo.','warn');
}
filesEl.addEventListener('change',e=>{addFiles(e.target.files);filesEl.value=''});
dropEl.addEventListener('dragover',e=>{e.preventDefault();dropEl.classList.add('over')});
dropEl.addEventListener('dragleave',()=>dropEl.classList.remove('over'));
dropEl.addEventListener('drop',e=>{e.preventDefault();dropEl.classList.remove('over');addFiles(e.dataTransfer.files)});
canvas.addEventListener('pointerdown',e=>{dragging=true;lastX=e.clientX;lastY=e.clientY;canvas.setPointerCapture(e.pointerId)});
canvas.addEventListener('pointermove',e=>{if(!dragging)return;yaw-=(e.clientX-lastX)*.008;pitch+=(e.clientY-lastY)*.006;lastX=e.clientX;lastY=e.clientY;cameraUpdate()});
canvas.addEventListener('pointerup',()=>dragging=false);canvas.addEventListener('pointercancel',()=>dragging=false);
canvas.addEventListener('wheel',e=>{e.preventDefault();distance*=Math.exp(e.deltaY*.001);cameraUpdate()},{passive:false});
document.getElementById('clear').onclick=()=>{while(entries.length)removeEntry(0);say('Showroom limpo.')};
document.getElementById('reset').onclick=()=>{yaw=.65;pitch=.38;distance=18;cameraUpdate()};
window.addEventListener('resize',resize);resize();cameraUpdate();renderList();loop();
window.addEventListener('pagehide',()=>{cancelAnimationFrame(raf);renderer.dispose();});
