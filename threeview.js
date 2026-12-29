/**
 * WorldWalk viewer, adapted from Deeps-Touch/splat-atlas scene.js.
 * Only the compact scene layer is fetched. Both Spark and GLTFLoader are lazy.
 * mount(host, modelRecord, onProgress, abortSignal, onManual) → scene controls.
 */
import * as THREE from 'three';
import { OrbitControls } from './vendor/atlas/OrbitControls.js';
import { attachWalk } from './vendor/atlas/walk.js';

async function readFile(path, expected, notify, signal) {
  const response = await fetch(path, { signal });
  if (!response.ok) throw new Error('无法载入场景资源 HTTP ' + response.status);
  // Pages may gzip binary files. Fetch returns decoded bytes but Content-Length
  // measures the encoded response, so only use it for identity transfers.
  const coding = response.headers.get('Content-Encoding');
  const transfer = !coding || coding === 'identity' ? Number(response.headers.get('Content-Length')) : 0;
  const total = expected || transfer || 0;
  if (!total || !response.body) {
    const data = new Uint8Array(await response.arrayBuffer());
    notify(data.length, data.length);
    return data;
  }
  const bytes = new Uint8Array(total);
  const reader = response.body.getReader();
  let loaded = 0;
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    if (loaded + value.length > total) throw new Error('场景大小与清单不符');
    bytes.set(value, loaded);
    loaded += value.length;
    notify(loaded, total);
  }
  if (loaded !== total) throw new Error('场景文件下载不完整');
  return bytes;
}

function releaseGLTF(mesh) {
  const textures = new Set();
  mesh?.traverse(node => {
    node.geometry?.dispose();
    for (const material of [node.material].flat()) {
      if (!material) continue;
      for (const value of Object.values(material)) if (value?.isTexture) textures.add(value);
      material.dispose();
    }
  });
  for (const texture of textures) {
    texture.image?.close?.();
    texture.dispose();
  }
}

export async function mount(host, item, notify = () => {}, parentSignal, onManual = () => {}) {
  parentSignal?.throwIfAborted();
  if (!item || !['splat','model'].includes(item.type)) throw new Error('无效的三维场景');
  const model = item.type === 'model';
  const source = item.lite || item.src;
  const scope = new AbortController();
  const { signal } = scope;
  const renderer = new THREE.WebGLRenderer({ alpha:false, antialias:model });
  const canvas = renderer.domElement;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(item.bg || 0x131415);
  const camera = new THREE.PerspectiveCamera(item.fov || 48, 1, item.walk ? .055 : .003, 3000);
  camera.up.fromArray(item.up || [0,1,0]).normalize();
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = .095;
  controls.rotateSpeed = .58;
  controls.panSpeed = .8;
  const focus = new THREE.Vector3().fromArray(item.target || [0,0,0]);
  let views = item.views || [];
  let walk, spark, mesh, skyDome, frame, move;
  let dirty = true, last = 0;
  const refresh = () => { dirty = true; };
  function resize() {
    const w = host.clientWidth || 1, h = host.clientHeight || 1;
    renderer.setPixelRatio(Math.min(devicePixelRatio, model ? 1.7 : 1.25, Math.sqrt((model ? 2400000 : 1150000)/(w*h))));
    renderer.setSize(w, h, false);
    camera.aspect = w/h;
    if (!walk?.active) camera.fov = (item.fov || 48) + (camera.aspect < .8 ? 11 : 0);
    camera.updateProjectionMatrix();
    refresh();
  }
  const observer = new ResizeObserver(resize);
  function dispose() {
    if (signal.aborted) return;
    scope.abort();
    parentSignal?.removeEventListener('abort', dispose);
    cancelAnimationFrame(frame);
    observer.disconnect();
    controls.dispose();
    if (model) releaseGLTF(mesh);
    else mesh?.dispose();
    skyDome?.geometry.dispose();
    skyDome?.material.map.dispose();
    skyDome?.material.dispose();
    spark?.dispose();
    renderer.dispose();
    canvas.remove();
    host.classList.remove('ww3d');
    renderer.forceContextLoss();
  }
  parentSignal?.addEventListener('abort', dispose, { once:true });

  function view(index = 0, immediate = false) {
    const preset = views[index];
    if (!preset || signal.aborted) return;
    if (walk?.active) walk.toggle(false);
    const eye = new THREE.Vector3().fromArray(preset.eye);
    const target = preset.target ? new THREE.Vector3().fromArray(preset.target) : focus.clone();
    if (immediate) {
      camera.position.copy(eye);
      controls.target.copy(target);
      controls.update();
      move = null;
    } else {
      move = { eye, target, from:camera.position.clone(), at:controls.target.clone(), start:performance.now() };
    }
    refresh();
  }
  function setMode(mode) {
    controls.autoRotate = mode === 'turn';
    controls.autoRotateSpeed = .85;
    move = null;
    refresh();
  }
  function adjust(factor) {
    if (walk?.active || signal.aborted) return;
    camera.position.sub(controls.target).multiplyScalar(factor).add(controls.target);
    controls.update();
    refresh();
  }
  function tick(time) {
    if (signal.aborted) return;
    frame = requestAnimationFrame(tick);
    if (document.hidden) return;
    const delta = Math.min(.06, (time-last)/1000);
    last = time;
    if (walk?.active) move = null;
    if (move) {
      let t = Math.min(1, Math.max(0, (time - move.start)/720));
      t = t*t*(3-2*t);
      camera.position.lerpVectors(move.from, move.eye, t);
      controls.target.lerpVectors(move.at, move.target, t);
      if (t === 1) move = null;
      refresh();
    }
    if (item.arc && controls.autoRotate) {
      if (controls.getAzimuthalAngle() <= -.86) controls.autoRotateSpeed = -.85;
      if (controls.getAzimuthalAngle() >=  .86) controls.autoRotateSpeed =  .85;
    }
    if ((walk?.active ? walk.advance(delta) : controls.update(delta)) || dirty) {
      skyDome?.position.copy(camera.position);
      dirty = false;
      renderer.render(scene, camera);
    }
  }

  try {
    host.classList.add('ww3d');
    host.append(canvas);
    resize();
    observer.observe(host);
    const module = model ? import('./vendor/atlas/GLTFLoader.js') : import('./vendor/atlas/spark.module.min.js');
    const config = typeof item.walk === 'string'
      ? fetch(item.walk, { signal }).then(response => {
          if (!response.ok) throw new Error('无法加载步行范围');
          return response.json();
        }) : item.walk;
    const [loader, bytes, walkConfig] = await Promise.all([
      module,
      readFile(source, item.lite ? item.liteBytes : item.srcBytes, notify, signal),
      config
    ]);
    signal.throwIfAborted();
    if (model) {
      const gltf = await new loader.GLTFLoader().parseAsync(bytes.buffer, new URL('.', new URL(source, document.baseURI)).href);
      mesh = gltf.scene;
      if (signal.aborted) releaseGLTF(mesh);
      signal.throwIfAborted();
      const key = new THREE.DirectionalLight(0xfff5e6, item.sun ?? 1.8);
      key.position.set(8,14,8);
      scene.add(new THREE.HemisphereLight(0xfff9f4, 0xe9e5e0, item.light ?? 2.2), key);
    } else {
      spark = new loader.SparkRenderer({ renderer, onDirty:refresh, enableLod:false, minSortIntervalMs:35 });
      scene.add(spark);
      const fileName = source.split('?')[0];
      const ext = fileName.split('.').pop().toLowerCase();
      const splat = new loader.SplatMesh({
        fileBytes:bytes, fileName, fileType:ext === 'sog' ? 'pcsogszip' : ext,
        raycastable:false, lod:false
      });
      try {
        await splat.initialized;
        signal.throwIfAborted();
      } catch (error) {
        splat.dispose();
        throw error;
      }
      mesh = splat;
    }
    const transform = item.transform;
    if (transform) {
      if (transform.quat) mesh.quaternion.fromArray(transform.quat);
      else if (transform.rotate) mesh.rotation.fromArray(transform.rotate);
      if (transform.scale) mesh.scale.setScalar(transform.scale);
      if (transform.position) mesh.position.fromArray(transform.position);
    }
    if (!views.length) {
      const box = model ? new THREE.Box3().setFromObject(mesh) : mesh.getBoundingBox(true);
      box.getCenter(focus);
      const span = box.getSize(new THREE.Vector3()).length();
      views = [{ name:'初始', eye:focus.clone().add(new THREE.Vector3(0,0,span*.72 || 2)).toArray() }];
    }
    const distance = focus.distanceTo(new THREE.Vector3().fromArray(views[0].eye));
    controls.minDistance = distance * (model ? .04 : .08);
    controls.maxDistance = distance * (model ? 4 : 5);
    if (item.arc) {
      // A front-only survey should never rotate behind its capture arc.
      controls.minAzimuthAngle = -.87;
      controls.maxAzimuthAngle = .87;
      controls.minPolarAngle = .87;
      controls.maxPolarAngle = 1.68;
      controls.minDistance = 13;
      controls.maxDistance = 45;
      controls.enablePan = false;
    }
    scene.add(mesh);
    if (item.sky) {
      new THREE.TextureLoader().load(item.sky, tex => {
        if (signal.aborted) return tex.dispose();
        tex.colorSpace = THREE.SRGBColorSpace;
        skyDome = new THREE.Mesh(
          new THREE.SphereGeometry(750,80,54).scale(-1,1,1),
          new THREE.MeshBasicMaterial({ map:tex, side:THREE.DoubleSide, depthWrite:false })
        );
        skyDome.rotation.y = item.skyYaw ?? -Math.PI/2;
        skyDome.renderOrder = -100;
        scene.add(skyDome);
        refresh();
      });
    }
    controls.addEventListener('change', refresh);
    controls.addEventListener('start', () => {
      setMode('orbit');
      onManual();
    });
    if (walkConfig) {
      walk = attachWalk({
        root:host, camera, controls, canvas, refresh, config:walkConfig, signal,
        leave:() => { resize(); view(0,true); }
      });
    }
    view(0,true);
    tick(performance.now());
    return { walk, view, setMode, adjust, dispose, canvas, camera, controls, refresh };
  } catch (error) {
    dispose();
    throw error;
  }
}
