/**
 * XYN Living Academy — Main Application Coordinator
 * Author: Hibiki Xyn (Frontend Lead) & Miori Xyn (System Architect)
 */

import { ApiClient } from './api.js';
import { EntityManager } from './engine/entities.js';
import { WorldRenderer3D } from './engine/renderer3d.js';
import { CampusView } from './views/campusView.js';
import { DialogueDrawer } from './views/drawer.js';
import { ObservatoryView } from './views/observatory.js';
import { MissionRoomView } from './views/missionRoom.js';
import { PersonaDirectoryView } from './views/personaDirectory.js';

class AcademyApp {
  constructor() {
    this.currentTab = 'campus'; // 'campus', 'observatory', 'mission', 'personas'
    this.worldState = null;
    this.events = [];
    this.catalog = [];
    this.relationships = { edges: {} };
    this.pollTimer = null;
    this.pollInterval = 2500;
  }

  async init() {
    console.log('[XYN Living Academy] Initializing Frontend Application v3.0 (Three.js 3D Engine)...');

    // 1. Initialize Canvas & 3D World Engine
    const canvas = document.getElementById('campusCanvas');
    this.entities = new EntityManager();
    this.renderer = new WorldRenderer3D(canvas);
    this.camera = this.renderer.cameraController;

    // 2. Initialize Views
    this.drawer = new DialogueDrawer({
      entities: this.entities,
      onMessageSent: () => this.poll(true),
    });

    this.campusView = new CampusView({
      renderer: this.renderer,
      onSelectPersona: (slug) => {
        this.drawer.open(slug);
      },
    });

    this.observatoryView = new ObservatoryView({
      entities: this.entities,
    });

    this.missionView = new MissionRoomView();

    this.personaDirectory = new PersonaDirectoryView({
      entities: this.entities,
      onLocateOnCampus: (slug) => {
        this.locatePersonaOnCampus(slug);
      },
      onDirectMessage: (slug) => {
        this.drawer.open(slug);
      },
    });

    // 3. Bind Navigation & Keyboard Controls
    this._bindNavigation();
    this._bindKeyboard();
    this._bindWindowResize();

    // 4. Initial Data Hydration
    await this.hydrateInitialData();

    // 5. Start Rendering & Polling Loops
    this.renderer.start();
    this.startPolling();

    console.log('[XYN Living Academy] System Online & Operational.');
  }

  async hydrateInitialData() {
    // 1. Load Catalog First
    const catData = await ApiClient.fetchCharacters();
    if (catData?.characters) {
      this.catalog = catData.characters;
      this.entities.setCatalog(this.catalog);
      this.renderer.setCatalog(this.catalog);
      this.campusView.setCatalog(this.catalog);
      this.personaDirectory.setCatalog(this.catalog);
      this.drawer.updateRibbon();
      this.drawer.updatePersonaDetails();
    }

    // 2. Load World State
    const ws = await ApiClient.fetchWorldState();
    if (ws) {
      this.worldState = ws;
      if (ws.presences) {
        this.entities.updatePresences(ws.presences);
        this.renderer.updatePresences(ws.presences);
      }
      this.campusView.updateWorldData(ws);
      this.updateHeaderTelemetry(ws);
    }

    // 3. Load Events
    const evts = await ApiClient.fetchWorldEvents(0, 100);
    if (evts?.events) {
      this.events = evts.events;
      this.observatoryView.setEvents(this.events);
    }

    // 4. Load Relationships
    const rel = await ApiClient.fetchRelationships();
    if (rel?.relationships) {
      this.relationships = rel.relationships;
      this.drawer.setRelationships(this.relationships);
    }

    // 5. Load Mission Data
    const [tasksRes, reportsRes] = await Promise.all([
      ApiClient.fetchMissionTasks(),
      ApiClient.fetchMissionReports(),
    ]);
    this.missionView.setData({
      tasks: tasksRes?.tasks || [],
      reports: reportsRes?.reports || [],
    });
  }

  startPolling() {
    const loop = async () => {
      await this.poll();
      this.pollTimer = setTimeout(loop, this.pollInterval);
    };
    this.pollTimer = setTimeout(loop, this.pollInterval);

    // Adaptive polling based on tab visibility
    document.addEventListener('visibilitychange', () => {
      this.pollInterval = document.hidden ? 10000 : 2500;
    });
  }

  async poll(force = false) {
    try {
      const ws = await ApiClient.fetchWorldState();
      if (ws) {
        this.worldState = ws;
        if (ws.presences) {
          this.entities.updatePresences(ws.presences);
          this.renderer.updatePresences(ws.presences);
        }
        this.campusView.updateWorldData(ws);
        this.updateHeaderTelemetry(ws);
      }

      // Check for new events
      const lastVersion = this.events.length > 0 ? (this.events[this.events.length - 1]?.version || 0) : 0;
      const evts = await ApiClient.fetchWorldEvents(force ? 0 : lastVersion, 50);
      if (evts?.events && evts.events.length > 0) {
        if (force) {
          this.events = evts.events;
        } else {
          // Merge avoiding duplicates
          const seen = new Set(this.events.map(e => e.version));
          evts.events.forEach((e) => {
            if (!seen.has(e.version)) this.events.push(e);
          });
        }
        this.observatoryView.setEvents(this.events);
      }
    } catch (err) {
      console.warn('[AcademyApp] Poll error:', err);
    }
  }

  updateHeaderTelemetry(ws) {
    if (!ws) return;

    // Clock
    const clock = ws.clock || {};
    const day = clock.day || 1;
    const timeOfDay = clock.time_of_day || 'Day';
    const tick = clock.current_tick || 0;

    const clockText = document.getElementById('clockText');
    if (clockText) {
      clockText.textContent = `Day ${day} • ${timeOfDay.toUpperCase()} (Tick #${tick})`;
    }

    // Dynamic Truthful Society Status Badge (Defect D fix)
    const statusBadge = document.getElementById('societyStatusBadge');
    if (statusBadge) {
      if (tick === 0) {
        statusBadge.textContent = 'WORLD PAUSED';
        statusBadge.className = 'brand-badge paused';
      } else {
        statusBadge.textContent = 'SIMULATION ACTIVE';
        statusBadge.className = 'brand-badge active';
      }
    }

    // Ambient Lighting Overlay
    const ambientEl = document.getElementById('ambientOverlay');
    if (ambientEl) {
      const todLower = timeOfDay.toLowerCase();
      ambientEl.className = `ambient-overlay ${todLower}`;
    }
  }

  switchTab(tabName) {
    this.currentTab = tabName;

    // Update Tab Buttons
    document.querySelectorAll('.nav-tab-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Update View Panels
    document.querySelectorAll('.view-panel').forEach((panel) => {
      panel.classList.toggle('active', panel.id === `view_${tabName}`);
    });

    // If switching to Campus, trigger resize to ensure sharp canvas
    if (tabName === 'campus') {
      setTimeout(() => this.renderer.resize(), 50);
    }
  }

  locatePersonaOnCampus(slug) {
    // Switch to campus view
    this.switchTab('campus');

    const char = this.entities.characters.get(slug);
    if (!char) return;

    // Pan camera to character's current room
    this.renderer.panToRoom(char.room);
    this.campusView.updateHud();
  }

  _bindNavigation() {
    document.querySelectorAll('.nav-tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.switchTab(btn.dataset.tab);
      });
    });

    document.getElementById('drawerToggleBtn')?.addEventListener('click', () => {
      this.drawer.toggle();
    });

    // Resize canvas on drawer transition completion
    const drawerEl = document.querySelector('.dialogue-drawer');
    drawerEl?.addEventListener('transitionend', () => {
      this.renderer.resize();
    });

    // Step Simulation Tick Button (Defect D fix)
    document.getElementById('stepTickBtn')?.addEventListener('click', async () => {
      const btn = document.getElementById('stepTickBtn');
      if (btn) btn.disabled = true;
      try {
        await ApiClient.stepWorld(1);
        await this.poll(true);
      } finally {
        if (btn) btn.disabled = false;
      }
    });
  }

  _bindKeyboard() {
    window.addEventListener('keydown', (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

      if (e.key === '1') this.switchTab('campus');
      if (e.key === '2') this.switchTab('observatory');
      if (e.key === '3') this.switchTab('mission');
      if (e.key === '4') this.switchTab('personas');
      if (e.key === 'd' || e.key === 'D') this.drawer.toggle();
      if (e.key === 'Escape') this.drawer.close();
    });
  }

  _bindWindowResize() {
    window.addEventListener('resize', () => {
      this.renderer.resize();
    });
  }
}

// Bootstrap on DOM Ready
window.addEventListener('DOMContentLoaded', () => {
  const app = new AcademyApp();
  app.init();
  window.xynApp = app;
});
