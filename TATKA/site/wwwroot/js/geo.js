// Address <-> place on the map, with OpenStreetMap's free Nominatim service (at most one request per second).
import { lang } from './common.js';

const wait = ms => new Promise(r => setTimeout(r, ms));
let next = 0;
async function ask(path, params, alive) {
  const at = Math.max(Date.now(), next); next = at + 1000;
  await wait(at - Date.now());
  if (!alive()) return null;
  const r = await fetch(`https://nominatim.openstreetmap.org/${path}?` + new URLSearchParams({ format: 'jsonv2', 'accept-language': lang, ...params }), { signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error('lookup ' + r.status);
  return r.json();
}

/** Address of a point, or '' when there is no street, quarter or town there. */
export async function addressAt(lat, lng, alive = () => true) {
  const a = (await ask('reverse', { zoom: 18, lat, lon: lng }, alive))?.address || {};
  const town = a.city || a.town || a.village || a.hamlet || a.municipality || '';
  const area = a.locality || a.neighbourhood || a.quarter || a.suburb || '', nr = a.house_number || '';
  // "бл. 404" belongs to the quarter, "12" to the street
  const place = a.road && !/^(бл|bl)/i.test(nr) ? [`${a.road} ${nr}`.trim()] : [area || a.road, nr];
  if (!town && !place[0]) return '';
  return [...place, [a.postcode, town].filter(Boolean).join(' ')].filter(Boolean).join(', ');
}

// entrance, floor and flat are not on the map; "ул.", "ж.к." and similar confuse the search
const INSIDE = /(^|[\s,;])(?:вход|вх|етаж|ет|апартамент|ап|entrance|entr|floor|fl|apt)(?:\.\s*|\s+)№?\s*[\p{L}\d]{1,3}(?=$|[\s,;])/giu;
const KIND = /(^|[\s,;])(?:улица|ул|булевард|бул|ж\.?\s?к|квартал|кв|площад|пл|град|гр|село|с)(?:\.\s*|\s+)/giu;
const tidy = s => s.replace(/\s*[,;\n]+[\s,;]*/g, ', ').replace(/[ \t]+/g, ' ').replace(/^[, ]+|[, ]+$/g, '');
const outside = s => tidy(tidy(s).replace(INSIDE, '$1'));
const plain = s => tidy(outside(s).replace(KIND, '$1').replace(/(^|[\s,])\d{4}(?=$|[\s,])/g, '$1'));
const words = s => plain(s || '').toLowerCase().split(/[^\p{L}\d]+/u).filter(Boolean);

/** True when both texts mean the same building (entrance, floor and flat don't matter). */
export const samePlace = (a, b) => words(a).join(' ') === words(b).join(' ');

/**
 * Place of an address: { lat, lng, level: 'house' | 'street' | 'area' } or null.
 * @param near  { lat, lng } preferred surroundings, for addresses without a town
 */
export async function placeOf(address, near, alive = () => true) {
  const full = outside(address), bare = plain(address);
  const noNumber = tidy(/бл\.?\s*\d/i.test(bare) ? bare.replace(/бл\.?\s*\d+\s?\p{L}?(?=$|[\s,])/iu, '') : bare.replace(/\s+№?\s*\d+\s?\p{L}?(?=$|,)/u, ''));
  const have = new Set(words(address)), numbers = new Set(address.match(/\d+/g) || []);
  const known = name => words(name).some(w => w.length > 2 && have.has(w));
  const rank = { house: 3, street: 2, area: 1 };
  let best = null;
  for (const q of new Set([full, bare, noNumber])) {
    if (!q) continue;
    const viewbox = [near.lng - .4, near.lat + .3, near.lng + .4, near.lat - .3].join(',');
    const found = await ask('search', { q, limit: 8, countrycodes: 'bg', addressdetails: 1, viewbox }, alive).catch(() => null);
    if (!alive()) return null;
    for (const x of found || []) {
      const a = x.address || {}, areas = [a.locality, a.neighbourhood, a.quarter, a.suburb, a.village, a.town, a.city];
      const nr = a.house_number?.match(/\d+/)?.[0], block = /^(бл|bl)/i.test(a.house_number || '');
      // "Пловдив" is also a region: skip the same street name in a village there
      const town = a.city || a.town || a.village;
      if (town && !known(town) && [a.state, a.state_district, a.county, a.municipality].some(known)) continue;
      // the service may answer with some other place nearby: the names must really be in the address
      const street = known(a.road), level = nr && numbers.has(nr) && (block ? areas.some(known) : street) ? 'house'
        : x.place_rank >= 26 ? (street ? 'street' : null) : areas.some(known) ? 'area' : null;
      if (level && (!best || rank[level] > rank[best.level])) best = { lat: +(+x.lat).toFixed(6), lng: +(+x.lon).toFixed(6), level };
    }
    if (best?.level === 'house') break;
  }
  return best;
}
