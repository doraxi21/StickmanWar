// 7-Zone World Geometry (3200x360 logical / 6400x720 HD render) & Map Registry (Offline asymmetric vs Online symmetric!)

export const VIEW_W = 640;
export const VIEW_H = 360;
export const RENDER_SCALE = 2; // Native 1280x720 HD Hi-Bit canvas backing buffer!
export const WORLD_W = 3200;
export const CENTER_X = 1600;
export const GROUND_TOP = 224;
export const GROUND_BOT = 346;

export const ZONES = {
  SAFE_L: 120,
  STATUE_L: 380,
  DEF_L: 640,
  ATK_L: 1120,
  CENTER_X: 1600,
  ATK_R: 2080,
  DEF_R: 2560,
  STATUE_R: 2820,
  SAFE_R: 3080,
};

// Offline mines: Player #1 behind Statue in Defense; Bot #1 sheltered in Safe Zone for challenge
export const OFFLINE_MINES = [
  { side: 0, zone: 'behind_statue', x: 265,  y: 268 },
  { side: 0, zone: 'border',        x: 625,  y: 318 },
  { side: 0, zone: 'attack',        x: 825,  y: 256 },
  { side: 0, zone: 'attack',        x: 1020, y: 320 },
  { side: 1, zone: 'safe',          x: 3138, y: 262 },
  { side: 1, zone: 'border',        x: 2575, y: 318 },
  { side: 1, zone: 'attack',        x: 2375, y: 256 },
  { side: 1, zone: 'attack',        x: 2180, y: 320 },
];

// Online mines: 100% mirror-symmetric for fair PvP!
export const ONLINE_MINES = [
  { side: 0, zone: 'behind_statue', x: 265,  y: 268 },
  { side: 0, zone: 'border',        x: 625,  y: 318 },
  { side: 0, zone: 'attack',        x: 825,  y: 256 },
  { side: 0, zone: 'attack',        x: 1020, y: 320 },
  { side: 1, zone: 'behind_statue', x: 2935, y: 268 },
  { side: 1, zone: 'border',        x: 2575, y: 318 },
  { side: 1, zone: 'attack',        x: 2375, y: 256 },
  { side: 1, zone: 'attack',        x: 2180, y: 320 },
];

export const MAPS = {
  '03_frost': {
    id: '03_frost',
    name: 'Đêm Băng Giá (Frost Night)',
    skyFill: '#0b192c',
    weather: 'snow',
    mapBuff: { id: 'frost_chill', note: 'Bản đồ chuẩn mẫu 7 khu (6400×720 HD)' },
    layers: {
      sky: './assets/maps/03_frost/layer_sky_moon.png',
      mtns: './assets/maps/03_frost/layer_mountains_3840.png',
      trees: './assets/maps/03_frost/layer_trees_4800.png',
      ground: './assets/maps/03_frost/layer_ground_6400.png',
    },
    templates: {
      offline: './assets/maps/03_frost/map.offline.json',
      online: './assets/maps/03_frost/map.online.json',
    },
    mines: {
      offline: OFFLINE_MINES,
      online: ONLINE_MINES,
    },
  },
};

export function getMapConfig(mapId = '03_frost', mode = 'offline') {
  const m = MAPS[mapId] || MAPS['03_frost'];
  return {
    ...m,
    mode,
    activeMines: (mode === 'online' ? m.mines.online : m.mines.offline).map(slot => ({ ...slot })),
  };
}
