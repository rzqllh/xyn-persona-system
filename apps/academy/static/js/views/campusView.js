/**
 * XYN Living Academy — 3D Campus View Controller
 * Author: Hibiki Xyn (Frontend Lead) & Miori Xyn (System Architect)
 */

import * as THREE from 'three';

export const ROOM_INFO = {
  courtyard: {
    name: 'Central Courtyard',
    faction: 'COMMON',
    desc: 'The landscaped heart of the academy featuring a 3-tiered classical fountain, stone pathways, and sakura groves connecting all wings.',
  },
  dorm_astraea: {
    name: 'Astraea Dormitory',
    faction: 'ASTRAEA',
    desc: 'The Neoclassical Citadel wing. Stately pillars, silver-trimmed slate spires, and grand halls of leadership and strategic governance.',
  },
  dorm_hermetica: {
    name: 'Hermetica Dormitory',
    faction: 'HERMETICA',
    desc: 'Forensics & Alchemical Archives. Charcoal ashlar masonry, gold trim, copper observatory dome, and deep research laboratories.',
  },
  dorm_valkyrie: {
    name: 'Valkyrie Dormitory',
    faction: 'VALKYRIE',
    desc: 'The Vanguard Pavilion. Sleek modernist cantilevered architecture, cobalt blue accents, and tactical engineering ateliers.',
  },
  shared_lounge: {
    name: 'Shared Lounge',
    faction: 'COMMON',
    desc: 'A cozy timber-framed academy lodge with pitched roofs, stone chimney, and warm hearth where all three factions gather.',
  },
  library_archives: {
    name: 'Library Archives',
    faction: 'HERMETICA',
    desc: 'Grand knowledge repository featuring vaulted buttresses, tall arched stained windows, and extensive historical codices.',
  },
  creative_studio: {
    name: 'Creative Studio',
    faction: 'COMMON',
    desc: 'Industrial-artistic workshop with sawtooth skylights, open art terraces, and cross-disciplinary prototyping bays.',
  },
  game_lounge: {
    name: 'Game Lounge',
    faction: 'COMMON',
    desc: 'High-energy recreation center with neon accents, dynamic gaming stations, and tactical strategy tables.',
  },
};

export class CampusView {
  constructor({ renderer, onSelectPersona }) {
    this.renderer = renderer;
    this.onSelectPersona = onSelectPersona;

    this.hudCard = document.getElementById('roomHudCard');
    this.hudTitle = document.getElementById('roomHudTitle');
    this.hudBadge = document.getElementById('roomHudBadge');
    this.hudDesc = document.getElementById('roomHudDesc');
    this.hudOccupants = document.getElementById('roomHudOccupants');
    this.speechContainer = document.getElementById('speechBubbleContainer');

    this.raycaster = new THREE.Raycaster();
    this.mouse = new THREE.Vector2();
    this.roomsData = {};
    this.catalogMap = new Map();

    this._bindInteractions();
  }

  setCatalog(catalog) {
    catalog.forEach((c) => {
      this.catalogMap.set(c.slug, c);
    });
  }

  updateWorldData(worldState) {
    if (!worldState) return;
    this.roomsData = worldState.rooms || {};
    this.updateHud();
  }

  updateHud() {
    const roomId = this.renderer.selectedRoomId;
    const info = ROOM_INFO[roomId];
    const roomState = this.roomsData[roomId] || {};

    if (!info || !this.hudTitle) return;

    this.hudTitle.textContent = info.name;
    this.hudBadge.textContent = info.faction;
    this.hudDesc.textContent = roomState.description || info.desc;

    const occupants = roomState.occupants || [];
    this.hudOccupants.innerHTML = '';

    if (occupants.length === 0) {
      this.hudOccupants.innerHTML = '<span style="color: var(--text-muted); font-size: 0.75rem;">No occupants currently in this room</span>';
      return;
    }

    occupants.forEach((slug) => {
      const char = this.catalogMap.get(slug);
      const name = char ? char.display_name : slug;
      const chip = document.createElement('div');
      chip.className = 'occupant-chip';
      chip.innerHTML = `
        <span class="occupant-chip-dot"></span>
        <span>${name}</span>
      `;
      chip.addEventListener('click', (e) => {
        e.stopPropagation();
        if (this.onSelectPersona) this.onSelectPersona(slug);
      });
      this.hudOccupants.appendChild(chip);
    });
  }

  _bindInteractions() {
    const canvas = this.renderer.canvas;

    // 1. Raycast Click for Character / Building Selection
    canvas.addEventListener('click', (e) => {
      if (this.renderer.cameraController.isDragging) return;

      const rect = canvas.getBoundingClientRect();
      this.mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      this.mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      this.raycaster.setFromCamera(this.mouse, this.renderer.camera);

      // Check character figurines first
      const charHits = this.raycaster.intersectObjects(
        this.renderer.characters.interactiveObjects,
        true
      );

      if (charHits.length > 0) {
        const charMesh = charHits[0].object;
        const slug = charMesh.userData?.slug;
        if (slug) {
          this.renderer.characters.selectedSlug = slug;
          if (this.onSelectPersona) this.onSelectPersona(slug);
          return;
        }
      }

      // Check buildings
      const bldgHits = this.raycaster.intersectObjects(
        this.renderer.architecture.interactiveObjects,
        true
      );

      if (bldgHits.length > 0) {
        const bldgMesh = bldgHits[0].object;
        const roomId = bldgMesh.userData?.roomId;
        if (roomId) {
          this.renderer.selectedRoomId = roomId;
          this.updateHud();
          return;
        }
      }
    });

    // 2. Raycast Hover for Cursor Styling
    canvas.addEventListener('pointermove', (e) => {
      if (this.renderer.cameraController.isDragging) return;

      const rect = canvas.getBoundingClientRect();
      this.mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      this.mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      this.raycaster.setFromCamera(this.mouse, this.renderer.camera);

      const charHits = this.raycaster.intersectObjects(
        this.renderer.characters.interactiveObjects,
        true
      );

      if (charHits.length > 0) {
        canvas.style.cursor = 'pointer';
        return;
      }

      const bldgHits = this.raycaster.intersectObjects(
        this.renderer.architecture.interactiveObjects,
        true
      );

      if (bldgHits.length > 0) {
        canvas.style.cursor = 'pointer';
        this.renderer.hoveredRoomId = bldgHits[0].object.userData?.roomId || null;
      } else {
        canvas.style.cursor = 'default';
        this.renderer.hoveredRoomId = null;
      }
    });

    // 3. Camera Controls HUD Buttons
    document.getElementById('camZoomIn')?.addEventListener('click', () => {
      this.renderer.cameraController.zoom(1.2);
    });
    document.getElementById('camZoomOut')?.addEventListener('click', () => {
      this.renderer.cameraController.zoom(0.8);
    });
    document.getElementById('camReset')?.addEventListener('click', () => {
      this.renderer.cameraController.resetView();
    });
  }
}
