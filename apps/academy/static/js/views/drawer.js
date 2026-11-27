/**
 * XYN Living Academy — Dialogue Drawer & Social Chat Controller
 * Author: Hibiki Xyn & Miori Xyn
 */

import { ApiClient } from '../api.js';
import { ROOM_MESHES } from '../engine/isometric.js';

const VOICE_QUOTES = {
  '01': "Koordinasi tanpa asumsi, eksekusi dalam batas aman yang terverifikasi.",
  '02': "Spesifikasi yang ambigu adalah bibit kegagalan; definisikan kriteria dengan presisi.",
  '03': "Riset bukan sekadar mencari, melainkan memverifikasi bukti primer dari sumber terpercaya.",
  '04': "Arsitektur sistem yang elegan adalah yang memisahkan boundary dengan tanggung jawab tegas.",
  '05': "Data harus konsisten, transaksional, dan tahan terhadap gangguan kegagalan jaringan.",
  '06': "API contract adalah janji sistem; tidak boleh berubah tanpa versioning eksplisit.",
  '07': "Antarmuka harus intuitif, responsif, dan menyajikan esensi interaksi tanpa dekorasi berlebih.",
  '08': "Integritas skema database dan indeks yang efisien menjamin skalabilitas query.",
  '09': "Prompt engineering yang matang menyelaraskan intensi pengguna dan keluaran model.",
  '10': "Otomasi pipeline dan sandbox terisolasi adalah garis pertahanan stabilitas rilis.",
  '11': "Integrasi lintas subsistem memerlukan sinkronisasi pesan yang idempotent dan terkontrol.",
  '12': "Setiap anomali runtime memiliki akar masalah; cari faktanya, jangan hanya tambal gejalanya.",
  '13': "Pengujian independen membuktikan kebenaran sistem; verifikasi sebelum menyatakan selesai.",
  '14': "Kepatuhan tata kelola dan maker-checker menjamin akuntabilitas setiap deliverable.",
  '15': "Keamanan bukan fitur tambahan, melainkan batas arsitektural yang tidak boleh dilanggar.",
  '16': "Manifes rilis dan artefak terverifikasi adalah jaminan kestabilan deployment.",
  '17': "Dokumentasi yang jelas dan terstruktur adalah peta navigasi bagi seluruh tim.",
  '18': "Preservasi konteks memori mencegah amnesia multi-agent dan duplikasi kerja.",
  '19': "Refaktorisasi yang aman membersihkan akumulasi debt tanpa mengubah perilaku fungsional.",
  '20': "Pengalaman mobile harus fleksibel, cepat diakses, dan tidak boleh terpotong pada layar kecil.",
  '21': "Performa rendering dan aksesibilitas menentukan kenyamanan nyata setiap pengguna.",
};

export class DialogueDrawer {
  constructor({ entities, onMessageSent }) {
    this.entities = entities;
    this.onMessageSent = onMessageSent;

    this.selectedSlug = '01_xyn_ritsuka-orchestrator';
    this.channelMode = 'dm'; // 'dm' or 'room'
    this.isOpen = false;
    this.relationships = { edges: {} };

    this.drawerEl = document.getElementById('dialogueDrawer');
    this.ribbonScroll = document.getElementById('personaRibbonScroll');
    this.chatStream = document.getElementById('drawerChatStream');
    this.chatInput = document.getElementById('drawerChatInput');
    this.sendBtn = document.getElementById('drawerSendBtn');
    this.closeBtn = document.getElementById('drawerCloseBtn');

    // Header & Meta Elements
    this.avatarEl = document.getElementById('drawerAvatar');
    this.nameEl = document.getElementById('drawerName');
    this.kanjiEl = document.getElementById('drawerKanji');
    this.roleEl = document.getElementById('drawerRole');

    // Context & Voice Elements (Defect H fix)
    this.locationBadgeEl = document.getElementById('drawerLocationBadge');
    this.relationBadgeEl = document.getElementById('drawerRelationBadge');
    this.activityDescEl = document.getElementById('drawerActivityDesc');
    this.voiceQuoteEl = document.getElementById('drawerVoiceQuote');

    // Gauges
    this.affinityValEl = document.getElementById('gaugeAffinityVal');
    this.affinityBarEl = document.getElementById('gaugeAffinityBar');
    this.trustValEl = document.getElementById('gaugeTrustVal');
    this.trustBarEl = document.getElementById('gaugeTrustBar');

    this._bindEvents();
  }

  setRelationships(relData) {
    if (!relData) return;
    this.relationships = relData;
    this.updateGauges();
  }

  open(slug = null) {
    if (slug) this.selectPersona(slug);
    this.isOpen = true;
    this.drawerEl?.classList.add('open');
    this.chatInput?.focus();
  }

  close() {
    this.isOpen = false;
    this.drawerEl?.classList.remove('open');
  }

  toggle() {
    if (this.isOpen) this.close();
    else this.open();
  }

  selectPersona(slug) {
    this.selectedSlug = slug;
    this.updatePersonaDetails();
    this.updateRibbon();
    this.updateGauges();
  }

  updateRibbon() {
    if (!this.ribbonScroll) return;
    this.ribbonScroll.innerHTML = '';

    this.entities.characters.forEach((char) => {
      const btn = document.createElement('button');
      btn.className = `ribbon-avatar-btn ${char.slug === this.selectedSlug ? 'active' : ''}`;
      btn.title = `${char.name} (${char.dorm})`;
      btn.innerHTML = `
        <span>${char.kanji ? char.kanji.charAt(0) : char.name.charAt(0)}</span>
        <span class="ribbon-presence-dot"></span>
      `;
      btn.addEventListener('click', () => {
        this.selectPersona(char.slug);
      });
      this.ribbonScroll.appendChild(btn);
    });
  }

  updatePersonaDetails() {
    const char = this.entities.characters.get(this.selectedSlug);
    if (!char) return;

    if (this.avatarEl) {
      this.avatarEl.textContent = char.kanji ? char.kanji.charAt(0) : char.name.charAt(0);
      this.avatarEl.className = `drawer-avatar dorm-${char.dorm.toLowerCase()}`;
    }
    if (this.nameEl) this.nameEl.textContent = char.name;
    if (this.kanjiEl) this.kanjiEl.textContent = char.kanji ? `[${char.kanji}]` : '';
    if (this.roleEl) this.roleEl.textContent = `${char.dorm} • ${char.role}`;

    // Update location and activity (Defect H fix)
    const roomMesh = char.room ? ROOM_MESHES[char.room] : null;
    const roomDisplayName = roomMesh ? roomMesh.name : 'Academy Grounds';
    if (this.locationBadgeEl) {
      this.locationBadgeEl.textContent = `📍 ${roomDisplayName}`;
    }

    if (this.activityDescEl) {
      const act = char.activity || 'Active and present';
      this.activityDescEl.textContent = `☕ ${act}`;
    }

    // Voice quote
    const numPrefix = this.selectedSlug.slice(0, 2);
    const quote = VOICE_QUOTES[numPrefix] || "Mendedikasikan kemampuan untuk keunggulan operasional akademi.";
    if (this.voiceQuoteEl) {
      this.voiceQuoteEl.textContent = `"${quote}"`;
    }
  }

  updateGauges() {
    // Find edge between owner and selected persona
    const edges = this.relationships.edges || {};
    // Look up either format: "owner->slug" or "slug->owner"
    const edgeKey1 = `owner->${this.selectedSlug}`;
    const edgeKey2 = `${this.selectedSlug}->owner`;
    const edge = edges[edgeKey1] || edges[edgeKey2] || {
      affinity: 0.15,
      trust: 0.50,
      familiarity: 'Acquaintance',
    };

    const affinity = edge.affinity !== undefined ? edge.affinity : 0.2;
    const trust = edge.trust !== undefined ? edge.trust : 0.5;

    // Natural relationship title (Defect H fix)
    let relationTitle = 'Respected Colleague';
    if (trust >= 0.75) relationTitle = 'Trusted Confidant';
    else if (trust >= 0.5) relationTitle = 'Respected Colleague';
    else if (trust >= 0.3) relationTitle = 'Reliable Collaborator';
    else relationTitle = 'Acquaintance';

    if (this.relationBadgeEl) {
      this.relationBadgeEl.textContent = relationTitle;
    }

    // Affinity: map -1.0 to 1.0 -> 0% to 100%
    const affPercent = Math.round(((affinity + 1) / 2) * 100);
    const trustPercent = Math.round(trust * 100);

    if (this.affinityValEl) {
      const sign = affinity >= 0 ? '+' : '';
      this.affinityValEl.textContent = `${sign}${affinity.toFixed(2)}`;
    }
    if (this.affinityBarEl) this.affinityBarEl.style.width = `${affPercent}%`;

    if (this.trustValEl) this.trustValEl.textContent = `${trust.toFixed(2)}`;
    if (this.trustBarEl) this.trustBarEl.style.width = `${trustPercent}%`;
  }

  appendMessage({ sender, senderName, text, isUser = false }) {
    if (!this.chatStream) return;

    const msgEl = document.createElement('div');
    msgEl.className = `chat-bubble-msg ${isUser ? 'user' : 'persona'}`;
    msgEl.innerHTML = `
      <div class="chat-bubble-sender">${senderName}</div>
      <div>${text}</div>
    `;

    this.chatStream.appendChild(msgEl);
    this.chatStream.scrollTop = this.chatStream.scrollHeight;
  }

  appendPrivacyAlert(reason = 'Confidential data / secret leak pattern detected.') {
    if (!this.chatStream) return;

    const alertEl = document.createElement('div');
    alertEl.className = 'privacy-alert-card';
    alertEl.innerHTML = `
      <svg class="privacy-alert-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
        <line x1="12" y1="8" x2="12" y2="12"/>
        <line x1="12" y1="16" x2="12.01" y2="16"/>
      </svg>
      <div class="privacy-alert-content">
        <div class="privacy-alert-title">PRIVACY-B BOUNDARY GUARD ENFORCED</div>
        <div class="privacy-alert-desc">Transmission blocked. Redacted to prevent credential exposure or out-of-scope leak: "${reason}"</div>
      </div>
    `;

    this.chatStream.appendChild(alertEl);
    this.chatStream.scrollTop = this.chatStream.scrollHeight;
  }

  async sendMessage() {
    const text = this.chatInput?.value.trim();
    if (!text) return;

    const char = this.entities.characters.get(this.selectedSlug);
    const charName = char ? char.name : this.selectedSlug;
    const room = char ? char.room : 'shared_lounge';

    // Append user message immediately
    this.appendMessage({
      sender: 'owner',
      senderName: 'Owner',
      text,
      isUser: true,
    });
    this.chatInput.value = '';

    // Call API
    const res = await ApiClient.sendSocialChat('owner', this.selectedSlug, room, text);

    if (res.status === 200 && res.data.status === 'SUCCESS') {
      const reply = res.data.response || '...';
      this.appendMessage({
        sender: this.selectedSlug,
        senderName: charName,
        text: reply,
        isUser: false,
      });

      // Add speech bubble on 2.5D campus
      this.entities.addSpeechBubble(this.selectedSlug, reply);
      if (this.onMessageSent) this.onMessageSent();
    } else if (res.status === 403 || res.data.status === 'BLOCKED') {
      this.appendPrivacyAlert(res.data.reason || 'Restricted proprietary token or privacy leak prevented.');
    } else {
      this.appendMessage({
        sender: 'system',
        senderName: 'System',
        text: `Error: ${res.data.error || 'Transmission failed.'}`,
        isUser: false,
      });
    }
  }

  _bindEvents() {
    this.closeBtn?.addEventListener('click', () => this.close());

    this.sendBtn?.addEventListener('click', () => this.sendMessage());

    this.chatInput?.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this.sendMessage();
      }
    });

    // Quick Prompt Chips
    document.querySelectorAll('.quick-prompt-chip').forEach((chip) => {
      chip.addEventListener('click', () => {
        if (this.chatInput) {
          this.chatInput.value = chip.dataset.prompt || chip.textContent;
          this.sendMessage();
        }
      });
    });

    // Channel mode toggles
    document.querySelectorAll('.channel-pill-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.channel-pill-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        this.channelMode = btn.dataset.channel || 'dm';
      });
    });
  }
}
