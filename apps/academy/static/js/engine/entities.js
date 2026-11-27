/**
 * XYN Living Academy — Character Tokens & Speech Balloon Manager
 * Author: Hibiki Xyn & Miori Xyn
 */

import { worldToScreen, ROOM_MESHES } from './isometric.js';

export const DORM_COLORS = {
  Astraea: {
    base: '#0f172a',
    accent: '#38bdf8',
    glow: 'rgba(56, 189, 248, 0.45)',
    border: '#7dd3fc',
  },
  Hermetica: {
    base: '#18181b',
    accent: '#f59e0b',
    glow: 'rgba(245, 158, 11, 0.45)',
    border: '#fbbf24',
  },
  Valkyrie: {
    base: '#0b192c',
    accent: '#2563eb',
    glow: 'rgba(37, 99, 235, 0.5)',
    border: '#60a5fa',
  },
  default: {
    base: '#1e293b',
    accent: '#94a3b8',
    glow: 'rgba(148, 163, 184, 0.3)',
    border: '#cbd5e1',
  }
};

export class EntityManager {
  constructor() {
    this.characters = new Map(); // slug -> entity
    this.speechBubbles = []; // active bubbles
  }

  setCatalog(catalog) {
    catalog.forEach((char) => {
      const dormName = char.dorm.includes('Astraea') ? 'Astraea' :
                       char.dorm.includes('Hermetica') ? 'Hermetica' :
                       char.dorm.includes('Valkyrie') ? 'Valkyrie' : 'default';

      if (!this.characters.has(char.slug)) {
        this.characters.set(char.slug, {
          slug: char.slug,
          stableId: char.stable_id,
          name: char.display_name,
          kanji: char.kanji || '',
          dorm: dormName,
          role: char.role || '',
          dna: char.dna || [],
          room: null,
          hasPresence: false,
          initializedPosition: false,
          activity: 'Idle',
          x: 0,
          y: 0,
          z: 0,
          targetX: 0,
          targetY: 0,
          targetZ: 0,
          lerpT: 1.0,
          phaseOffset: Math.random() * Math.PI * 2,
        });
      } else {
        const existing = this.characters.get(char.slug);
        existing.dorm = dormName;
        existing.kanji = char.kanji || existing.kanji;
        existing.role = char.role || existing.role;
      }
    });
  }

  updatePresences(presences) {
    // Group occupants by room to compute optimal distributed non-overlapping positions
    const roomOccupants = new Map();
    Object.entries(presences).forEach(([slug, p]) => {
      const roomId = p.room_id || p.current_room;
      if (!roomOccupants.has(roomId)) {
        roomOccupants.set(roomId, []);
      }
      roomOccupants.get(roomId).push({ slug, p });
    });

    roomOccupants.forEach((occupants, roomId) => {
      const roomMesh = ROOM_MESHES[roomId];
      if (!roomMesh) return;

      const total = occupants.length;
      occupants.forEach(({ slug, p }, index) => {
        const char = this.characters.get(slug);
        if (!char) return;

        char.hasPresence = true;
        char.activity = p.activity || p.current_activity || 'Active';

        // Position cluster slightly forward towards South entrance if building has walls
        const forwardOffset = roomMesh.wallHeight ? 16 : 0;
        const cx = roomMesh.x + forwardOffset;
        const cy = roomMesh.y + forwardOffset;

        let rx = cx;
        let ry = cy;
        let rz = roomMesh.z;

        if (total === 1) {
          rx = cx;
          ry = cy;
        } else if (total <= 4) {
          const offset = 18;
          const pos = [
            [-offset, -offset],
            [offset, -offset],
            [-offset, offset],
            [offset, offset]
          ][index] || [0, 0];
          rx = cx + pos[0];
          ry = cy + pos[1];
        } else {
          // Circular distribution on the terrace
          const angle = (index / total) * Math.PI * 2 - Math.PI / 2;
          const radius = Math.min(roomMesh.w, roomMesh.h) * 0.24;
          rx = cx + Math.cos(angle) * radius;
          ry = cy + Math.sin(angle) * radius;
        }

        if (char.room !== roomId || !char.initializedPosition) {
          char.room = roomId;
          char.targetX = rx;
          char.targetY = ry;
          char.targetZ = rz;
          if (!char.initializedPosition) {
            char.x = rx;
            char.y = ry;
            char.z = rz;
            char.lerpT = 1.0;
            char.initializedPosition = true;
          } else {
            char.lerpT = 0.0;
          }
        } else {
          char.targetX = rx;
          char.targetY = ry;
          char.targetZ = rz;
          if (char.lerpT >= 1.0) {
            char.x = rx;
            char.y = ry;
            char.z = rz;
          }
        }
      });
    });
  }

  addSpeechBubble(speakerSlug, message) {
    const char = this.characters.get(speakerSlug);
    const speakerName = char ? char.name : speakerSlug;

    this.speechBubbles.push({
      speakerSlug,
      speakerName,
      message,
      createdAt: performance.now(),
      lifetimeMs: 4500,
    });

    if (this.speechBubbles.length > 5) {
      this.speechBubbles.shift();
    }
  }

  update(deltaMs) {
    // Lerp positions
    this.characters.forEach((char) => {
      if (char.lerpT < 1.0) {
        char.lerpT = Math.min(1.0, char.lerpT + (deltaMs / 900));
        char.x += (char.targetX - char.x) * 0.12;
        char.y += (char.targetY - char.y) * 0.12;
        char.z += (char.targetZ - char.z) * 0.12;
      }
    });

    // Prune speech bubbles
    const now = performance.now();
    this.speechBubbles = this.speechBubbles.filter(b => now - b.createdAt < b.lifetimeMs);
  }

  render(ctx, camera, timeSec) {
    // Convert entities to render items and sort by screen Y (depth sorting)
    const renderList = [];

    this.characters.forEach((char) => {
      // ONLY render if character has verified presence in the world
      if (!char.hasPresence || !char.room) return;

      // Floating sinusoidal breathing
      const bob = Math.sin(timeSec * 2.8 + char.phaseOffset) * 3.5;
      const screenPos = worldToScreen(char.x, char.y, char.z, camera);
      renderList.push({
        char,
        x: screenPos.x,
        y: screenPos.y + bob,
        depthY: screenPos.y,
      });
    });

    // Sort by screen Y so tokens lower on screen render on top
    renderList.sort((a, b) => a.depthY - b.depthY);

    // Draw Holo-Pedestal & Avatar Tokens
    renderList.forEach(({ char, x, y }) => {
      const dormColor = DORM_COLORS[char.dorm] || DORM_COLORS.default;
      const baseScale = Math.max(0.65, Math.min(1.3, camera.scale));
      const radius = 17 * baseScale;

      ctx.save();

      // 1. Isometric Hexagonal Base / Holo Ring
      ctx.beginPath();
      ctx.ellipse(x, y + radius + (3 * baseScale), radius * 1.35, radius * 0.55, 0, 0, Math.PI * 2);
      ctx.fillStyle = dormColor.glow;
      ctx.fill();
      ctx.lineWidth = 1.5 * baseScale;
      ctx.strokeStyle = dormColor.accent;
      ctx.stroke();

      // 2. Halo Glow underneath token
      const grad = ctx.createRadialGradient(x, y, radius * 0.2, x, y, radius * 1.5);
      grad.addColorStop(0, dormColor.accent);
      grad.addColorStop(1, 'transparent');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, radius * 1.4, 0, Math.PI * 2);
      ctx.fill();

      // 3. Avatar Portrait Disc
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, Math.PI * 2);
      ctx.fillStyle = dormColor.base;
      ctx.fill();
      ctx.lineWidth = 2 * baseScale;
      ctx.strokeStyle = dormColor.border;
      ctx.stroke();

      // 4. Initial / Kanji Text inside Avatar
      ctx.fillStyle = '#ffffff';
      ctx.font = `bold ${Math.round(11 * baseScale)}px "Plus Jakarta Sans", sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const initialText = char.kanji ? char.kanji.charAt(0) : char.name.charAt(0);
      ctx.fillText(initialText, x, y);

      // 5. Name Pill underneath
      ctx.font = `600 ${Math.max(9, Math.round(9.5 * baseScale))}px "Plus Jakarta Sans", sans-serif`;
      const nameWidth = ctx.measureText(char.name).width;
      const pillW = nameWidth + (12 * baseScale);
      const pillH = 14 * baseScale;
      const pillY = y + radius + (8 * baseScale);

      ctx.fillStyle = 'rgba(10, 16, 28, 0.85)';
      ctx.strokeStyle = dormColor.accent;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(x - pillW / 2, pillY - pillH / 2, pillW, pillH, 6);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#f8fafc';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(char.name, x, pillY);

      ctx.restore();
    });
  }

  getBubbleData(camera) {
    // Returns screen positions for active speech bubbles to render in HTML overlay
    return this.speechBubbles.map((bubble) => {
      const char = this.characters.get(bubble.speakerSlug);
      if (!char) return null;
      const screenPos = worldToScreen(char.x, char.y, char.z, camera);
      return {
        ...bubble,
        screenX: screenPos.x,
        screenY: screenPos.y - 35,
      };
    }).filter(Boolean);
  }
}
