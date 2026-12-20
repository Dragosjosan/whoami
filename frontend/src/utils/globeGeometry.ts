export interface ProjectedPoint {
  x: number;
  y: number;
  z: number;
}

const LAND_POLYGONS: number[][][] = [
  [[-168,65],[-140,70],[-125,70],[-95,68],[-80,62],[-65,60],[-55,52],[-66,44],[-75,35],[-81,25],[-83,30],[-97,26],[-97,19],[-88,16],[-83,10],[-78,8],[-84,10],[-92,15],[-105,20],[-112,30],[-117,33],[-124,41],[-125,49],[-135,58],[-152,60],[-165,60]],
  [[-52,60],[-42,60],[-22,70],[-20,81],[-45,83],[-65,78],[-56,70]],
  [[-78,9],[-72,11],[-61,10],[-50,0],[-35,-6],[-38,-14],[-41,-22],[-52,-33],[-63,-41],[-68,-54],[-74,-52],[-73,-40],[-71,-18],[-81,-5],[-79,2]],
  [[-9,37],[-9,43],[-2,43],[-5,48],[2,51],[8,54],[10,58],[5,61],[15,69],[28,71],[32,68],[28,60],[21,55],[29,46],[27,41],[23,37],[19,40],[16,40],[12,44],[15,38],[10,44],[5,43],[0,39],[-5,36]],
  [[-6,50],[1,51],[0,54],[-3,58],[-6,57],[-5,53]],
  [[-10,52],[-6,52],[-6,55],[-10,54]],
  [[-17,15],[-13,28],[-6,36],[10,37],[12,33],[25,32],[33,31],[39,21],[43,12],[51,12],[41,-2],[40,-15],[35,-25],[27,-33],[18,-34],[14,-22],[12,-6],[9,4],[-8,5],[-16,11]],
  [[44,-25],[47,-25],[50,-15],[48,-12],[44,-18]],
  [[27,41],[40,42],[48,45],[55,47],[60,55],[68,68],[90,74],[130,72],[170,66],[162,55],[142,54],[135,44],[129,35],[122,39],[121,31],[114,22],[108,16],[104,10],[100,14],[97,18],[90,22],[80,8],[72,21],[66,25],[56,26],[60,22],[52,15],[43,13],[36,28],[35,36]],
  [[130,31],[133,34],[137,35],[141,38],[145,44],[141,45],[139,40],[135,36],[130,33]],
  [[95,5],[105,-6],[106,-7],[96,2]],
  [[109,-3],[118,-2],[118,5],[110,2]],
  [[120,14],[124,18],[126,8],[122,7]],
  [[114,-22],[122,-17],[131,-12],[136,-12],[142,-11],[149,-20],[153,-28],[150,-37],[140,-38],[132,-32],[122,-34],[115,-34],[113,-26]],
  [[167,-46],[172,-43],[178,-37],[174,-36],[171,-41]],
];

function isPointInsidePolygon(lon: number, lat: number, polygon: number[][]): boolean {
  let inside = false;
  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const xi = polygon[i][0];
    const yi = polygon[i][1];
    const xj = polygon[j][0];
    const yj = polygon[j][1];
    if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi || 1e-9) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

function buildLandDots(count: number): [number, number, number][] {
  const points: [number, number, number][] = [];
  const goldenAngle = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < count; i++) {
    const y = 1 - (i / (count - 1)) * 2;
    const radius = Math.sqrt(Math.max(0, 1 - y * y));
    const theta = goldenAngle * i;
    const lat = (Math.asin(y) * 180) / Math.PI;
    const lon =
      (((Math.atan2(Math.sin(theta) * radius, Math.cos(theta) * radius) * 180) / Math.PI + 540) %
        360) -
      180;
    for (const polygon of LAND_POLYGONS) {
      if (isPointInsidePolygon(lon, lat, polygon)) {
        const latRad = (lat * Math.PI) / 180;
        points.push([Math.cos(latRad), Math.sin(latRad), (lon * Math.PI) / 180]);
        break;
      }
    }
  }
  return points;
}

export const LAND_DOTS = buildLandDots(6000);

export function projectPoint(
  cosLat: number,
  sinLat: number,
  lonRad: number,
  centerLatRad: number,
  centerLonRad: number,
): ProjectedPoint {
  const delta = lonRad - centerLonRad;
  return {
    x: cosLat * Math.sin(delta),
    y: Math.cos(centerLatRad) * sinLat - Math.sin(centerLatRad) * cosLat * Math.cos(delta),
    z: Math.sin(centerLatRad) * sinLat + Math.cos(centerLatRad) * cosLat * Math.cos(delta),
  };
}
