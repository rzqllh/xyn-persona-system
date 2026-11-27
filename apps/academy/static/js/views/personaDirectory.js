/**
 * XYN Living Academy — 21-Persona Directory (Codex) Controller
 * Author: Hibiki Xyn & Miori Xyn
 */

export class PersonaDirectoryView {
  constructor({ entities, onLocateOnCampus, onDirectMessage }) {
    this.entities = entities;
    this.onLocateOnCampus = onLocateOnCampus;
    this.onDirectMessage = onDirectMessage;

    this.catalog = [];
    this.filterDorm = 'all'; // 'all', 'Astraea', 'Hermetica', 'Valkyrie'
    this.searchQuery = '';

    this.gridEl = document.getElementById('personaDossierGrid');
    this.searchInput = document.getElementById('personaSearchInput');

    this._bindEvents();
  }

  setCatalog(catalog) {
    if (!catalog) return;
    this.catalog = catalog;
    this.render();
  }

  render() {
    if (!this.gridEl) return;

    let filtered = this.catalog;

    // Filter by Dorm
    if (this.filterDorm !== 'all') {
      filtered = filtered.filter(c => c.dorm.toLowerCase().includes(this.filterDorm.toLowerCase()));
    }

    // Filter by Search Query
    if (this.searchQuery) {
      const q = this.searchQuery.toLowerCase();
      filtered = filtered.filter((c) => {
        const nameMatch = c.display_name?.toLowerCase().includes(q);
        const roleMatch = c.role?.toLowerCase().includes(q);
        const dnaMatch = c.dna?.some(d => d.toLowerCase().includes(q));
        const kanjiMatch = c.kanji?.includes(q);
        return nameMatch || roleMatch || dnaMatch || kanjiMatch;
      });
    }

    this.gridEl.innerHTML = '';

    if (filtered.length === 0) {
      this.gridEl.innerHTML = `
        <div style="grid-column: 1 / -1; text-align: center; color: var(--text-muted); padding: 40px;">
          No personas found matching query "${this.searchQuery}".
        </div>
      `;
      return;
    }

    filtered.forEach((char) => {
      const dormName = char.dorm.includes('Astraea') ? 'Astraea' :
                       char.dorm.includes('Hermetica') ? 'Hermetica' :
                       char.dorm.includes('Valkyrie') ? 'Valkyrie' : 'Astraea';
      const dormLower = dormName.toLowerCase();

      const isCanon = char.dorm_status === 'APPROVED_CANON';
      const dnaBadges = (char.dna || []).map(d => `<span class="dna-chip">${d}</span>`).join('');
      const initial = char.kanji ? char.kanji.charAt(0) : char.display_name.charAt(0);
      const stanceText = char.semantic_signals?.stance || char.voice_calibration?.open || char.description || 'Dedicated specialist of the XYN cognitive architecture.';

      const card = document.createElement('div');
      card.className = 'persona-dossier-card';

      card.innerHTML = `
        <div class="dossier-header-banner ${dormLower}">
          <div class="dossier-avatar-wrap">
            <div class="dossier-avatar">${initial}</div>
          </div>
          <div class="dossier-banner-tags">
            <span class="dossier-canon-tag ${isCanon ? 'approved' : 'proposed'}">
              ${isCanon ? 'APPROVED CANON' : 'PROPOSED'}
            </span>
          </div>
        </div>

        <div class="dossier-card-body">
          <div class="dossier-name-row">
            <span class="dossier-name">${char.display_name} <span style="font-size: 0.8rem; font-weight: 500; color: var(--text-muted);">XYN</span></span>
            <span class="dossier-kanji-wrap">${char.kanji ? `[${char.kanji} • ${char.kana || ''}]` : ''}</span>
          </div>

          <div class="dossier-role-text">${char.role || char.description}</div>

          <div style="font-size: 0.72rem; color: var(--text-muted); font-family: var(--font-mono);">
            DORMITORY: <strong style="color: var(--text-primary);">${char.dorm}</strong>
          </div>

          <div class="dossier-dna-row">
            ${dnaBadges}
          </div>

          <div class="dossier-quote-box">
            "${stanceText}"
          </div>

          <div class="dossier-actions-row">
            <button class="dossier-btn btn-locate" data-slug="${char.slug}">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/>
                <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>
              </svg>
              <span>Locate</span>
            </button>
            <button class="dossier-btn btn-dm" data-slug="${char.slug}">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
              </svg>
              <span>Message</span>
            </button>
          </div>
        </div>
      `;

      card.querySelector('.btn-locate')?.addEventListener('click', () => {
        if (this.onLocateOnCampus) this.onLocateOnCampus(char.slug);
      });

      card.querySelector('.btn-dm')?.addEventListener('click', () => {
        if (this.onDirectMessage) this.onDirectMessage(char.slug);
      });

      this.gridEl.appendChild(card);
    });
  }

  _bindEvents() {
    this.searchInput?.addEventListener('input', (e) => {
      this.searchQuery = e.target.value.trim();
      this.render();
    });

    document.querySelectorAll('.dorm-filter-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.dorm-filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        this.filterDorm = btn.dataset.dorm || 'all';
        this.render();
      });
    });
  }
}
