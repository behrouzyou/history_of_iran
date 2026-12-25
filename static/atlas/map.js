'use strict';
(() => {
  const el = id => document.getElementById(id);
  if (!el('map')) return;
  const satellite = el('coords');
  const map = L.map('map', {preferCanvas:true});
const street = L.tileLayer(
    'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
    {
        attribution:
            '&copy; <a href="https://www.openstreetmap.org/copyright">'
            + 'OpenStreetMap</a> contributors',

        maxZoom: 19,
        referrerPolicy: 'strict-origin-when-cross-origin'
    }
);
const pin = {color:'#fff', fillColor:'#ae491b', fillOpacity:1, weight:2, radius:9};
  if (satellite) {
    const center = JSON.parse(satellite.textContent);
    const initialZoom = 12, satelliteMax = 13;
    const imagery = L.tileLayer('https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg', {
      attribution:'<a href="https://cloudless.eox.at/">EOxCloudless</a> © EOX IT Services GmbH · Modified Copernicus Sentinel data 2016 · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>', maxNativeZoom:satelliteMax, maxZoom:19,
      referrerPolicy:'strict-origin-when-cross-origin'
    });
//     const imagery = L.tileLayer(
//     'https://tiles.stadiamaps.com/tiles/alidade_satellite/{z}/{x}/{y}{r}.jpg',
//     {
//         minZoom: 0,
//         maxZoom: 19,

//         referrerPolicy: 'strict-origin-when-cross-origin',
//         crossOrigin: 'anonymous',

//         attribution:
//             '&copy; CNES, Distribution Airbus DS, © Airbus DS, ' +
//             '© PlanetObserver (Contains Copernicus Data) | ' +
//             '&copy; <a href="https://www.stadiamaps.com/">Stadia Maps</a> ' +
//             '&copy; <a href="https://openmaptiles.org/">OpenMapTiles</a> ' +
//             '&copy; <a href="https://www.openstreetmap.org/copyright">' +
//             'OpenStreetMap</a> contributors'
//     }
// ).addTo(map);
    const status = document.createElement('div');
    status.setAttribute('role','status');
    el('map').insertAdjacentElement('afterend',status);
    // Keep the message outside the two-column map/gallery grid.
    el('map').closest('.pair')?.after(status);
    let loaded = 0, failed = 0, retried = false;
    imagery.on('loading', () => { loaded = failed = 0; status.textContent = ''; });
    imagery.on('tileload', () => loaded++);
    imagery.on('tileerror', e => {
      if (++failed === 1) console.warn('EOX tile failed:',e.tile.src);
    });
    imagery.on('load', () => {
      if (!map.hasLayer(imagery) || loaded || !failed) return;
      if (!retried && map.getZoom() >= initialZoom) {
        retried = true;
        map.setZoom(initialZoom - 1,{animate:false});
        return;
      }
      map.removeLayer(imagery);
      street.addTo(map);
      status.textContent = 'تصویر ماهواره‌ای دریافت نشد؛ نقشه به لایهٔ خیابانی تغییر کرد.';
    });
    imagery.on('remove', () => { status.textContent = ''; });
    map.setMaxZoom(satelliteMax);
    imagery.addTo(map);
    map.setView(center, initialZoom);
    map.on('baselayerchange', ({layer}) => {
      const limit = layer === imagery ? satelliteMax : street.options.maxZoom;
      if (map.getZoom() > limit) map.setView(map.getCenter(), limit, {animate:false, reset:true});
      map.setMaxZoom(limit);
    });
    L.control.layers({'ماهواره‌ای':imagery,'خیابانی':street}, {}, {collapsed:false}).addTo(map);
    L.circleMarker(center,pin).addTo(map);
    return;
  }
  street.addTo(map);
  const iran = () => map.fitBounds([[25,44],[40,63]]);
  iran();
  const group = L.featureGroup().addTo(map);
  const fields = ['province','historical_period','category'];
  const number = new Intl.NumberFormat('fa-IR',{maximumFractionDigits:1});
  let me, selected, rows;
  function distance() {
    if (!me) return;
    const meters = selected && me.distanceTo(selected);
    el('distance').textContent = !selected ? 'موقعیت دریافت شد. یک بنا را انتخاب کنید.' :
      'فاصلهٔ مستقیم: ' + (meters < 1000 ? number.format(meters)+' متر' : number.format(meters/1000)+' کیلومتر');
  }
  el('locate').onclick = () => {
    const output = el('distance');
    if (!navigator.geolocation || !window.isSecureContext) {
      output.textContent = 'موقعیت‌یابی به مرورگر سازگار و HTTPS یا localhost نیاز دارد.';
      return;
    }
    el('locate').disabled = true;
    me = null;
    output.textContent = 'در حال دریافت موقعیت…';
    navigator.geolocation.getCurrentPosition(({coords}) => {
      me = L.latLng(coords.latitude,coords.longitude);
      el('locate').disabled = false;
      distance();
    }, err => {
      el('locate').disabled = false;
      output.textContent = err.code === 1 ? 'دسترسی به موقعیت در مرورگر مجاز نیست.' : 'موقعیت دریافت نشد. دوباره تلاش کنید.';
    }, {timeout:12000,maximumAge:60000});
  };
  function popup(p) {
    const box = document.createElement('div');
    function add(tag,text) {
      const node = document.createElement(tag);
      node.textContent = text;
      box.append(node);
      return node;
    }
    if (p.photo) {
      const image = add('img','');
      image.alt = p.label;
      image.src = p.photo;
    }
    add('strong',p.label);
    add('p',p.summary || 'توضیحی ثبت نشده است.');
    add('a','اطلاعات بیشتر ←').href = p.url;
    return box;
  }
  const borders = new Map();
  function inside([x,y], ring) {
    let hit = false;
    for (let i=0,j=ring.length-1;i<ring.length;j=i++) {
      const [a,b] = ring[i], [c,d] = ring[j];
      if ((b>y)!==(d>y) && x < a+(y-b)*(c-a)/(d-b)) hit = !hit;
    }
    return hit;
  }
  function locateProvince(point) {
    for (const [name,region] of borders) {
      if (!region.getBounds().contains([point[1],point[0]])) continue;
      for (const {geometry:g} of region.toGeoJSONCache) {
        const parts = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
        if (parts.some(([outer,...holes]) => inside(point,outer) && !holes.some(h => inside(point,h)))) return name;
      }
    }
    return '';
  }
  function cluster(name,items) {
    const points = items.map(f => L.GeoJSON.coordsToLatLng(f.geometry.coordinates));
    const center = L.latLngBounds(points).getCenter();
    const anchor = points.reduce((a,b) => center.distanceTo(a)<center.distanceTo(b)?a:b);
    const badge = document.createElement('span');
    badge.textContent = number.format(items.length);
    const icon = L.divIcon({className:'province-cluster',html:badge,iconSize:[42,42]});
    L.marker(anchor,{icon,title:name+' — '+badge.textContent})
      .on('click',()=>{ el('province').value=name; render(); }).addTo(group);
  }
  function render() {
    selected = null;
    el('selected').textContent = 'یک بنا را انتخاب کنید';
    distance();
    group.clearLayers();
    const found = rows.filter(({properties:p}) => fields.every(k => !el(k).value || String(p[k]) === el(k).value));
    const name = el('province').value;
    const region = borders.get(name);
    if (region) group.addLayer(region);
    const groups = new Map();
    for (const {geometry,properties:p} of found) {
      if (!name && p.province) {
        if (!groups.has(p.province)) groups.set(p.province,[]);
        groups.get(p.province).push({geometry});
        continue;
      }
      const point = L.GeoJSON.coordsToLatLng(geometry.coordinates);
      L.circleMarker(point,pin).addTo(group).bindPopup(() => popup(p),{maxWidth:230})
        .on('popupopen', () => {
          selected = point;
          el('selected').textContent = p.label;
          distance();
        });
    }
    for (const [province,items] of groups) cluster(province,items);
    el('count').textContent = found.length ? number.format(found.length)+' بنا روی نقشه' : 'بنایی با این مشخصات پیدا نشد.';
    if (region || found.length) map.fitBounds(group.getBounds(),{padding:[30,30],maxZoom:15});
    else iran();
  }
  const provinces = [
    'آذربایجان شرقی', 'آذربایجان غربی', 'اردبیل', 'اصفهان', 'البرز', 'ایلام',
    'بوشهر', 'تهران', 'چهارمحال و بختیاری', 'خراسان جنوبی', 'خراسان رضوی',
    'خراسان شمالی', 'خوزستان', 'زنجان', 'سمنان', 'سیستان و بلوچستان', 'فارس',
    'قزوین', 'قم', 'کردستان', 'کرمان', 'کرمانشاه', 'کهگیلویه و بویراحمد',
    'گلستان', 'گیلان', 'لرستان', 'مازندران', 'مرکزی', 'هرمزگان', 'همدان', 'یزد'
  ];
  for (const name of provinces) el('province').add(new Option(name,name));
  function provinceName(value) {
    return String(value ?? '').replace(/ي/g,'ی').replace(/ك/g,'ک')
      .replace(/[\s\u200c]+/g,' ').trim().replace(/^استان /,'');
  }
  async function load() {
    const boundaries = fetch(el('map').dataset.provinces)
      .then(response => response.ok ? response.json() : null)
      .catch(() => null);
    const response = await fetch(el('map').dataset.api,{headers:{Accept:'application/json'}});
    if (!response.ok) throw Error(response.status);
    rows = (await response.json()).features.filter(f => f.geometry?.coordinates?.length === 2);
    const period = new URLSearchParams(location.search).get('period');
    try {
      const data = await boundaries;
      for (const feature of data?.features || []) {
        const name = feature.properties.fa;
        if (!borders.has(name)) {
          const layer = L.geoJSON(null,{interactive:false,style:{color:'#17665c',weight:2,fillOpacity:0.06}});
          layer.toGeoJSONCache = [];
          borders.set(name,layer);
        }
        borders.get(name).addData(feature);
        borders.get(name).toGeoJSONCache.push(feature);
      }
      map.attributionControl.addAttribution('<a href="https://www.geoboundaries.org/">geoBoundaries</a> · OSM/Wambacher · <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL</a>');
    } catch (err) { console.warn('Province boundaries unavailable',err); }
    for (const {properties:p,geometry:g} of rows) p.province = locateProvince(g.coordinates) || provinceName(p.province);
    for (const k of fields) {
      el(k).onchange = render;
      if (k === 'province') {
        const extra = new Set(rows.map(f => f.properties.province));
        for (const name of extra) if (name && !provinces.includes(name)) el(k).add(new Option(name,name));
        continue;
      }
      const options = new Map();
      for (const {properties:p} of rows) {
        if (p[k]) options.set(String(p[k]),p[{province:'province',category:'kind',historical_period:'era'}[k]]);
      }
      if (k === 'historical_period' && period && !options.has(period)) options.set(period,'دورهٔ انتخابی');
      for (const [id,label] of [...options].sort((a,b)=>a[1].localeCompare(b[1],'fa'))) el(k).add(new Option(label,id));
    }
    if (period) el('historical_period').value = period;
    el('reset').onclick = () => {
      fields.forEach(k => el(k).value = '');
      history.replaceState(null,'',location.pathname);
      render();
    };
    render();
  }
  load()
    .catch(() => { el('count').textContent = 'بارگذاری بناها ناموفق بود. صفحه را دوباره بارگذاری کنید.'; })
    .finally(() => el('map').querySelector('.map-loading').remove());
})();
