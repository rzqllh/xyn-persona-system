/**
 * XYN Living Academy — API Client Wrapper
 * Author: Hibiki Xyn (Frontend Lead)
 */

export const ApiClient = {
  async fetchWorldState() {
    try {
      const res = await fetch('/api/world/state');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('[ApiClient] fetchWorldState failed:', err);
      return null;
    }
  },

  async stepWorld(steps = 1) {
    try {
      const res = await fetch('/api/world/step', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ steps }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('[ApiClient] stepWorld failed:', err);
      return null;
    }
  },

  async fetchWorldEvents(since = 0, limit = 50) {
    try {
      const res = await fetch(`/api/world/events?since=${since}&limit=${limit}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('[ApiClient] fetchWorldEvents failed:', err);
      return { events: [] };
    }
  },

  async fetchCharacters() {
    try {
      const res = await fetch('/api/characters');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('[ApiClient] fetchCharacters failed:', err);
      return { characters: [] };
    }
  },

  async fetchRelationships() {
    try {
      const res = await fetch('/api/social/relationships');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('[ApiClient] fetchRelationships failed:', err);
      return { relationships: { edges: {} } };
    }
  },

  async fetchMissionTasks() {
    try {
      const res = await fetch('/api/mission/tasks');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('[ApiClient] fetchMissionTasks failed:', err);
      return { tasks: [] };
    }
  },

  async fetchMissionReports() {
    try {
      const res = await fetch('/api/mission/reports');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      console.warn('[ApiClient] fetchMissionReports failed:', err);
      return { reports: [] };
    }
  },

  async sendSocialChat(speaker, listener, room, message) {
    try {
      const res = await fetch('/api/social/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ speaker, listener, room, message }),
      });
      const data = await res.json();
      return { status: res.status, data };
    } catch (err) {
      console.error('[ApiClient] sendSocialChat error:', err);
      return { status: 500, data: { status: 'ERROR', message: String(err) } };
    }
  }
};
