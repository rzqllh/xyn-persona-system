/**
 * XYN Living Academy — Chrono Observatory Controller
 * Author: Hibiki Xyn & Miori Xyn
 */

import { ROOM_MESHES } from '../engine/isometric.js';

export class ObservatoryView {
  constructor({ entities }) {
    this.entities = entities;
    this.filterType = 'all'; // 'all', 'SPEAK', 'MOVE', 'RELATIONSHIP'
    this.events = [];

    this.feedEl = document.getElementById('observatoryFeed');
    this.countEl = document.getElementById('observatoryCount');

    this._bindEvents();
  }

  setEvents(events) {
    if (!events) return;
    this.events = events;
    this.render();
  }

  render() {
    if (!this.feedEl) return;

    let filtered = this.events;
    if (this.filterType !== 'all') {
      filtered = this.events.filter(e => e.event_type === this.filterType);
    }

    if (this.countEl) {
      this.countEl.textContent = `${filtered.length} Events`;
    }

    if (filtered.length === 0) {
      this.feedEl.innerHTML = `
        <div class="observatory-empty-state" style="text-align: center; padding: 48px 24px; background: rgba(15, 23, 42, 0.45); border: 1px dashed var(--border-subtle); border-radius: var(--radius-lg); margin: 20px 0;">
          <div style="width: 48px; height: 48px; margin: 0 auto 16px; border-radius: 50%; background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.3); display: flex; align-items: center; justify-content: center; color: var(--text-accent);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <polyline points="12 6 12 12 16 14"/>
            </svg>
          </div>
          <h3 style="font-family: var(--font-display); font-size: 1.15rem; color: #ffffff; margin-bottom: 8px;">CHRONO STREAM AT REST (TICK #0)</h3>
          <p style="color: var(--text-secondary); max-width: 460px; margin: 0 auto 18px; font-size: 0.85rem; line-height: 1.5;">
            The Living Academy world simulation is currently initialized with all 21 personas seated in their canonical dormitories. No interactive movements or speech events have occurred yet.
          </p>
          <div style="display: inline-flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: center; font-size: 0.8rem; color: var(--text-muted);">
            <span style="display: flex; align-items: center; gap: 6px;">
              <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #38bdf8;"></span>
              Click <strong>Step Tick</strong> in the header to advance time
            </span>
            <span>•</span>
            <span style="display: flex; align-items: center; gap: 6px;">
              <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #fbbf24;"></span>
              Send a <strong>Dialogue</strong> to generate social events
            </span>
          </div>
        </div>
      `;
      return;
    }

    this.feedEl.innerHTML = '';
    // Show most recent first
    const reversed = [...filtered].reverse();

    reversed.forEach((evt) => {
      const card = document.createElement('div');
      card.className = 'story-card';

      const actorSlug = evt.actor_id || 'system';
      const char = this.entities.characters.get(actorSlug);
      const actorName = char ? char.name : actorSlug;
      const initial = char ? (char.kanji ? char.kanji.charAt(0) : char.name.charAt(0)) : 'S';

      const eventType = (evt.event_type || 'INFO').toUpperCase();
      let typeClass = 'speak';
      if (eventType === 'MOVE') typeClass = 'move';
      if (eventType === 'RELATIONSHIP') typeClass = 'rel';

      const roomMesh = ROOM_MESHES[evt.room_id];
      const roomName = roomMesh ? roomMesh.name : evt.room_id || 'Campus Grounds';

      // Narrative formatting (human-readable, anti-slop!)
      let bodyNarrative = '';
      if (eventType === 'SPEAK') {
        const msg = evt.payload?.message || evt.payload?.response || 'Spoke with colleagues in the academy.';
        bodyNarrative = `"${msg}"`;
      } else if (eventType === 'MOVE') {
        const toRoom = evt.payload?.to_room ? (ROOM_MESHES[evt.payload.to_room]?.name || evt.payload.to_room) : roomName;
        bodyNarrative = `Navigated across campus pathways to <strong>${toRoom}</strong>.`;
      } else if (eventType === 'RELATIONSHIP') {
        const target = evt.payload?.target || 'peer';
        const delta = evt.payload?.delta || '+0.05';
        bodyNarrative = `Bond resonance shifted with ${target} (Affinity Δ: ${delta}).`;
      } else {
        bodyNarrative = `Simulated event state recorded at tick #${evt.version || 0}.`;
      }

      card.innerHTML = `
        <div class="story-card-avatar" style="border-color: ${char ? 'var(--text-accent)' : 'var(--text-muted)'}">
          ${initial}
        </div>
        <div class="story-card-content">
          <div class="story-card-header">
            <div class="story-card-actor-row">
              <span class="story-actor-name">${actorName}</span>
              <span class="story-event-type-pill ${typeClass}">${eventType}</span>
            </div>
            <span class="story-card-time">Tick #${evt.version || 0}</span>
          </div>
          <div class="story-room-badge">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
              <circle cx="12" cy="10" r="3"/>
            </svg>
            <span>${roomName}</span>
          </div>
          <div class="story-body-text">${bodyNarrative}</div>
        </div>
      `;

      this.feedEl.appendChild(card);
    });
  }

  _bindEvents() {
    document.querySelectorAll('.observatory-filter-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.observatory-filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        this.filterType = btn.dataset.type || 'all';
        this.render();
      });
    });
  }
}
