/**
 * XYN Living Academy — 2.5D Isometric World Renderer v2.1
 * Rebuilt by: Hibiki Xyn & Miori Xyn
 * Replaces flat diagrammatic slabs with rich spatial architecture:
 * Astraea Citadel, Hermetica Forensics, Valkyrie Vanguard, Central Courtyard Fountain,
 * cobblestone flagstones, landscaped trees, lantern posts, and atmospheric lighting.
 */

import {
  ROOM_MESHES,
  ROOM_CONNECTIONS,
  worldToScreen,
  getRoomPolygon,
} from './isometric.js';

export class WorldRenderer {
  constructor(canvas, camera, entities) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.camera = camera;
    this.entities = entities;

    this.selectedRoomId = 'courtyard';
    this.hoveredRoomId = null;

    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.lastTime = performance.now();
    this.isRunning = false;

    this.resize();
  }

  resize() {
    const rect = this.canvas.parentElement.getBoundingClientRect();
    this.width = rect.width;
    this.height = rect.height;

    this.canvas.width = this.width * this.dpr;
    this.canvas.height = this.height * this.dpr;
    this.canvas.style.width = `${this.width}px`;
    this.canvas.style.height = `${this.height}px`;

    this.ctx.resetTransform();
    this.ctx.scale(this.dpr, this.dpr);
    this.camera.resize(this.width, this.height);
  }

  start() {
    if (this.isRunning) return;
    this.isRunning = true;
    this.lastTime = performance.now();
    this._loop();
  }

  stop() {
    this.isRunning = false;
  }

  _loop() {
    if (!this.isRunning) return;
    const now = performance.now();
    const deltaMs = now - this.lastTime;
    this.lastTime = now;

    this.camera.update();
    this.entities.update(deltaMs);
    this.render(now / 1000);

    requestAnimationFrame(() => this._loop());
  }

  render(timeSec) {
    const ctx = this.ctx;
    const camera = this.camera;

    ctx.clearRect(0, 0, this.width, this.height);

    // 1. Environmental Backdrop & Terrain Plinth
    this._drawTerrain(ctx, camera, timeSec);

    // 2. Inter-Building Cobblestone Walkways & Lamp Posts
    this._drawPathways(ctx, camera, timeSec);

    // 3. Buildings & Courtyard (sorted by isometric depth)
    const sortedRooms = Object.values(ROOM_MESHES).sort((a, b) => {
      return (a.y + a.x) - (b.y + b.x);
    });

    sortedRooms.forEach((room) => {
      if (room.id === 'courtyard') {
        this._drawCourtyardPlaza(ctx, room, camera, timeSec);
      } else {
        this._drawBuilding(ctx, room, camera, timeSec);
      }
    });

    // 4. Character Holo-Tokens & Presences
    this.entities.render(ctx, camera, timeSec);

    // 5. Floating Architectural Room Labels
    sortedRooms.forEach((room) => {
      this._drawRoomLabel(ctx, room, camera);
    });
  }

  /* -------------------------------------------------------------------------
   * 1. TERRAIN & AMBIENT GROUND
   * ------------------------------------------------------------------------- */
  _drawTerrain(ctx, camera, timeSec) {
    ctx.save();

    // Subtle isometric baseline grid
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.035)';
    ctx.lineWidth = 1;

    const gridSize = 40;
    const range = 520;

    for (let x = -range; x <= range; x += gridSize) {
      const p1 = worldToScreen(x, -range, 0, camera);
      const p2 = worldToScreen(x, range, 0, camera);
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
    }

    for (let y = -range; y <= range; y += gridSize) {
      const p1 = worldToScreen(-range, y, 0, camera);
      const p2 = worldToScreen(range, y, 0, camera);
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
    }

    // Academy Central Ground Foundation Ring
    const center = worldToScreen(0, 0, -2, camera);
    const radX = 360 * camera.scale;
    const radY = 190 * camera.scale;

    const grad = ctx.createRadialGradient(center.x, center.y, 10, center.x, center.y, radX);
    grad.addColorStop(0, 'rgba(15, 23, 42, 0.65)');
    grad.addColorStop(0.65, 'rgba(10, 16, 28, 0.45)');
    grad.addColorStop(1, 'transparent');

    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.ellipse(center.x, center.y, radX, radY, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  /* -------------------------------------------------------------------------
   * 2. COBBLESTONE WALKWAYS & LANTERNS
   * ------------------------------------------------------------------------- */
  _drawPathways(ctx, camera, timeSec) {
    ctx.save();
    const scale = camera.scale;

    ROOM_CONNECTIONS.forEach(([fromId, toId]) => {
      const r1 = ROOM_MESHES[fromId];
      const r2 = ROOM_MESHES[toId];
      if (!r1 || !r2) return;

      const p1 = worldToScreen(r1.x, r1.y, 0, camera);
      const p2 = worldToScreen(r2.x, r2.y, 0, camera);

      // Cobblestone path base border (wide stone curbing)
      ctx.lineWidth = Math.max(8, 14 * scale);
      ctx.strokeStyle = '#0f172a';
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();

      // Flagstone paving surface
      ctx.lineWidth = Math.max(5, 10 * scale);
      ctx.strokeStyle = '#1e293b';
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();

      // Pavement centerline joint dashes
      ctx.lineWidth = Math.max(1, 2 * scale);
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.22)';
      ctx.setLineDash([4 * scale, 6 * scale]);
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
      ctx.setLineDash([]);

      // Midpoint Lantern Post
      const midX = (p1.x + p2.x) / 2;
      const midY = (p1.y + p2.y) / 2;
      const lanternRad = Math.max(2, 3.5 * scale);

      // Soft lantern light halo
      const haloGrad = ctx.createRadialGradient(midX, midY - 6 * scale, 1, midX, midY - 6 * scale, 16 * scale);
      haloGrad.addColorStop(0, 'rgba(251, 191, 36, 0.45)');
      haloGrad.addColorStop(1, 'transparent');
      ctx.fillStyle = haloGrad;
      ctx.beginPath();
      ctx.arc(midX, midY - 6 * scale, 16 * scale, 0, Math.PI * 2);
      ctx.fill();

      // Lantern post
      ctx.strokeStyle = '#475569';
      ctx.lineWidth = Math.max(1, 2 * scale);
      ctx.beginPath();
      ctx.moveTo(midX, midY);
      ctx.lineTo(midX, midY - (8 * scale));
      ctx.stroke();

      // Lantern bulb
      ctx.fillStyle = '#fbbf24';
      ctx.beginPath();
      ctx.arc(midX, midY - (8 * scale), lanternRad, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.restore();
  }

  /* -------------------------------------------------------------------------
   * 3. CENTRAL COURTYARD (HEART OF ACADEMY)
   * ------------------------------------------------------------------------- */
  _drawCourtyardPlaza(ctx, room, camera, timeSec) {
    const poly = getRoomPolygon(room, camera);
    const scale = camera.scale;
    const isSelected = this.selectedRoomId === room.id;
    const isHovered = this.hoveredRoomId === room.id;

    ctx.save();

    // 1. Courtyard Paved Ground Polygon
    ctx.beginPath();
    ctx.moveTo(poly[0].x, poly[0].y);
    for (let i = 1; i < poly.length; i++) {
      ctx.lineTo(poly[i].x, poly[i].y);
    }
    ctx.closePath();

    const plazaGrad = ctx.createLinearGradient(poly[0].x, poly[0].y, poly[2].x, poly[2].y);
    plazaGrad.addColorStop(0, '#152033');
    plazaGrad.addColorStop(1, '#0c1322');
    ctx.fillStyle = plazaGrad;
    ctx.fill();

    // Stone curbing border
    ctx.lineWidth = isSelected ? 3 : isHovered ? 2 : 1.5;
    ctx.strokeStyle = isSelected ? '#ffffff' : isHovered ? '#38bdf8' : 'rgba(56, 189, 248, 0.4)';
    if (isSelected || isHovered) {
      ctx.shadowColor = 'rgba(56, 189, 248, 0.4)';
      ctx.shadowBlur = 14;
    }
    ctx.stroke();
    ctx.shadowBlur = 0;

    // 2. Corner Landscaped Gardens & Academy Trees
    const cornerOffsets = [
      { wx: -50, wy: -50 },
      { wx: 50, wy: -50 },
      { wx: -50, wy: 50 },
      { wx: 50, wy: 50 },
    ];

    cornerOffsets.forEach(({ wx, wy }) => {
      const p = worldToScreen(room.x + wx, room.y + wy, 0, camera);

      // Lawn patch (isometric diamond)
      const lawnW = 28 * scale;
      const lawnH = 14 * scale;
      ctx.fillStyle = '#14532d'; // Deep lush academy green
      ctx.beginPath();
      ctx.ellipse(p.x, p.y, lawnW, lawnH, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#22c55e';
      ctx.lineWidth = 1;
      ctx.stroke();

      // Stylized 2.5D Tree
      this._drawTree(ctx, p.x, p.y, scale, timeSec);
    });

    // 3. Central Grand Water Fountain
    const center = worldToScreen(room.x, room.y, 0, camera);
    this._drawFountain(ctx, center.x, center.y, scale, timeSec);

    ctx.restore();
  }

  _drawTree(ctx, x, y, scale, timeSec) {
    // Tree Shadow
    ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
    ctx.beginPath();
    ctx.ellipse(x + 4 * scale, y + 2 * scale, 12 * scale, 6 * scale, 0, 0, Math.PI * 2);
    ctx.fill();

    // Tree Trunk
    ctx.strokeStyle = '#78350f';
    ctx.lineWidth = Math.max(2, 3.5 * scale);
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x, y - (16 * scale));
    ctx.stroke();

    // Tiered Foliage Spheres
    const treeSway = Math.sin(timeSec * 1.5 + x) * (1.2 * scale);
    const crownY = y - (18 * scale) + treeSway;

    // Bottom foliage disc
    ctx.fillStyle = '#166534';
    ctx.beginPath();
    ctx.ellipse(x, crownY + (4 * scale), 14 * scale, 9 * scale, 0, 0, Math.PI * 2);
    ctx.fill();

    // Middle foliage disc
    ctx.fillStyle = '#15803d';
    ctx.beginPath();
    ctx.ellipse(x, crownY - (2 * scale), 12 * scale, 8 * scale, 0, 0, Math.PI * 2);
    ctx.fill();

    // Top foliage crown with sun specular
    ctx.fillStyle = '#22c55e';
    ctx.beginPath();
    ctx.ellipse(x - 2 * scale, crownY - (6 * scale), 8 * scale, 5 * scale, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  _drawFountain(ctx, x, y, scale, timeSec) {
    const baseW = 34 * scale;
    const baseH = 18 * scale;

    // 1. Outer Stone Rim Basin
    ctx.fillStyle = '#334155';
    ctx.beginPath();
    ctx.ellipse(x, y, baseW, baseH, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#64748b';
    ctx.lineWidth = Math.max(1.5, 2.5 * scale);
    ctx.stroke();

    // 2. Cyan Water Pool
    const poolW = baseW - (4 * scale);
    const poolH = baseH - (2.5 * scale);
    const waterGrad = ctx.createRadialGradient(x, y, 2, x, y, poolW);
    waterGrad.addColorStop(0, '#38bdf8');
    waterGrad.addColorStop(0.7, '#0284c7');
    waterGrad.addColorStop(1, '#0c4a6e');
    ctx.fillStyle = waterGrad;
    ctx.beginPath();
    ctx.ellipse(x, y, poolW, poolH, 0, 0, Math.PI * 2);
    ctx.fill();

    // 3. Animated Concentric Water Ripples
    const ripPhase1 = (timeSec * 1.2) % 1.0;
    const ripPhase2 = ((timeSec * 1.2) + 0.5) % 1.0;

    [ripPhase1, ripPhase2].forEach((phase) => {
      ctx.strokeStyle = `rgba(255, 255, 255, ${0.45 * (1 - phase)})`;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.ellipse(x, y, poolW * phase, poolH * phase, 0, 0, Math.PI * 2);
      ctx.stroke();
    });

    // 4. Center Carved Stone Pedestal
    ctx.fillStyle = '#475569';
    ctx.beginPath();
    ctx.ellipse(x, y - (4 * scale), 8 * scale, 4 * scale, 0, 0, Math.PI * 2);
    ctx.fill();

    // 5. Water Jet Spout & Spray Plume
    const sprayH = 14 * scale;
    const spoutGrad = ctx.createLinearGradient(x, y - 4 * scale, x, y - 4 * scale - sprayH);
    spoutGrad.addColorStop(0, 'rgba(56, 189, 248, 0.85)');
    spoutGrad.addColorStop(1, 'rgba(255, 255, 255, 0.95)');

    ctx.strokeStyle = spoutGrad;
    ctx.lineWidth = Math.max(1.5, 2.5 * scale);
    ctx.beginPath();
    ctx.moveTo(x, y - 4 * scale);
    ctx.lineTo(x, y - 4 * scale - sprayH);
    ctx.stroke();

    // Mist droplets
    ctx.fillStyle = 'rgba(255, 255, 255, 0.8)';
    ctx.beginPath();
    ctx.arc(x, y - 4 * scale - sprayH, 2.5 * scale, 0, Math.PI * 2);
    ctx.fill();
  }

  /* -------------------------------------------------------------------------
   * 4. 2.5D BUILDING RENDERING (ARCHITECTURAL WINGS)
   * ------------------------------------------------------------------------- */
  _drawBuilding(ctx, room, camera, timeSec) {
    const scale = camera.scale;
    const isSelected = this.selectedRoomId === room.id;
    const isHovered = this.hoveredRoomId === room.id;

    const halfW = room.w / 2;
    const halfH = room.h / 2;
    const wallH = (room.wallHeight || 36) * scale;
    const roofH = (room.roofHeight || 24) * scale;
    const baseZ = room.z;

    // Floor Base Coordinates (Elevation z = room.z)
    const northPt = worldToScreen(room.x, room.y - halfH, baseZ, camera);
    const eastPt  = worldToScreen(room.x + halfW, room.y, baseZ, camera);
    const southPt = worldToScreen(room.x, room.y + halfH, baseZ, camera);
    const westPt  = worldToScreen(room.x - halfW, room.y, baseZ, camera);

    // Wall Top Coordinates (Elevation z = room.z + wallHeight)
    const northTop = { x: northPt.x, y: northPt.y - wallH };
    const eastTop  = { x: eastPt.x,  y: eastPt.y  - wallH };
    const southTop = { x: southPt.x, y: southPt.y - wallH };
    const westTop  = { x: westPt.x,  y: westPt.y  - wallH };

    // Roof Peak Coordinate (Apex of the hip / gable roof)
    const roofApex = { x: southPt.x, y: (northTop.y + southTop.y) / 2 - roofH };

    ctx.save();

    // 1. Cast Ground Shadow (Anchors building to floor plane)
    const groundShadow = worldToScreen(room.x + 12, room.y + 12, 0, camera);
    ctx.fillStyle = 'rgba(0, 0, 0, 0.42)';
    ctx.beginPath();
    ctx.ellipse(groundShadow.x, groundShadow.y, (room.w * 0.65) * scale, (room.h * 0.38) * scale, 0, 0, Math.PI * 2);
    ctx.fill();

    // 2. Foundation Plinth (Base masonry from ground to baseZ)
    if (baseZ > 0) {
      const dropH = baseZ * scale;
      // Front-Right Foundation
      ctx.fillStyle = '#090d16';
      ctx.beginPath();
      ctx.moveTo(eastPt.x, eastPt.y);
      ctx.lineTo(southPt.x, southPt.y);
      ctx.lineTo(southPt.x, southPt.y + dropH);
      ctx.lineTo(eastPt.x, eastPt.y + dropH);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.08)';
      ctx.stroke();

      // Front-Left Foundation
      ctx.fillStyle = '#0e1726';
      ctx.beginPath();
      ctx.moveTo(westPt.x, westPt.y);
      ctx.lineTo(southPt.x, southPt.y);
      ctx.lineTo(southPt.x, southPt.y + dropH);
      ctx.lineTo(westPt.x, westPt.y + dropH);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.08)';
      ctx.stroke();
    }

    // 3. FRONT-LEFT WALL (Facing South-West)
    const leftWallGrad = ctx.createLinearGradient(westPt.x, westTop.y, southPt.x, southPt.y);
    leftWallGrad.addColorStop(0, room.wallColor || '#1e293b');
    leftWallGrad.addColorStop(1, '#0a0f1d');
    ctx.fillStyle = leftWallGrad;
    ctx.beginPath();
    ctx.moveTo(westPt.x, westPt.y);
    ctx.lineTo(southPt.x, southPt.y);
    ctx.lineTo(southTop.x, southTop.y);
    ctx.lineTo(westTop.x, westTop.y);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.06)';
    ctx.stroke();

    // 4. FRONT-RIGHT WALL (Facing South-East — Primary Sunlit Facade)
    const rightWallGrad = ctx.createLinearGradient(southPt.x, southTop.y, eastPt.x, eastPt.y);
    rightWallGrad.addColorStop(0, '#111928');
    rightWallGrad.addColorStop(1, room.wallColor || '#1e293b');
    ctx.fillStyle = rightWallGrad;
    ctx.beginPath();
    ctx.moveTo(southPt.x, southPt.y);
    ctx.lineTo(eastPt.x, eastPt.y);
    ctx.lineTo(eastTop.x, eastTop.y);
    ctx.lineTo(southTop.x, southTop.y);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.08)';
    ctx.stroke();

    // 5. Windows & Grand Entrance Portico on Front Facades
    this._drawFacadeDetails(ctx, room, westPt, southPt, eastPt, westTop, southTop, eastTop, scale, timeSec);

    // 6. ROOF STRUCTURE (Sloped Architectural Tiers)
    this._drawRoof(ctx, room, northTop, eastTop, southTop, westTop, roofApex, scale, timeSec, isSelected, isHovered);

    // 7. Rooftop Architectural Landmark (Dome / Spire / Antenna)
    this._drawRooftopLandmark(ctx, room, roofApex, scale, timeSec);

    ctx.restore();
  }

  _drawFacadeDetails(ctx, room, westPt, southPt, eastPt, westTop, southTop, eastTop, scale, timeSec) {
    const bType = room.buildingType;

    // Midpoint of front-right wall (Main entrance position)
    const doorX = (southPt.x + eastPt.x) / 2;
    const doorY = (southPt.y + eastPt.y) / 2;
    const doorW = 10 * scale;
    const doorH = 18 * scale;

    // 1. Entrance Doorway
    ctx.fillStyle = '#050811';
    ctx.beginPath();
    ctx.rect(doorX - doorW / 2, doorY - doorH, doorW, doorH);
    ctx.fill();
    ctx.strokeStyle = room.borderColor;
    ctx.lineWidth = 1.2;
    ctx.stroke();

    // Warm Interior Light spill from doorway
    const doorGlow = ctx.createRadialGradient(doorX, doorY - doorH / 2, 2, doorX, doorY - doorH / 2, 16 * scale);
    doorGlow.addColorStop(0, room.borderColor);
    doorGlow.addColorStop(1, 'transparent');
    ctx.fillStyle = doorGlow;
    ctx.beginPath();
    ctx.arc(doorX, doorY - doorH / 2, 14 * scale, 0, Math.PI * 2);
    ctx.fill();

    // 2. Facade Windows (Left & Right)
    const windowColor = room.borderColor;

    // Window 1 (Left facade)
    const win1X = (westPt.x + southPt.x) / 2;
    const win1Y = ((westPt.y + southPt.y) / 2) - (12 * scale);
    const winW = 8 * scale;
    const winH = 12 * scale;

    ctx.fillStyle = 'rgba(10, 16, 28, 0.9)';
    ctx.fillRect(win1X - winW / 2, win1Y - winH / 2, winW, winH);
    ctx.strokeStyle = windowColor;
    ctx.lineWidth = 1;
    ctx.strokeRect(win1X - winW / 2, win1Y - winH / 2, winW, winH);

    // Glowing window glass
    const winGrad = ctx.createLinearGradient(win1X, win1Y - winH / 2, win1X, win1Y + winH / 2);
    winGrad.addColorStop(0, windowColor);
    winGrad.addColorStop(1, 'rgba(15, 23, 42, 0.4)');
    ctx.fillStyle = winGrad;
    ctx.fillRect(win1X - winW / 2 + 1, win1Y - winH / 2 + 1, winW - 2, winH - 2);

    // Window 2 (Right facade next to door)
    const win2X = doorX + (16 * scale);
    const win2Y = doorY - (14 * scale);
    ctx.fillStyle = 'rgba(10, 16, 28, 0.9)';
    ctx.fillRect(win2X - winW / 2, win2Y - winH / 2, winW, winH);
    ctx.strokeStyle = windowColor;
    ctx.strokeRect(win2X - winW / 2, win2Y - winH / 2, winW, winH);
    ctx.fillStyle = winGrad;
    ctx.fillRect(win2X - winW / 2 + 1, win2Y - winH / 2 + 1, winW - 2, winH - 2);

    // Specific Wing Ornamentation
    if (bType === 'citadel') {
      // Astraea Sovereign Silver Pillars (Colonnade)
      [-12, 12].forEach((offset) => {
        ctx.fillStyle = '#cbd5e1';
        ctx.fillRect(doorX + (offset * scale) - 1.5, doorY - (22 * scale), 3 * scale, 22 * scale);
      });
    } else if (bType === 'forensics') {
      // Hermetica Twin Wall Braziers with animated flame flicker
      [-10, 10].forEach((offset) => {
        const flameY = doorY - (14 * scale) + Math.sin(timeSec * 8 + offset) * (1.5 * scale);
        ctx.fillStyle = '#fbbf24';
        ctx.beginPath();
        ctx.arc(doorX + (offset * scale), flameY, 2.5 * scale, 0, Math.PI * 2);
        ctx.fill();
      });
    } else if (bType === 'vanguard') {
      // Valkyrie Illuminated Horizontal Data Strips
      ctx.strokeStyle = '#60a5fa';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(westTop.x + 8 * scale, westTop.y + 6 * scale);
      ctx.lineTo(southTop.x - 8 * scale, southTop.y + 6 * scale);
      ctx.stroke();
    }
  }

  _drawRoof(ctx, room, northTop, eastTop, southTop, westTop, roofApex, scale, timeSec, isSelected, isHovered) {
    const isSpecialist = room.id.startsWith('dorm_');

    // Roof Slope Left (WestTop to SouthTop to Apex)
    ctx.beginPath();
    ctx.moveTo(westTop.x, westTop.y);
    ctx.lineTo(southTop.x, southTop.y);
    ctx.lineTo(roofApex.x, roofApex.y);
    ctx.closePath();

    const roofLeftGrad = ctx.createLinearGradient(westTop.x, westTop.y, roofApex.x, roofApex.y);
    roofLeftGrad.addColorStop(0, room.baseColor);
    roofLeftGrad.addColorStop(1, '#0a101d');
    ctx.fillStyle = roofLeftGrad;
    ctx.fill();
    ctx.strokeStyle = isSelected ? '#ffffff' : isHovered ? room.borderColor : 'rgba(255, 255, 255, 0.12)';
    ctx.lineWidth = 1;
    ctx.stroke();

    // Roof Slope Right (SouthTop to EastTop to Apex)
    ctx.beginPath();
    ctx.moveTo(southTop.x, southTop.y);
    ctx.lineTo(eastTop.x, eastTop.y);
    ctx.lineTo(roofApex.x, roofApex.y);
    ctx.closePath();

    const roofRightGrad = ctx.createLinearGradient(eastTop.x, eastTop.y, roofApex.x, roofApex.y);
    roofRightGrad.addColorStop(0, room.wallColor || room.baseColor);
    roofRightGrad.addColorStop(1, '#050811');
    ctx.fillStyle = roofRightGrad;
    ctx.fill();
    ctx.strokeStyle = isSelected ? '#ffffff' : isHovered ? room.borderColor : 'rgba(255, 255, 255, 0.14)';
    ctx.stroke();

    // Roof Back Slopes (NorthTop to WestTop, NorthTop to EastTop)
    ctx.beginPath();
    ctx.moveTo(northTop.x, northTop.y);
    ctx.lineTo(westTop.x, westTop.y);
    ctx.lineTo(roofApex.x, roofApex.y);
    ctx.closePath();
    ctx.fillStyle = '#060913';
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(northTop.x, northTop.y);
    ctx.lineTo(eastTop.x, eastTop.y);
    ctx.lineTo(roofApex.x, roofApex.y);
    ctx.closePath();
    ctx.fillStyle = '#04060c';
    ctx.fill();

    // Roof Ridge Highlighting
    if (isSelected || isHovered) {
      ctx.save();
      ctx.strokeStyle = room.borderColor;
      ctx.lineWidth = isSelected ? 2.5 : 1.8;
      ctx.shadowColor = room.glowColor;
      ctx.shadowBlur = isSelected ? 18 : 10;
      ctx.beginPath();
      ctx.moveTo(southTop.x, southTop.y);
      ctx.lineTo(roofApex.x, roofApex.y);
      ctx.stroke();
      ctx.restore();
    }
  }

  _drawRooftopLandmark(ctx, room, apex, scale, timeSec) {
    const bType = room.buildingType;

    if (bType === 'citadel') {
      // Astraea Grand Sovereign Astronomy Dome
      const domeRad = 16 * scale;
      const domeY = apex.y - (6 * scale);

      // Silver dome hemisphere
      const domeGrad = ctx.createRadialGradient(apex.x - 3 * scale, domeY - 5 * scale, 2, apex.x, domeY, domeRad);
      domeGrad.addColorStop(0, '#f8fafc');
      domeGrad.addColorStop(0.5, '#38bdf8');
      domeGrad.addColorStop(1, '#0f172a');
      ctx.fillStyle = domeGrad;
      ctx.beginPath();
      ctx.arc(apex.x, domeY, domeRad, Math.PI, 0, false);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = '#e2e8f0';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      // Rotating celestial meridian ring
      const ringW = domeRad * 1.35;
      const ringH = (domeRad * 0.45) * Math.cos(timeSec * 0.7);
      ctx.strokeStyle = '#38bdf8';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.ellipse(apex.x, domeY, ringW, Math.abs(ringH), 0, 0, Math.PI * 2);
      ctx.stroke();

      // Spire Finial
      ctx.strokeStyle = '#f8fafc';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(apex.x, domeY - domeRad);
      ctx.lineTo(apex.x, domeY - domeRad - (8 * scale));
      ctx.stroke();

    } else if (bType === 'forensics') {
      // Hermetica Alchemical Copper Spire Chimney
      const spireH = 22 * scale;
      ctx.fillStyle = '#b45309';
      ctx.beginPath();
      ctx.moveTo(apex.x - (4 * scale), apex.y);
      ctx.lineTo(apex.x, apex.y - spireH);
      ctx.lineTo(apex.x + (4 * scale), apex.y);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = '#fbbf24';
      ctx.lineWidth = 1;
      ctx.stroke();

      // Glowing alchemical particle
      const pulse = Math.sin(timeSec * 4) * 0.4 + 0.6;
      ctx.fillStyle = `rgba(245, 158, 11, ${pulse})`;
      ctx.beginPath();
      ctx.arc(apex.x, apex.y - spireH, 2.5 * scale, 0, Math.PI * 2);
      ctx.fill();

    } else if (bType === 'vanguard') {
      // Valkyrie High-Tech Communications Antenna & Blinking Beacon
      const mastH = 26 * scale;
      ctx.strokeStyle = '#94a3b8';
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.moveTo(apex.x, apex.y);
      ctx.lineTo(apex.x, apex.y - mastH);
      ctx.stroke();

      // Horizontal antenna crossbars
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(apex.x - (8 * scale), apex.y - mastH + (6 * scale));
      ctx.lineTo(apex.x + (8 * scale), apex.y - mastH + (6 * scale));
      ctx.moveTo(apex.x - (5 * scale), apex.y - mastH + (12 * scale));
      ctx.lineTo(apex.x + (5 * scale), apex.y - mastH + (12 * scale));
      ctx.stroke();

      // Blinking Pulse Beacon
      const isBeaconOn = Math.floor(timeSec * 2.2) % 2 === 0;
      ctx.fillStyle = isBeaconOn ? '#38bdf8' : '#1e3a8a';
      ctx.beginPath();
      ctx.arc(apex.x, apex.y - mastH, 3 * scale, 0, Math.PI * 2);
      ctx.fill();
      if (isBeaconOn) {
        ctx.shadowColor = '#38bdf8';
        ctx.shadowBlur = 10;
        ctx.stroke();
        ctx.shadowBlur = 0;
      }
    } else if (bType === 'lodge') {
      // Shared Lounge Hearth Chimney with rising smoke
      const chimX = apex.x + (14 * scale);
      const chimY = apex.y;
      ctx.fillStyle = '#334155';
      ctx.fillRect(chimX - (3 * scale), chimY - (12 * scale), 6 * scale, 12 * scale);
      ctx.strokeStyle = '#64748b';
      ctx.strokeRect(chimX - (3 * scale), chimY - (12 * scale), 6 * scale, 12 * scale);

      // Soft smoke drift
      const smokeOffset = (timeSec * 8) % 18;
      ctx.fillStyle = `rgba(203, 213, 225, ${0.4 * (1 - smokeOffset / 18)})`;
      ctx.beginPath();
      ctx.arc(chimX + Math.sin(timeSec * 2) * 3, chimY - (14 * scale) - smokeOffset, 4 * scale, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  /* -------------------------------------------------------------------------
   * 5. ARCHITECTURAL ROOM TITLE & ZONE BADGES
   * ------------------------------------------------------------------------- */
  _drawRoomLabel(ctx, room, camera) {
    const scale = camera.scale;
    const isSelected = this.selectedRoomId === room.id;
    const isHovered = this.hoveredRoomId === room.id;

    const wallH = (room.wallHeight || 30) * scale;
    const roofH = (room.roofHeight || 20) * scale;
    const centerScreen = worldToScreen(room.x, room.y, room.z, camera);

    // Position label above roof apex (or top edge for plaza)
    let labelY = centerScreen.y - wallH - roofH - (16 * scale);
    if (room.id === 'courtyard') {
      labelY = centerScreen.y - (56 * scale);
    }
    const labelX = centerScreen.x;

    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    const fontSize = Math.max(10, Math.round(11 * scale));
    const title = room.name;
    const faction = room.faction.toUpperCase();

    ctx.font = `bold ${fontSize}px "Cinzel", "Playfair Display", serif`;
    const textW = ctx.measureText(title).width;
    const pillW = textW + (20 * scale);
    const pillH = (18 * scale);

    // Pill background
    ctx.fillStyle = isSelected ? 'rgba(15, 23, 42, 0.95)' : isHovered ? 'rgba(15, 23, 42, 0.85)' : 'rgba(10, 16, 28, 0.72)';
    ctx.strokeStyle = isSelected ? '#ffffff' : isHovered ? room.borderColor : 'rgba(255, 255, 255, 0.12)';
    ctx.lineWidth = isSelected ? 2 : 1;
    ctx.beginPath();
    ctx.roundRect(labelX - pillW / 2, labelY - pillH / 2, pillW, pillH, 8);
    ctx.fill();
    ctx.stroke();

    // Title Text
    ctx.fillStyle = isSelected ? '#ffffff' : '#f8fafc';
    ctx.fillText(title, labelX, labelY);

    // Faction Tag Subtitle
    const subSize = Math.max(7, Math.round(7.5 * scale));
    ctx.font = `600 ${subSize}px "JetBrains Mono", monospace`;
    ctx.fillStyle = room.borderColor;
    ctx.fillText(faction, labelX, labelY + (12 * scale));

    ctx.restore();
  }
}
