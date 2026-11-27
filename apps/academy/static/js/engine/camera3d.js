/**
 * XYN Living Academy — Three.js Orthographic Isometric Camera Controller
 * Author: Hibiki Xyn (Frontend Lead) & Miori Xyn (System Architect)
 */

import * as THREE from 'three';

export class Camera3D {
  constructor(canvas) {
    this.canvas = canvas;
    this.aspect = canvas.clientWidth / (canvas.clientHeight || 1);
    this.baseViewSize = 480; // Optimized base visible vertical units

    // Orthographic Camera Setup
    const d = this.baseViewSize / 2;
    this.camera = new THREE.OrthographicCamera(
      -d * this.aspect,
      d * this.aspect,
      d,
      -d,
      -3000,
      5000
    );

    // Isometric Viewing Distance & Direction
    // 45-degree azimuth, ~35.26-degree elevation
    this.camDistance = 1200;
    this.isometricOffset = new THREE.Vector3(
      this.camDistance,
      this.camDistance * 1.15,
      this.camDistance
    );

    // Target Center (where the camera is looking at on the ground plane)
    this.target = new THREE.Vector3(0, 0, 0);
    this.currentTarget = new THREE.Vector3(0, 0, 0);

    // Zoom Management
    this.zoomLevel = 1.0;
    this.targetZoom = 1.0;
    this.minZoom = 0.45;
    this.maxZoom = 2.4;

    // Interaction State
    this.isDragging = false;
    this.lastPointerX = 0;
    this.lastPointerY = 0;
    this.touchStartDist = null;
    this.userInteracted = false;

    // Motion sensitivity
    const prefersReducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches;
    this.damping = prefersReducedMotion ? 1.0 : 0.18;

    this._updateCameraPlacement();
    this._bindEvents();
  }

  resize(width, height) {
    this.aspect = width / (height || 1);
    const d = (this.baseViewSize / 2) / this.zoomLevel;
    this.camera.left = -d * this.aspect;
    this.camera.right = d * this.aspect;
    this.camera.top = d;
    this.camera.bottom = -d;
    this.camera.updateProjectionMatrix();

    if (!this.userInteracted) {
      this.fitWorldToViewport(width, height);
    }
  }

  fitWorldToViewport(width, height) {
    const isMobile = width < 768;
    const isTablet = width >= 768 && width < 1024;

    if (isMobile) {
      this.targetZoom = 0.72;
      this.target.set(0, 0, 20);
    } else if (isTablet) {
      this.targetZoom = 0.88;
      this.target.set(0, 0, 0);
    } else {
      this.targetZoom = 1.05;
      this.target.set(0, 0, 0);
    }

    if (!this.userInteracted) {
      this.zoomLevel = this.targetZoom;
      this.currentTarget.copy(this.target);
      this._updateCameraPlacement();
    }
  }

  update() {
    // Smooth lerp towards target center and zoom
    this.currentTarget.lerp(this.target, this.damping);
    this.zoomLevel += (this.targetZoom - this.zoomLevel) * this.damping;

    const d = (this.baseViewSize / 2) / this.zoomLevel;
    this.camera.left = -d * this.aspect;
    this.camera.right = d * this.aspect;
    this.camera.top = d;
    this.camera.bottom = -d;
    this.camera.updateProjectionMatrix();

    this._updateCameraPlacement();
  }

  _updateCameraPlacement() {
    this.camera.position.copy(this.currentTarget).add(this.isometricOffset);
    this.camera.lookAt(this.currentTarget);
  }

  panToRoom(roomMesh) {
    if (!roomMesh) return;
    this.userInteracted = true;
    // Room position in world coordinates (converting 2D room coords to 3D X/Z)
    this.target.set(roomMesh.x, 0, roomMesh.y);
  }

  panToCoordinates(x, z) {
    this.userInteracted = true;
    this.target.set(x, 0, z);
  }

  resetView() {
    this.userInteracted = false;
    const w = this.canvas.clientWidth || 1440;
    const h = this.canvas.clientHeight || 900;
    this.fitWorldToViewport(w, h);
  }

  zoom(factor) {
    this.userInteracted = true;
    this.targetZoom = Math.max(this.minZoom, Math.min(this.maxZoom, this.targetZoom * factor));
  }

  _bindEvents() {
    const canvas = this.canvas;

    // Mouse / Pointer Drag Pan
    canvas.addEventListener('pointerdown', (e) => {
      if (e.button !== 0) return; // Primary button only
      this.isDragging = true;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;
      canvas.setPointerCapture(e.pointerId);
    });

    canvas.addEventListener('pointermove', (e) => {
      if (!this.isDragging) return;

      const dx = e.clientX - this.lastPointerX;
      const dy = e.clientY - this.lastPointerY;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;

      if (Math.abs(dx) > 1 || Math.abs(dy) > 1) {
        this.userInteracted = true;
      }

      // Convert screen delta to isometric ground plane translation
      // In isometric: screen right moves (+X, -Z), screen up moves (-X, -Z)
      const scale = (this.baseViewSize / (canvas.clientHeight || 600)) / this.zoomLevel * 0.9;

      const rightVec = new THREE.Vector3(1, 0, -1).normalize();
      const upVec = new THREE.Vector3(-1, 0, -1).normalize();

      const move = new THREE.Vector3()
        .addScaledVector(rightVec, -dx * scale)
        .addScaledVector(upVec, dy * scale);

      this.target.add(move);

      // Clamp panning bounds to prevent losing campus
      this.target.x = Math.max(-450, Math.min(450, this.target.x));
      this.target.z = Math.max(-450, Math.min(450, this.target.z));
    });

    const stopDrag = (e) => {
      if (this.isDragging) {
        this.isDragging = false;
        try { canvas.releasePointerCapture(e.pointerId); } catch (_) {}
      }
    };

    canvas.addEventListener('pointerup', stopDrag);
    canvas.addEventListener('pointercancel', stopDrag);

    // Mouse Wheel Zoom
    canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      const delta = e.deltaY;
      const factor = delta > 0 ? 0.9 : 1.1;
      this.zoom(factor);
    }, { passive: false });

    // Touch Pinch-to-Zoom
    canvas.addEventListener('touchstart', (e) => {
      if (e.touches.length === 2) {
        const dx = e.touches[0].clientX - e.touches[1].clientX;
        const dy = e.touches[0].clientY - e.touches[1].clientY;
        this.touchStartDist = Math.hypot(dx, dy);
      }
    }, { passive: true });

    canvas.addEventListener('touchmove', (e) => {
      if (e.touches.length === 2 && this.touchStartDist) {
        const dx = e.touches[0].clientX - e.touches[1].clientX;
        const dy = e.touches[0].clientY - e.touches[1].clientY;
        const dist = Math.hypot(dx, dy);
        const factor = dist / this.touchStartDist;
        if (Math.abs(factor - 1) > 0.05) {
          this.zoom(factor > 1 ? 1.05 : 0.95);
          this.touchStartDist = dist;
        }
      }
    }, { passive: true });

    canvas.addEventListener('touchend', (e) => {
      if (e.touches.length < 2) {
        this.touchStartDist = null;
      }
    }, { passive: true });
  }
}
