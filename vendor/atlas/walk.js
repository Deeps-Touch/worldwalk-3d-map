/* Walking and collision math adapted from Deeps-Touch/splat-atlas/walk.js.
   Coordinates are in metres with +Y up. The walk mesh is an approximation. */
import { Vector3 } from 'three';

export function attachWalk({ root, camera, controls, canvas, refresh, config, signal, leave }) {
  const feet = new Vector3(), gaze = new Vector3(), saved = new Vector3();
  const keys = new Set(), bins = new Map();
  const {
    eyeHeight = 1.63, step = .245, groundY = 0, bounds = [-18, -18, 18, 18],
    boxes = [], spawn, look
  } = config;
  const radius = .2;
  // Only test obstacles in the nearby three-metre cell.
  for (const [x, z, w, d, y, yaw = 0, y0 = groundY] of boxes) {
    const obstacle = { x, z, a: w/2, b: d/2, y, y0, cos: Math.cos(yaw), sin: Math.sin(yaw) };
    const extent = Math.hypot(w, d)/2 + .5;
    for (let i = Math.floor((x-extent)/3); i <= Math.floor((x+extent)/3); i++) {
      for (let j = Math.floor((z-extent)/3); j <= Math.floor((z+extent)/3); j++) {
        const cell = i + ',' + j;
        if (!bins.has(cell)) bins.set(cell, []);
        bins.get(cell).push(obstacle);
      }
    }
  }

  function sample(x, z, y) {
    let floor = groundY, roof = Infinity, blocked = false;
    for (const box of bins.get(Math.floor(x/3) + ',' + Math.floor(z/3)) || []) {
      const dx = x - box.x, dz = z - box.z;
      const u = Math.abs(dx*box.cos - dz*box.sin) - box.a;
      const v = Math.abs(dx*box.sin + dz*box.cos) - box.b;
      if (u > radius || v > radius) continue;
      if (box.y0 >= y + eyeHeight + .07) {
        roof = Math.min(roof, box.y0);
      } else if (box.y > y + step) {
        const gap = box.y - y < .49 ? .055 : radius;
        if (Math.max(0, u)**2 + Math.max(0, v)**2 < gap**2) blocked = true;
      } else if (u <= .015 && v <= .015) {
        floor = Math.max(floor, box.y);
      }
    }
    return { floor, roof, blocked };
  }

  const hud = document.createElement('div');
  hud.className = 'walkHud';
  hud.hidden = true;
  hud.innerHTML = '<div class="walkHint"><span>WASD 移动　拖动环视　空格跳跃　Shift 加速</span><small>左手移动 · 右手环视</small></div>' +
    '<div class="walkStick" aria-label="移动摇杆"><i></i></div>' +
    '<div class="walkTools"><button type="button" data-act="jump">跳跃</button>' +
    '<button type="button" data-act="spawn">回起点</button>' +
    '<button type="button" data-act="leave">退出步行</button></div>';
  root.append(hud);
  const stick = hud.querySelector('.walkStick');
  let active = false, grounded = true, yaw = 0, pitch = 0, vy = 0;
  let joystick = null, pointer = null, stickX = 0, stickY = 0;
  function orient() {
    camera.position.copy(feet);
    camera.position.y += eyeHeight;
    gaze.set(Math.sin(yaw)*Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw)*Math.cos(pitch));
    controls.target.copy(camera.position).addScaledVector(gaze, 3);
    camera.lookAt(controls.target);
    refresh();
  }
  function restart() {
    feet.fromArray(spawn);
    feet.y -= eyeHeight;
    feet.y = Math.max(groundY, sample(feet.x, feet.z, feet.y + .03).floor, feet.y);
    gaze.fromArray(look).sub(new Vector3().fromArray(spawn)).normalize();
    yaw = Math.atan2(gaze.x, -gaze.z);
    pitch = Math.asin(gaze.y);
    vy = 0;
    grounded = true;
    orient();
  }
  function releaseStick() {
    joystick = null;
    stickX = stickY = 0;
    stick.firstChild.style.transform = '';
  }
  function clearInput() {
    keys.clear();
    pointer = null;
    releaseStick();
  }
  function toggle(next = !active) {
    if (active === next || signal.aborted) return;
    active = next;
    root.classList.toggle('walking', active);
    hud.hidden = !active;
    clearInput();
    controls.enabled = !active;
    if (active) {
      saved.set(camera.fov, camera.near, controls.minDistance);
      controls.autoRotate = false;
      controls.minDistance = .01;
      camera.fov = 72;
      camera.near = .045;
      restart();
    } else {
      camera.fov = saved.x;
      camera.near = saved.y;
      controls.minDistance = saved.z;
      leave();
    }
    camera.updateProjectionMatrix();
    refresh();
    root.dispatchEvent(new CustomEvent('walkchange', { bubbles: true, detail: { active } }));
  }
  function jump() {
    if (grounded) {
      grounded = false;
      vy = 4.7;
    }
  }
  function advance(dt) {
    if (!active) return false;
    const side = Number(keys.has('KeyD')) - Number(keys.has('KeyA')) + stickX;
    const front = Number(keys.has('KeyW')) - Number(keys.has('KeyS')) - stickY;
    if (!front && !side && grounded && Math.abs(sample(feet.x, feet.z, feet.y).floor - feet.y) < .00001) return false;
    const speed = keys.has('ShiftLeft') || keys.has('ShiftRight') ? 4.6 : 2.45;
    while (dt > 0) {
      const ds = Math.min(.012, dt);
      dt -= ds;
      const s = speed * ds / Math.max(1, Math.hypot(side, front));
      const x = feet.x + (front*Math.sin(yaw) + side*Math.cos(yaw))*s;
      const z = feet.z + (-front*Math.cos(yaw) + side*Math.sin(yaw))*s;
      if (x > bounds[0] && x < bounds[2] && !sample(x, feet.z, feet.y).blocked) feet.x = x;
      if (z > bounds[1] && z < bounds[3] && !sample(feet.x, z, feet.y).blocked) feet.z = z;
      const { floor, roof } = sample(feet.x, feet.z, feet.y);
      vy -= 12 * ds;
      feet.y += vy * ds;
      if (feet.y + eyeHeight + .07 >= roof) {
        feet.y = roof - eyeHeight - .07;
        vy = Math.min(0, vy);
      }
      grounded = feet.y <= floor;
      if (grounded) {
        vy = 0;
        feet.y = floor;
      }
    }
    orient();
    return true;
  }

  function bind(target, type, callback) { target.addEventListener(type, callback, { signal }); }
  bind(window, 'blur', clearInput);
  bind(window, 'keydown', event => {
    if (!active || event.target?.matches?.('input, textarea, select, [contenteditable]') ||
        event.metaKey || event.altKey || event.ctrlKey) return;
    if (['KeyW','KeyA','KeyS','KeyD','ShiftLeft','ShiftRight'].includes(event.code)) keys.add(event.code);
    if (event.code === 'Space') {
      event.preventDefault();
      if (!event.repeat) jump();
    }
    if (!event.repeat && event.code === 'Escape') toggle(false);
    if (!event.repeat && event.code === 'KeyR') restart();
  });
  bind(window, 'keyup', event => keys.delete(event.code));
  bind(canvas, 'pointerdown', event => {
    if (!active || pointer !== null) return;
    canvas.setPointerCapture(event.pointerId);
    pointer = event;
  });
  bind(canvas, 'pointermove', event => {
    if (!active || pointer?.pointerId !== event.pointerId) return;
    yaw += (event.clientX - pointer.clientX) * .004;
    pitch = Math.min(1.42, Math.max(-1.45, pitch - (event.clientY - pointer.clientY) * .004));
    pointer = event;
    orient();
  });
  bind(canvas, 'lostpointercapture', e => { if (pointer?.pointerId === e.pointerId) pointer = null; });
  function drag(event) {
    if (joystick !== event.pointerId) return;
    const rect = stick.getBoundingClientRect();
    const x = event.clientX - rect.left - rect.width/2;
    const y = event.clientY - rect.top - rect.height/2;
    const norm = Math.max(Math.hypot(x, y), rect.width * .35);
    stickX = x/norm;
    stickY = y/norm;
    stick.firstChild.style.transform = 'translate(' + stickX * 28 + 'px,' + stickY * 28 + 'px)';
  }
  bind(stick, 'pointerdown', event => {
    stick.setPointerCapture(event.pointerId);
    joystick = event.pointerId;
    drag(event);
  });
  bind(stick, 'pointermove', drag);
  bind(stick, 'lostpointercapture', releaseStick);
  bind(hud, 'click', event => {
    const act = event.target.dataset.act;
    if (act === 'jump') jump();
    if (act === 'spawn') restart();
    if (act === 'leave') toggle(false);
    if (act) event.target.blur();
  });
  signal.addEventListener('abort', () => {
    root.classList.remove('walking');
    hud.remove();
  }, { once:true });
  return { toggle, advance, get active() { return active; } };
}
