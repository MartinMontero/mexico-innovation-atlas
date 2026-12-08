// Mexico Albers Equal Area Conic (WGS84; standard parallels 17.5°N and 29.5°N, origin 12°N 102°W, the
// pipeline's MEXICO_ALBERS) <-> longitude/latitude in degrees.
// The hex grid lives in these metres (hex.ts); a globe view (Cesium) needs geographic coordinates.
// Formulas: Snyder, Map Projections: A Working Manual (USGS PP 1395), eqs. 14-3 to 14-21 and 3-16.
// Checked against pyproj by web/scripts/check-geo.mjs (agreement well under 1 m on the grid).

const A = 6378137.0; // WGS84 semi-major axis (m)
const F = 1 / 298.257223563; // WGS84 flattening
const E2 = F * (2 - F);
const E = Math.sqrt(E2);
const RAD = Math.PI / 180;

const LAT0 = 12 * RAD;
const LAT1 = 17.5 * RAD;
const LAT2 = 29.5 * RAD;
const LON0 = -102 * RAD;

function q(phi: number): number {
  const s = Math.sin(phi);
  return (1 - E2) * (s / (1 - E2 * s * s) - (1 / (2 * E)) * Math.log((1 - E * s) / (1 + E * s)));
}

function m(phi: number): number {
  const s = Math.sin(phi);
  return Math.cos(phi) / Math.sqrt(1 - E2 * s * s);
}

const M1 = m(LAT1);
const M2 = m(LAT2);
const Q0 = q(LAT0);
const Q1 = q(LAT1);
const Q2 = q(LAT2);
const N = (M1 * M1 - M2 * M2) / (Q2 - Q1);
const C = M1 * M1 + N * Q1;
const RHO0 = (A * Math.sqrt(C - N * Q0)) / N;

/** Geographic degrees -> Mexico Albers metres [x, y]. */
export function toAlbers(lon: number, lat: number): [number, number] {
  const rho = (A * Math.sqrt(C - N * q(lat * RAD))) / N;
  const theta = N * (lon * RAD - LON0);
  return [rho * Math.sin(theta), RHO0 - rho * Math.cos(theta)];
}

/** Mexico Albers metres -> geographic degrees [lon, lat]. */
export function toLonLat(x: number, y: number): [number, number] {
  const dy = RHO0 - y;
  const rho = Math.sqrt(x * x + dy * dy);
  const theta = Math.atan2(x, dy);
  const qq = (C - (rho * rho * N * N) / (A * A)) / N;
  let phi = Math.asin(Math.max(-1, Math.min(1, qq / 2)));
  for (let i = 0; i < 12; i++) {
    const s = Math.sin(phi);
    const one = 1 - E2 * s * s;
    const step = ((one * one) / (2 * Math.cos(phi))) *
      (qq / (1 - E2) - s / one + (1 / (2 * E)) * Math.log((1 - E * s) / (1 + E * s)));
    phi += step;
    if (Math.abs(step) < 1e-12) break;
  }
  return [(LON0 + theta / N) / RAD, phi / RAD];
}
