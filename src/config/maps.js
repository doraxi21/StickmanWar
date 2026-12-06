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
  '01_meadow_dawn': {
    id: '01_meadow_dawn',
    name: 'Thảo Nguyên Bình Minh',
    skyFill: '#4092d6',
    weather: 'petals',
    particleColor: 'rgba(255, 248, 206, 0.80)',
    plate: './assets/maps/01_meadow_dawn/plate_6400.png',
    layers: {
      sky: './assets/maps/01_meadow_dawn/layer_sky.png',
      mtns: './assets/maps/01_meadow_dawn/layer_mountains_3840.png',
      trees: './assets/maps/01_meadow_dawn/layer_trees_4800.png',
      ground: './assets/maps/01_meadow_dawn/layer_ground_6400.png',
    },
    templates: {
      offline: './assets/maps/01_meadow_dawn/map.offline.json',
      online: './assets/maps/01_meadow_dawn/map.online.json',
    },
    mines: { offline: OFFLINE_MINES, online: ONLINE_MINES },
  },
  '02_canyon_dusk': {
    id: '02_canyon_dusk',
    name: 'Hẻm Núi Hoàng Hôn',
    skyFill: '#441e38',
    weather: 'dust',
    particleColor: 'rgba(248, 210, 152, 0.68)',
    plate: './assets/maps/02_canyon_dusk/plate_6400.png',
    layers: {
      sky: './assets/maps/02_canyon_dusk/layer_sky.png',
      mtns: './assets/maps/02_canyon_dusk/layer_mountains_3840.png',
      trees: './assets/maps/02_canyon_dusk/layer_trees_4800.png',
      ground: './assets/maps/02_canyon_dusk/layer_ground_6400.png',
    },
    templates: {
      offline: './assets/maps/02_canyon_dusk/map.offline.json',
      online: './assets/maps/02_canyon_dusk/map.online.json',
    },
    mines: { offline: OFFLINE_MINES, online: ONLINE_MINES },
  },
  '03_frost': {
    id: '03_frost',
    name: 'Đêm Băng Giá',
    skyFill: '#0b192c',
    weather: 'snow',
    particleColor: 'rgba(232, 250, 255, 0.78)',
    plate: './assets/maps/03_frost/plate_frost_6400.png',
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
    mines: { offline: OFFLINE_MINES, online: ONLINE_MINES },
  },
  '04_arcane_ruins': {
    id: '04_arcane_ruins',
    name: 'Tàn Tích Huyền Bí',
    skyFill: '#100e2a',
    weather: 'mana',
    particleColor: 'rgba(136, 232, 255, 0.82)',
    plate: './assets/maps/04_arcane_ruins/plate_6400.png',
    layers: {
      sky: './assets/maps/04_arcane_ruins/layer_sky.png',
      mtns: './assets/maps/04_arcane_ruins/layer_mountains_3840.png',
      trees: './assets/maps/04_arcane_ruins/layer_trees_4800.png',
      ground: './assets/maps/04_arcane_ruins/layer_ground_6400.png',
    },
    templates: {
      offline: './assets/maps/04_arcane_ruins/map.offline.json',
      online: './assets/maps/04_arcane_ruins/map.online.json',
    },
    mines: { offline: OFFLINE_MINES, online: ONLINE_MINES },
  },
  '05_volcanic_citadel': {
    id: '05_volcanic_citadel',
    name: 'Pháo Đài Dung Nham',
    skyFill: '#1c0a0e',
    weather: 'embers',
    particleColor: 'rgba(255, 168, 72, 0.86)',
    plate: './assets/maps/05_volcanic_citadel/plate_6400.png',
    layers: {
      sky: './assets/maps/05_volcanic_citadel/layer_sky.png',
      mtns: './assets/maps/05_volcanic_citadel/layer_mountains_3840.png',
      trees: './assets/maps/05_volcanic_citadel/layer_trees_4800.png',
      ground: './assets/maps/05_volcanic_citadel/layer_ground_6400.png',
    },
    templates: {
      offline: './assets/maps/05_volcanic_citadel/map.offline.json',
      online: './assets/maps/05_volcanic_citadel/map.online.json',
    },
    mines: { offline: OFFLINE_MINES, online: ONLINE_MINES },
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
