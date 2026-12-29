// Lazy-loaded so browsing the photographs never depends on a map connection.
let loading;
function library() {
  if (!loading) {
    const load = (tag, file) => new Promise((resolve, reject) => {
      const el = document.createElement(tag);
      const url = new URL('./vendor/maplibre/' + file, import.meta.url).href;
      if (tag === 'link') { el.rel = 'stylesheet'; el.href = url; }
      else el.src = url;
      el.onload = resolve;
      el.onerror = () => { el.remove(); reject(Error('无法载入 ' + file)); };
      document.head.append(el);
    });
    loading = Promise.all([
      load('link', 'maplibre-gl.css'),
      window.maplibregl || load('script', 'maplibre-gl.js')
    ]).then(() => {
      const css = document.createElement('style');
      css.textContent = `
        .ww-pin {width:42px;height:42px;padding:0;cursor:pointer;border:0;background:none;transition:none;
          border-radius:50%;color:#101712;filter:drop-shadow(0 3px 7px #07131ac9)}
        .ww-pin[style*="opacity: 0;"] {visibility:hidden}
        .ww-pin>span {display:grid;place-items:center;width:100%;height:100%;border-radius:50%;
          border:2px solid white;box-sizing:border-box;background:#1a2634;transition:scale .2s}
        .ww-pin:hover>span,.ww-pin:focus-visible>span {scale:1.12;border-color:#c4fc64}
        .ww-pin img {width:100%;height:100%;border-radius:50%;object-fit:cover}
        .ww-pin.ww-selected {width:51px;height:51px;z-index:2}
        .ww-selected>span {border-radius:50% 50% 8% 50%;transform:rotate(45deg);background:#c4fc64;
          border:0;padding:5px;box-shadow:0 0 0 2px #16232080}
        .ww-selected img {transform:rotate(-45deg)}
        .ww-pin b {position:absolute;right:-6px;top:-6px;display:grid;place-items:center;
          min-width:20px;height:20px;padding:0 4px;box-sizing:border-box;border-radius:1em;
          font:bold 12px/1 system-ui;background:white;color:#11201a;box-shadow:0 1px 3px #0006}
        .ww-selected b {background:#c4fc64}
        .ww-choices {z-index:3}
        .ww-choices .maplibregl-popup-content {background:#15232b;color:#fff;padding:6px;border-radius:14px;
          border:1px solid #ffffff20;box-shadow:0 8px 32px #0006;max-height:min(40vh,280px);overflow:auto}
        .ww-choices .maplibregl-popup-tip {display:none}
        .ww-choices button {display:flex;align-items:center;gap:12px;padding:7px 10px;width:100%;
          border:0;background:none;color:inherit;text-align:left;cursor:pointer;border-radius:9px;
          font:500 14px/1.4 system-ui,sans-serif;overflow-wrap:anywhere}
        .ww-choices button:is(:hover,:focus-visible) {background:#ffffff12;color:#c4fc64}
        .ww-choices img {width:56px;height:40px;object-fit:cover;border-radius:6px}
        .ww-choices small {display:block;font:11px/1.6 system-ui;opacity:.7}
      `;
      document.head.append(css);
      return window.maplibregl;
    }).catch(error => { loading = null; throw error; });
  }
  return loading;
}

function baseStyle() {
  const feature = (id, layer, type, paint, options = {}) => ({
    id, type, source: 'planet', 'source-layer': layer, paint, ...options
  });
  const scale = (...stops) => ['interpolate', ['linear'], ['zoom'], ...stops];
  const road = (id, filter, color, width, minzoom) =>
    feature(id, 'transportation', 'line', {
      'line-color':color, 'line-width':width
    }, {filter, minzoom, layout:{'line-join':'round','line-cap':'round'}});
  const label = (id, layer, classes, minzoom, size, color, line = false) =>
    feature(id, layer, 'symbol', {
      'text-color':color, 'text-halo-color':'#111c29', 'text-halo-width':1.4
    }, {
      minzoom,
      ...(classes && {filter:['in','class',...classes]}),
      layout:{
        'text-field':['coalesce',['get','name:zh-Hans'],['get','name:zh'],['get','name'],['get','name:latin']],
        'text-font':['Noto Sans Regular'], 'text-size':size, 'text-padding':6,
        'symbol-placement':line ? 'line' : 'point', 'symbol-spacing':360
      }
    });
  return {
    version:8,
    sources:{
      planet:{type:'vector',url:'https://tiles.openfreemap.org/planet'},
      relief:{type:'raster',tileSize:256,maxzoom:6,
        tiles:['https://tiles.openfreemap.org/natural_earth/ne2sr/{z}/{x}/{y}.png']}
    },
    glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
    light:{anchor:'viewport',position:[1.5,210,40],intensity:.45},
    sky:{'sky-color':'#0a1827','horizon-color':'#416781','fog-color':'#10283a',
      'atmosphere-blend':scale(0,.68,5,.25,9,0),'fog-ground-blend':.04},
    layers:[
      {id:'surface',type:'background',paint:{'background-color':'#1c2735'}},
      feature('forest','landcover','fill',{'fill-color':'#21413d'},
        {filter:['in','class','wood','grass','forest','wetland']}),
      feature('gardens','landuse','fill',{'fill-color':'#25453f'},
        {filter:['in','class','park','grass','garden','forest','cemetery','recreation_ground']}),
      feature('parks','park','fill',{'fill-color':'#21483c','fill-opacity':.7},{minzoom:10}),
      {id:'earth',source:'relief',type:'raster',maxzoom:6,paint:{
        'raster-opacity':scale(2,.93,4,.65,6,0),'raster-brightness-max':.78,'raster-contrast':.22
      }},
      feature('water','water','fill',{'fill-color':scale(3,'#123452',11,'#235278')}),
      feature('streams','waterway','line',{
        'line-color':'#235278','line-width':scale(7,.4,13,2,17,5)
      },{minzoom:7}),
      road('lanes',['in','class','path','track','service','minor'],
        '#354454',scale(11,.45,14,1.2,17,5,20,14),11),
      road('streets',['in','class','tertiary','secondary','residential'],
        '#475969',scale(9,.55,12,1.4,15,3,18,12),9),
      road('highways',['in','class','primary','motorway','trunk'],
        '#617586',scale(6,.4,10,1,13,2.4,16,6,19,22),6),
      feature('buildings','building','fill-extrusion',{
        'fill-extrusion-color':'#62788b','fill-extrusion-opacity':scale(13,0,15,.91),
        'fill-extrusion-height':['coalesce',['get','render_height'],6],
        'fill-extrusion-base':['coalesce',['get','render_min_height'],0]
      },{minzoom:13,filter:['!=','hide_3d',true]}),
      label('roads','transportation_name',null,13,12,'#acbdc9',true),
      label('lakes','water_name',null,8,13,'#94c9ec'),
      label('villages','place',['village'],13,12,'#b7cbd6'),
      label('localities','place',['quarter','suburb','neighbourhood'],11,13,'#b7cbd6'),
      label('towns','place',['town','district'],9,14,'#c9d7de'),
      label('cities','place',['city'],5,scale(5,12,12,18),'#ebf1f4'),
      label('states','place',['state'],5,15,'#c3d4df'),
      label('countries','place',['country'],3.2,15,'#e9f3f8')
    ]
  };
}

const coords = item => [item.location[1], item.location[0]];
const sameSpot = (a,b) => a.location.every((v,i) => Math.abs(v-b.location[i]) < .00004);

export async function createMap(host, items, current, onPick, onError) {
  let map, popup, timeout, observer, disposed = false, hasTiles = false;
  const pins = new Map();
  function dispose() {
    if (disposed) return;
    disposed = true;
    clearTimeout(timeout);
    observer?.disconnect();
    popup?.remove();
    pins.forEach(pin => pin.remove());
    pins.clear();
    map?.remove();
  }
  function fail(error) {
    if (!disposed) { dispose(); onError(error); }
    return null;
  }
  try {
    const gl = await library();
    if (!host.isConnected) return null;
    map = new gl.Map({
      container:host, style:baseStyle(), center:coords(current), zoom:11.6,
      minZoom:-1, maxZoom:20, attributionControl:{compact:true},
      localIdeographFontFamily:'"Microsoft YaHei", "PingFang SC", sans-serif',
      renderWorldCopies:false, maxPitch:70
    });
    timeout = setTimeout(() => fail(Error('地图底图响应超时')), 15000);
    map.on('sourcedata', e => {
      if (e.sourceId === 'planet' && e.tile?.state === 'loaded') {
        hasTiles = true;
        clearTimeout(timeout);
      }
    });
    map.on('error', e => {
      // Missing glyphs or an isolated tile failure should not hide a working map.
      if (!hasTiles && !e.tile && !e.error?.message?.includes('glyph')) fail(e.error);
    });
    map.getCanvas().addEventListener('webglcontextlost', () => fail(Error('地图 WebGL 已断开')));

    function frame(group, maxZoom) {
      const bounds = new gl.LngLatBounds();
      group.forEach(item => bounds.extend(coords(item)));
      const panel = host.parentElement?.querySelector('#mapList');
      const inset = host.clientWidth > 780 && panel?.offsetWidth ? panel.offsetWidth + 24 : 0;
      const margin = Math.min(90, Math.min(host.clientWidth-inset,host.clientHeight)*.2);
      map.fitBounds(bounds, {padding:{top:margin,right:margin,bottom:margin,left:margin+inset},
        maxZoom, pitch:0, bearing:0, duration:770, linear:true});
    }
    function choose(group) {
      popup?.remove();
      if (group.length === 1) { onPick(group[0]); return; }
      if (map.getZoom() < 19.9 && !group.every(item => sameSpot(item, group[0]))) {
        frame(group, 20);
        return;
      }
      const list = document.createElement('div');
      const formats = {video:'全景视频', pano:'360° 全景', photo:'照片', splat:'3DGS', model:'3D 模型'};
      for (const item of group) {
        const row = document.createElement('button');
        const image = new Image();
        const text = document.createElement('span');
        const detail = document.createElement('small');
        image.src = item.cover;
        image.alt = '';
        text.textContent = item.title;
        detail.textContent = [item.label || formats[item.type], item.date].filter(Boolean).join(' · ');
        text.append(detail);
        row.type = 'button';
        row.append(image, text);
        row.onclick = () => { popup.remove(); onPick(item); };
        list.append(row);
      }
      popup = new gl.Popup({className:'ww-choices', offset:46, closeButton:false, maxWidth:'260px'})
        .setLngLat(coords(group[0])).setDOMContent(list).addTo(map);
    }
    function pinFor(group) {
      const main = group[0];
      const selected = main.id === current.id;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'ww-pin' + (selected ? ' ww-selected' : '');
      button.title = main.title + (group.length > 1 ? ' 等 ' + group.length + ' 个场景' : '');
      button.setAttribute('aria-label',button.title);
      const inner = document.createElement('span');
      const image = new Image();
      image.src = main.cover;
      image.alt = '';
      inner.append(image);
      button.append(inner);
      if (group.length > 1) {
        const count = document.createElement('b');
        count.textContent = group.length;
        button.append(count);
      }
      button.onclick = e => { e.stopPropagation(); choose(group); };
      return new gl.Marker({element:button, anchor:selected ? 'bottom' : 'center',
        offset:selected ? [0,-8] : [0,0], opacityWhenCovered:'0'})
        .setLngLat(coords(main)).addTo(map);
    }
    function cluster() {
      if (disposed) return;
      const groups = [];
      // Recompute in screen pixels after zoom, rotation and pitch. The active pin
      // always stays at its recorded position, even when it anchors a group.
      for (const item of [current,...items.filter(i => i.id !== current.id)]) {
        const point = map.project(coords(item));
        if (item.id === current.id) point.y -= 33;
        const match = groups.find(group => group.point.dist(point) < 62);
        if (match) match.items.push(item);
        else groups.push({point,items:[item]});
      }
      const keys = new Set();
      for (const group of groups) {
        const key = JSON.stringify([current.id === group.items[0].id,...group.items.map(i=>i.id)]);
        keys.add(key);
        if (!pins.has(key)) pins.set(key, pinFor(group.items));
      }
      pins.forEach((pin,key) => { if (!keys.has(key)) { pin.remove(); pins.delete(key); } });
    }
    map.on('moveend',cluster);
    map.on('resize',cluster);
    map.on('movestart',() => popup?.remove());
    observer = new ResizeObserver(() => { if (!disposed) map.resize(); });
    observer.observe(host);
    cluster();
    const changeProjection = type => {
      popup?.remove();
      if (map.getProjection()?.type !== type) map.setProjection({type});
    };
    return {
      focus(item) {
        current = item;
        changeProjection('mercator');
        cluster();
        map.flyTo({center:coords(item),zoom:15.5,pitch:0,bearing:0,duration:900});
      },
      globe() {
        changeProjection('globe');
        const diameter = Math.min(host.clientWidth,host.clientHeight)*.77;
        map.flyTo({center:coords(current),zoom:Math.log2(diameter*Math.PI/512),pitch:0,bearing:0,duration:1150});
      },
      city() {
        changeProjection('mercator');
        map.flyTo({center:coords(current),zoom:17.25,pitch:59,bearing:-26,duration:1030});
      },
      all() { changeProjection('mercator'); frame(items,15.5); },
      zoom(factor) { map.zoomTo(map.getZoom()+factor,{duration:280}); },
      dispose
    };
  } catch (error) { return fail(error); }
}
