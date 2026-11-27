/**
 * XYN Living Academy — Virtual Camera & Controller
 * Author: Hibiki Xyn
 */

import { worldToScreen, ROOM_MESHES } from './isometric.js';

export class Camera {
  constructor(canvas) {
    this.canvas = canvas;
    this.panX = canvas.width / 2;
    this.panY = canvas.height / 2 + 30;
    this.scale = 1.0;

    this.targetPanX = this.panX;
    this.targetPanY = this.panY;
    this.targetScale = this.scale;

    this.minScale = 0.55;
    this.maxScale = 2.4;
    this.damping = 0.15;

    this.userInteracted = false;
    this.isDragging = false;
    this.lastPointerX = 0;
    this.lastPointerY = 0;
    this.touchDistance = null;

    this.fitWorldToViewport(canvas.width, canvas.height);
    this._bindEvents();
  }

  fitWorldToViewport(width = this.canvas.width, height = this.canvas.height) {
    const isMobile = width < 768;
    const paddingX = isMobile ? 24 : 80;
    const paddingY = isMobile ? 40 : 80;
    const availW = Math.max(280, width - paddingX);
    const availH = Math.max(320, height - paddingY);

    const baseWorldW = 580;
    const baseWorldH = 430;

    const scaleX = availW / baseWorldW;
    const scaleY = availH / baseWorldH;
    let optimalScale = Math.min(scaleX, scaleY);
    optimalScale = Math.max(0.55, Math.min(1.8, optimalScale));

    this.targetScale = optimalScale;
    this.scale = optimalScale;

    const hudOffsetY = isMobile ? 12 : 24;
    this.targetPanX = width / 2;
    this.targetPanY = height / 2 + hudOffsetY;
    this.panX = this.targetPanX;
    this.panY = this.targetPanY;
  }

  resize(width, height) {
    if (!this.userInteracted) {
      this.fitWorldToViewport(width, height);
    } else {
      const prevCenterX = this.canvas.width / 2;
      const prevCenterY = this.canvas.height / 2;
      const diffX = width / 2 - prevCenterX;
      const diffY = height / 2 - prevCenterY;

      this.panX += diffX;
      this.panY += diffY;
      this.targetPanX += diffX;
      this.targetPanY += diffY;
    }
  }

  update() {
    this.panX += (this.targetPanX - this.panX) * this.damping;
    this.panY += (this.targetPanY - this.panY) * this.damping;
    this.scale += (this.targetScale - this.scale) * this.damping;
  }

  panToRoom(roomId) {
    const room = ROOM_MESHES[roomId];
    if (!room) return;
    this.userInteracted = true;
    this.panToCoordinates(room.x, room.y, room.z);
  }

  panToCoordinates(wx, wy, wz) {
    const curScreen = worldToScreen(wx, wy, wz, {
      panX: 0,
      panY: 0,
      scale: this.targetScale,
    });
    const centerX = this.canvas.width / 2;
    const centerY = this.canvas.height / 2;

    this.targetPanX = centerX - curScreen.x;
    this.targetPanY = centerY - curScreen.y;
  }

  zoom(delta, pivotX = this.canvas.width / 2, pivotY = this.canvas.height / 2) {
    this.userInteracted = true;
    const nextScale = Math.min(this.maxScale, Math.max(this.minScale, this.targetScale * delta));
    const factor = nextScale / this.targetScale;

    this.targetPanX = pivotX - (pivotX - this.targetPanX) * factor;
    this.targetPanY = pivotY - (pivotY - this.targetPanY) * factor;
    this.targetScale = nextScale;
  }

  resetView() {
    this.userInteracted = false;
    this.fitWorldToViewport(this.canvas.width, this.canvas.height);
  }

  _bindEvents() {
    const el = this.canvas;

    el.addEventListener('pointerdown', (e) => {
      this.userInteracted = true;
      this.isDragging = true;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;
      el.setPointerCapture(e.pointerId);
    });

    el.addEventListener('pointermove', (e) => {
      if (!this.isDragging) return;
      const dx = e.clientX - this.lastPointerX;
      const dy = e.clientY - this.lastPointerY;
      this.targetPanX += dx;
      this.targetPanY += dy;
      this.panX += dx;
      this.panY += dy;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;
    });

    const stopDrag = (e) => {
      if (this.isDragging) {
        this.isDragging = false;
        try { el.releasePointerCapture(e.pointerId); } catch (_) {}
      }
    };
    el.addEventListener('pointerup', stopDrag);
    el.addEventListener('pointercancel', stopDrag);

    el.addEventListener('wheel', (e) => {
      e.preventDefault();
      const zoomFactor = e.deltaY < 0 ? 1.12 : 0.89;
      this.zoom(zoomFactor, e.clientX, e.clientY);
    }, { passive: false });

    // Touch Pinch-to-zoom
    el.addEventListener('touchstart', (e) => {
      if (e.touches.length === 2) {
        const dx = e.touches[0].clientX - e.touches[1].clientX;
        const dy = e.touches[0].clientY - e.touches[1].clientY;
        this.touchDistance = Math.hypot(dx, dy);
      }
    });

    el.addEventListener('touchmove', (e) => {
      if (e.touches.length === 2 && this.touchDistance) {
        const dx = e.touches[0].clientX - e.touches[1].clientX;
        const dy = e.touches[0].clientY - e.touches[1].clientY;
        const dist = Math.hypot(dx, dy);
        const factor = dist / this.touchDistance;
        this.zoom(factor);
        this.touchDistance = dist;
      }
    });

    el.addEventListener('touchend', () => {
      this.touchDistance = null;
    });

    // Keyboard Navigation
    window.addEventListener('keydown', (e) => {
      // Don't trigger if user is typing in an input
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

      const panStep = 50;
      if (e.key === 'w' || e.key === 'ArrowUp') this.targetPanY += panStep;
      if (e.key === 's' || e.key === 'ArrowDown') this.targetPanY -= panStep;
      if (e.key === 'a' || e.key === 'ArrowLeft') this.targetPanX += panStep;
      if (e.key === 'd' || e.key === 'ArrowRight') this.targetPanX -= panStep;
      if (e.key === '+' || e.key === '=') this.zoom(1.15);
      if (e.key === '-' || e.key === '_') this.zoom(0.85);
      if (e.key === '0' || e.key === 'Home') this.resetView();
    });
  }
}
