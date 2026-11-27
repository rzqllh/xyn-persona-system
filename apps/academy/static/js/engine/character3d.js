/**
 * XYN Living Academy — 3D Character Figurine & Presence Manager v3.0
 * Author: Hibiki Xyn (Frontend Lead) & Miori Xyn (System Architect)
 * Provides proportional 3D character avatars with real shadows, faction uniforms,
 * room-aware non-overlapping placement, and smooth lerping.
 */

import * as THREE from 'three';

export const FACTION_STYLES = {
  Astraea: {
    robeColor: 0x1e40af,      // Brilliant Royal Navy
    trimColor: 0x38bdf8,      // Vivid Sky Blue
    hairColor: 0xe2e8f0,      // Silver / Platinum
    glowColor: 0x0284c7,
  },
  Hermetica: {
    robeColor: 0x27272a,      // Deep Charcoal
    trimColor: 0xf59e0b,      // Amber Gold
    hairColor: 0x92400e,      // Warm Chestnut
    glowColor: 0xd97706,
  },
  Valkyrie: {
    robeColor: 0xffffff,      // Pristine White
    trimColor: 0x2563eb,      // High-Tech Cobalt
    hairColor: 0x0284c7,      // Cyan / Teal
    glowColor: 0x3b82f6,
  },
  default: {
    robeColor: 0x475569,
    trimColor: 0x94a3b8,
    hairColor: 0x64748b,
    glowColor: 0x94a3b8,
  }
};

export class Character3DManager {
  constructor(scene, architecture) {
    this.scene = scene;
    this.architecture = architecture;
    this.characters = new Map(); // slug -> { data, meshGroup, targetPos, currentPos, lerpT }
    this.interactiveObjects = []; // Meshes for raycasting
    this.selectedSlug = null;
  }

  setCatalog(catalog) {
    catalog.forEach((char) => {
      const dormName = char.dorm?.includes('Astraea') ? 'Astraea' :
                       char.dorm?.includes('Hermetica') ? 'Hermetica' :
                       char.dorm?.includes('Valkyrie') ? 'Valkyrie' : 'default';

      if (!this.characters.has(char.slug)) {
        const meshGroup = this._createCharacterMesh(char, dormName);
        this.scene.add(meshGroup);

        this.characters.set(char.slug, {
          slug: char.slug,
          name: char.display_name,
          dorm: dormName,
          role: char.role || '',
          room: null,
          hasPresence: false,
          meshGroup,
          currentPos: new THREE.Vector3(0, -100, 0),
          targetPos: new THREE.Vector3(0, -100, 0),
          phaseOffset: Math.random() * Math.PI * 2,
        });
      }
    });
  }

  _createCharacterMesh(char, dormName) {
    const style = FACTION_STYLES[dormName] || FACTION_STYLES.default;
    const group = new THREE.Group();

    // 1. Pedestal Base (Obsidian with Beveled Edge)
    const pedGeo = new THREE.CylinderGeometry(6.5, 7.5, 2.4, 20);
    const pedMat = new THREE.MeshStandardMaterial({
      color: 0x0f172a,
      roughness: 0.3,
      metalness: 0.7,
    });
    const pedMesh = new THREE.Mesh(pedGeo, pedMat);
    pedMesh.position.y = 1.2;
    pedMesh.receiveShadow = true;
    group.add(pedMesh);

    // Glowing Pedestal Ring (Faction Identity)
    const ringGeo = new THREE.TorusGeometry(7.2, 0.6, 8, 24);
    const ringMat = new THREE.MeshStandardMaterial({
      color: style.trimColor,
      emissive: style.glowColor,
      emissiveIntensity: 1.4,
      roughness: 0.1,
    });
    const ringMesh = new THREE.Mesh(ringGeo, ringMat);
    ringMesh.rotation.x = Math.PI / 2;
    ringMesh.position.y = 2.4;
    group.add(ringMesh);

    // 2. Uniform Robe / Body (Tapered Stylized Silhouette)
    const bodyGeo = new THREE.CylinderGeometry(3.4, 5.4, 13.5, 14);
    const bodyMat = new THREE.MeshStandardMaterial({
      color: style.robeColor,
      roughness: 0.5,
      metalness: 0.2,
    });
    const bodyMesh = new THREE.Mesh(bodyGeo, bodyMat);
    bodyMesh.position.y = 10.0;
    bodyMesh.castShadow = true;
    bodyMesh.receiveShadow = true;
    group.add(bodyMesh);

    // 3. Faction Collar & Sash
    const collarGeo = new THREE.TorusGeometry(3.8, 0.85, 8, 16);
    const collarMat = new THREE.MeshStandardMaterial({
      color: style.trimColor,
      roughness: 0.4,
    });
    const collarMesh = new THREE.Mesh(collarGeo, collarMat);
    collarMesh.rotation.x = Math.PI / 3;
    collarMesh.position.y = 16.0;
    group.add(collarMesh);

    // 4. Head Sphere (Anime Skin Tone)
    const headGeo = new THREE.SphereGeometry(3.6, 18, 14);
    const headMat = new THREE.MeshStandardMaterial({
      color: 0xfef08a,
      roughness: 0.7,
      metalness: 0.05,
    });
    const headMesh = new THREE.Mesh(headGeo, headMat);
    headMesh.position.y = 20.2;
    headMesh.castShadow = true;
    group.add(headMesh);

    // 5. Stylized Hair Silhouette
    const hairGeo = new THREE.SphereGeometry(4.1, 16, 12, 0, Math.PI * 2, 0, Math.PI / 1.7);
    const hairMat = new THREE.MeshStandardMaterial({
      color: style.hairColor,
      roughness: 0.75,
    });
    const hairMesh = new THREE.Mesh(hairGeo, hairMat);
    hairMesh.position.y = 21.4;
    hairMesh.castShadow = true;
    group.add(hairMesh);

    // 6. Nameplate Sprite
    const nameSprite = this._createNameSprite(char.display_name || char.slug, style.trimColor);
    nameSprite.position.set(0, 28, 0);
    group.add(nameSprite);

    // Tag for raycasting
    group.userData = {
      isCharacter: true,
      slug: char.slug,
      name: char.display_name,
    };

    group.traverse((child) => {
      if (child.isMesh) {
        child.userData = {
          isCharacter: true,
          slug: char.slug,
          name: char.display_name,
          parentChar: group,
        };
        this.interactiveObjects.push(child);
      }
    });

    return group;
  }

  _createNameSprite(text, accentColorHex) {
    const canvas = document.createElement('canvas');
    canvas.width = 300;
    canvas.height = 70;
    const ctx = canvas.getContext('2d');

    // Background capsule with solid contrast
    ctx.fillStyle = 'rgba(10, 16, 30, 0.92)';
    ctx.beginPath();
    ctx.roundRect(6, 10, 288, 50, 14);
    ctx.fill();

    // Border
    ctx.strokeStyle = `#${accentColorHex.toString(16).padStart(6, '0')}`;
    ctx.lineWidth = 3.5;
    ctx.stroke();

    // Text
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 22px "Plus Jakarta Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, 150, 35);

    const texture = new THREE.CanvasTexture(canvas);
    texture.minFilter = THREE.LinearFilter;
    const spriteMat = new THREE.SpriteMaterial({
      map: texture,
      transparent: true,
      depthTest: false,
    });
    const sprite = new THREE.Sprite(spriteMat);
    sprite.scale.set(18, 4.2, 1);
    return sprite;
  }

  updatePresences(presences) {
    const roomOccupants = new Map();
    Object.entries(presences).forEach(([slug, p]) => {
      const roomId = p.room_id || p.current_room;
      if (!roomOccupants.has(roomId)) {
        roomOccupants.set(roomId, []);
      }
      roomOccupants.get(roomId).push({ slug, p });
    });

    roomOccupants.forEach((occupants, roomId) => {
      const anchor = this.architecture.getBuildingAnchor(roomId);
      const count = occupants.length;

      occupants.forEach(({ slug, p }, index) => {
        const char = this.characters.get(slug);
        if (!char) return;

        char.hasPresence = true;
        char.room = roomId;

        let offsetX = 0;
        let offsetZ = 0;

        if (roomId === 'courtyard') {
          // Circular garden gathering around courtyard fountain
          const angle = (index / Math.max(1, count)) * Math.PI * 2;
          const radius = 54;
          offsetX = Math.cos(angle) * radius;
          offsetZ = Math.sin(angle) * radius;
        } else {
          // Natural curved gathering formation in front of building entrance
          const spanAngle = Math.PI * 0.75;
          const angle = ((index - (count - 1) / 2) / Math.max(1, count - 1)) * spanAngle;
          const radius = 42;
          offsetX = Math.sin(angle) * radius;
          offsetZ = 32 + (1 - Math.cos(angle)) * 16;
        }

        const targetX = anchor.x + offsetX;
        const targetZ = anchor.z + offsetZ;
        const targetY = 3.0;

        char.targetPos.set(targetX, targetY, targetZ);

        if (char.currentPos.y < 0) {
          char.currentPos.copy(char.targetPos);
          char.meshGroup.position.copy(char.targetPos);
        }
      });
    });

    this.characters.forEach((char) => {
      if (!presences[char.slug]) {
        char.hasPresence = false;
        char.meshGroup.position.set(0, -100, 0);
      }
    });
  }

  update(timeSec) {
    this.characters.forEach((char) => {
      if (!char.hasPresence) return;

      char.currentPos.lerp(char.targetPos, 0.12);

      const bob = Math.sin(timeSec * 2.5 + char.phaseOffset) * 0.5;
      char.meshGroup.position.set(
        char.currentPos.x,
        char.currentPos.y + bob,
        char.currentPos.z
      );

      if (char.slug === this.selectedSlug) {
        char.meshGroup.scale.setScalar(1.2 + Math.sin(timeSec * 6) * 0.06);
      } else {
        char.meshGroup.scale.setScalar(1.0);
      }
    });
  }
}
