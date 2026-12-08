// Checks web/src/geo.ts (Mexico Albers <-> lon/lat) against pyproj on real national hex centres:
//   node scripts/check-geo.mjs      (Node 22.18+ runs the .ts import directly)
// Reference points: [x, y, lon, lat], made with pyproj Transformer from MEXICO_ALBERS
// (+proj=aea +lat_0=12 +lat_1=17.5 +lat_2=29.5 +lon_0=-102 +datum=WGS84) -> EPSG:4326.
import { toAlbers, toLonLat } from "../src/geo.ts";

const REF = [[1055000.0, 320429.4, -92.261447745, 14.599899675], [780000.0, 588897.3, -94.669256138, 17.176896326], [-10000.0, 710140.8, -102.09481311, 18.450510292], [-240000.0, 814063.9, -104.290949334, 19.370197097], [1370000.0, 917986.9, -88.867261087, 19.762093928], [1280000.0, 1039230.5, -89.6263673, 20.920208257], [-55000.0, 1186454.8, -102.538296924, 22.735260266], [50000.0, 1333679.1, -101.505708762, 24.05755503], [-995000.0, 1463582.9, -111.909087761, 24.918308936], [105000.0, 1567506.0, -100.945124156, 26.155031794], [75000.0, 1688749.5, -101.24010374, 27.246613847], [-210000.0, 1801332.8, -104.14450553, 28.247470838], [-800000.0, 1922576.4, -110.231855189, 29.148512127], [-735000.0, 2069800.7, -109.644391975, 30.507774226]];
const R = 6371008.8;
let worstInv = 0;
let worstFwd = 0;
for (const [x, y, lon, lat] of REF) {
  const [lo, la] = toLonLat(x, y);
  const dLat = (la - lat) * Math.PI / 180;
  const dLon = (lo - lon) * Math.PI / 180 * Math.cos(lat * Math.PI / 180);
  worstInv = Math.max(worstInv, Math.hypot(dLat, dLon) * R);
  const [fx, fy] = toAlbers(lon, lat);
  worstFwd = Math.max(worstFwd, Math.hypot(fx - x, fy - y));
}
console.log(`${REF.length} hex centres: inverse max error ${worstInv.toFixed(4)} m, forward max error ${worstFwd.toFixed(4)} m`);
if (worstInv > 1 || worstFwd > 1) {
  console.error("geo.ts disagrees with pyproj by more than 1 m");
  process.exit(1);
}
