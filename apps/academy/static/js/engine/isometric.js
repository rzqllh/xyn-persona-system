/**
 * XYN Living Academy — 2.5D Isometric Diamond Math & Room Meshes
 * Author: Hibiki Xyn & Miori Xyn
 */

export const ISO_COS = Math.cos(Math.PI / 6); // cos(30 deg) = 0.866025
export const ISO_SIN = Math.sin(Math.PI / 6); // sin(30 deg) = 0.5

export const ROOM_MESHES = {
  courtyard: {
    id: 'courtyard',
    name: 'Central Courtyard',
    buildingType: 'plaza',
    x: 0, y: 0, w: 140, h: 140, z: 0,
    wallHeight: 0,
    roofHeight: 0,
    faction: 'common',
    baseColor: '#162033',
    wallColor: '#1e293b',
    borderColor: '#38bdf8',
    glowColor: 'rgba(56, 189, 248, 0.25)',
  },
  shared_lounge: {
    id: 'shared_lounge',
    name: 'Shared Lounge',
    buildingType: 'lodge',
    x: -20, y: 160, w: 100, h: 80, z: 8,
    wallHeight: 30,
    roofHeight: 22,
    faction: 'common',
    baseColor: '#1e293b',
    wallColor: '#283548',
    borderColor: '#60a5fa',
    glowColor: 'rgba(96, 165, 250, 0.2)',
  },
  game_lounge: {
    id: 'game_lounge',
    name: 'Game Lounge',
    buildingType: 'arcade',
    x: 90, y: 150, w: 90, h: 80, z: 8,
    wallHeight: 28,
    roofHeight: 18,
    faction: 'common',
    baseColor: '#1e1b4b',
    wallColor: '#2e1065',
    borderColor: '#818cf8',
    glowColor: 'rgba(129, 140, 248, 0.25)',
  },
  creative_studio: {
    id: 'creative_studio',
    name: 'Creative Studio',
    buildingType: 'atelier',
    x: -140, y: 90, w: 90, h: 80, z: 8,
    wallHeight: 30,
    roofHeight: 20,
    faction: 'common',
    baseColor: '#0c2d48',
    wallColor: '#075985',
    borderColor: '#38bdf8',
    glowColor: 'rgba(56, 189, 248, 0.25)',
  },
  library_archives: {
    id: 'library_archives',
    name: 'Library Archives',
    buildingType: 'library',
    x: -90, y: -140, w: 95, h: 85, z: 14,
    wallHeight: 40,
    roofHeight: 26,
    faction: 'Hermetica',
    baseColor: '#27272a',
    wallColor: '#3f3f46',
    borderColor: '#f59e0b',
    glowColor: 'rgba(245, 158, 11, 0.25)',
  },
  dorm_astraea: {
    id: 'dorm_astraea',
    name: 'Astraea Dormitory',
    buildingType: 'citadel',
    x: 60, y: -180, w: 125, h: 95, z: 24,
    wallHeight: 48,
    roofHeight: 34,
    faction: 'Astraea',
    baseColor: '#0f172a',
    wallColor: '#1e293b',
    borderColor: '#38bdf8',
    glowColor: 'rgba(56, 189, 248, 0.4)',
  },
  dorm_hermetica: {
    id: 'dorm_hermetica',
    name: 'Hermetica Dormitory',
    buildingType: 'forensics',
    x: -180, y: -60, w: 110, h: 90, z: 20,
    wallHeight: 42,
    roofHeight: 28,
    faction: 'Hermetica',
    baseColor: '#18181b',
    wallColor: '#27272a',
    borderColor: '#fbbf24',
    glowColor: 'rgba(251, 191, 36, 0.35)',
  },
  dorm_valkyrie: {
    id: 'dorm_valkyrie',
    name: 'Valkyrie Dormitory',
    buildingType: 'vanguard',
    x: 180, y: 20, w: 115, h: 90, z: 20,
    wallHeight: 42,
    roofHeight: 24,
    faction: 'Valkyrie',
    baseColor: '#0b192c',
    wallColor: '#172554',
    borderColor: '#2563eb',
    glowColor: 'rgba(37, 99, 235, 0.4)',
  },
};

// Canonical Adjacency Connections for Stone Paths
export const ROOM_CONNECTIONS = [
  ['courtyard', 'shared_lounge'],
  ['courtyard', 'library_archives'],
  ['courtyard', 'game_lounge'],
  ['courtyard', 'dorm_astraea'],
  ['courtyard', 'dorm_hermetica'],
  ['courtyard', 'dorm_valkyrie'],
  ['shared_lounge', 'creative_studio'],
  ['shared_lounge', 'game_lounge'],
  ['creative_studio', 'library_archives'],
];

export function worldToScreen(x, y, z, camera) {
  const sx = (x - y) * ISO_COS * camera.scale + camera.panX;
  const sy = (x + y) * ISO_SIN * camera.scale - (z * camera.scale) + camera.panY;
  return { x: sx, y: sy };
}

export function screenToWorld(sx, sy, camera, assumedZ = 0) {
  const adjY = (sy - camera.panY + (assumedZ * camera.scale)) / (ISO_SIN * camera.scale);
  const adjX = (sx - camera.panX) / (ISO_COS * camera.scale);
  const wx = (adjX + adjY) / 2;
  const wy = (adjY - adjX) / 2;
  return { x: wx, y: wy };
}

export function getRoomPolygon(room, camera) {
  const halfW = room.w / 2;
  const halfH = room.h / 2;
  const corners = [
    { x: room.x - halfW, y: room.y - halfH }, // North corner
    { x: room.x + halfW, y: room.y - halfH }, // East corner
    { x: room.x + halfW, y: room.y + halfH }, // South corner
    { x: room.x - halfW, y: room.y + halfH }, // West corner
  ];

  return corners.map(c => worldToScreen(c.x, c.y, room.z, camera));
}

export function isPointInPolygon(pt, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i].x, yi = poly[i].y;
    const xj = poly[j].x, yj = poly[j].y;
    const intersect = ((yi > pt.y) !== (yj > pt.y)) &&
      (pt.x < (xj - xi) * (pt.y - yi) / (yj - yi) + xi);
    if (intersect) inside = !inside;
  }
  return inside;
}
