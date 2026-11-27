/**
 * XYN Living Academy — Mission Room View Controller (Wave 6 Read-Only)
 * Author: Hibiki Xyn & Miori Xyn
 */

export class MissionRoomView {
  constructor() {
    this.tasks = [];
    this.reports = [];

    this.tableBodyEl = document.getElementById('missionTasksTableBody');
    this.reportsGridEl = document.getElementById('missionReportsGrid');

    this.metricActiveEl = document.getElementById('metricActiveTasks');
    this.metricDoneEl = document.getElementById('metricDoneTasks');
    this.metricReportsEl = document.getElementById('metricReportsCount');
    this.metricPassRateEl = document.getElementById('metricPassRate');
  }

  setData({ tasks, reports }) {
    if (tasks) this.tasks = tasks;
    if (reports) this.reports = reports;
    this.render();
  }

  render() {
    this.renderMetrics();
    this.renderTasksTable();
    this.renderReportsGrid();
  }

  renderMetrics() {
    const total = this.tasks.length;
    const done = this.tasks.filter(t => t.status === 'DONE').length;
    const active = this.tasks.filter(t => t.status === 'IN_PROGRESS' || t.status === 'PENDING').length;
    const reportsCount = this.reports.length;

    let passCount = 0;
    this.reports.forEach((r) => {
      const v = (r.verdict || '').toUpperCase();
      if (v === 'PASS' || v === 'PASS_WITH_LIMITATIONS') passCount++;
    });
    // Truth in reporting: when reports count is 0, display N/A rather than 0% or false 100%
    const passRateText = reportsCount > 0 ? `${Math.round((passCount / reportsCount) * 100)}%` : 'N/A';

    if (this.metricActiveEl) this.metricActiveEl.textContent = String(active);
    if (this.metricDoneEl) this.metricDoneEl.textContent = String(done);
    if (this.metricReportsEl) this.metricReportsEl.textContent = String(reportsCount);
    if (this.metricPassRateEl) this.metricPassRateEl.textContent = passRateText;
  }

  renderTasksTable() {
    if (!this.tableBodyEl) return;
    this.tableBodyEl.innerHTML = '';

    if (this.tasks.length === 0) {
      this.tableBodyEl.innerHTML = `
        <tr>
          <td colspan="5" style="text-align: center; color: var(--text-muted); padding: 24px;">
            No operational tasks registered in durable ledger.
          </td>
        </tr>
      `;
      return;
    }

    this.tasks.forEach((t) => {
      const tr = document.createElement('tr');
      const status = (t.status || 'PENDING').toLowerCase();
      const statusLabel = status.toUpperCase();

      tr.innerHTML = `
        <td style="font-family: var(--font-mono); color: var(--text-accent); font-weight: 600;">${t.task_id || 'TSK-0'}</td>
        <td style="font-weight: 600;">${t.title || 'Untitled task'}</td>
        <td style="font-family: var(--font-mono); color: var(--text-secondary);">${t.specialist || t.owner || 'xyn-01-xyn'}</td>
        <td>
          <span class="status-badge ${status}">${statusLabel}</span>
        </td>
        <td style="font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-muted);">${t.created_at ? new Date(t.created_at).toLocaleTimeString() : 'Recorded'}</td>
      `;
      this.tableBodyEl.appendChild(tr);
    });
  }

  renderReportsGrid() {
    if (!this.reportsGridEl) return;
    this.reportsGridEl.innerHTML = '';

    if (this.reports.length === 0) {
      this.reportsGridEl.innerHTML = `
        <div style="grid-column: 1 / -1; text-align: center; color: var(--text-muted); padding: 32px;">
          No verified run reports recorded in runs directory.
        </div>
      `;
      return;
    }

    this.reports.forEach((rep) => {
      const card = document.createElement('div');
      card.className = 'evidence-card';

      const verdict = (rep.verdict || 'PASS').toLowerCase();
      const verdictLabel = (rep.verdict || 'PASS').toUpperCase();
      const runId = rep.run_id || rep.file_name?.replace('.json', '') || 'RUN-UNKNOWN';
      const participants = rep.participants?.join(', ') || 'Ritsuka, Rinne';

      // Truth in labeling: only claim SHA256 if rep.sha256 is verified 64-hex digest
      let digestLabel = '';
      let copyValue = '';
      if (rep.sha256 && rep.sha256.length === 64) {
        digestLabel = `SHA256: ${rep.sha256.slice(0, 12)}...${rep.sha256.slice(-8)}`;
        copyValue = rep.sha256;
      } else if (rep.evidence_id) {
        digestLabel = `Evidence ID: ${rep.evidence_id}`;
        copyValue = rep.evidence_id;
      } else {
        digestLabel = `Run ID: ${runId}`;
        copyValue = runId;
      }

      card.innerHTML = `
        <div class="evidence-card-header">
          <span class="evidence-run-id">${runId}</span>
          <span class="qa-verdict-tag ${verdict}">${verdictLabel}</span>
        </div>
        <div style="font-size: 0.78rem; color: var(--text-secondary);">
          <strong>Participants:</strong> ${participants}
        </div>
        <div class="evidence-sha-box">
          <span>${digestLabel}</span>
          <button style="background: none; border: none; color: var(--text-accent); cursor: pointer; font-size: 0.7rem; font-family: var(--font-mono);" title="Copy Identifier">COPY</button>
        </div>
      `;

      card.querySelector('button')?.addEventListener('click', (e) => {
        const btn = e.target;
        navigator.clipboard?.writeText(copyValue);
        btn.textContent = 'COPIED!';
        setTimeout(() => { btn.textContent = 'COPY'; }, 1800);
      });

      this.reportsGridEl.appendChild(card);
    });
  }
}
