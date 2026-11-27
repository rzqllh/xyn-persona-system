/**
 * XYN Living Academy — Three.js Isometric 3D Master World Renderer v3.0
 * Author: Hibiki Xyn (Frontend Lead) & Miori Xyn (System Architect)
 */

import * as THREE from 'three';
import { Camera3D } from './camera3d.js';
import { Architecture3D } from './architecture3d.js';
import { Character3DManager } from './character3d.js';

export class WorldRenderer3D {
  constructor(canvas) {
    this.canvas = canvas;
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);

    // 1. Three.js Scene Setup (Vibrant Anime Sapphire Horizon)
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x0b1329);

    // 2. Camera Controller
    this.cameraController = new Camera3D(canvas);
    this.camera = this.cameraController.camera;

    // 3. WebGL Renderer Setup
    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      antialias: true,
      powerPreference: 'high-performance',
    });
    this.renderer.setPixelRatio(this.dpr);
    this.renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.outputEncoding = THREE.sRGBEncoding;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.08; // Balanced cinematic exposure

    // 4. Lighting Rig
    this._setupLighting();

    // 5. Procedural Architecture & Environment
    this.architecture = new Architecture3D(this.scene);

    // 6. Character Avatars & Presences
    this.characters = new Character3DManager(this.scene, this.architecture);

    // 7. Interactive State
    this.selectedRoomId = 'courtyard';
    this.hoveredRoomId = null;

    // 8. Performance Monitoring (Measured FPS)
    this.fps = 60;
    this.frameCount = 0;
    this.lastFpsUpdate = performance.now();
    this.lastFrameTime = performance.now();
    this.isRunning = false;
    this._boundLoop = this._loop.bind(this);

    // Bind resize
    this.resize();
  }

  _setupLighting() {
    // 1. Balanced Sky Ambient Fill (Preserves shadow depth)
    const ambientLight = new THREE.AmbientLight(0x93c5fd, 0.48);
    this.scene.add(ambientLight);

    // 2. Hemisphere Light (Cyan sky bounce, warm ground bounce)
    const hemiLight = new THREE.HemisphereLight(0x60a5fa, 0x1e293b, 0.42);
    hemiLight.position.set(0, 400, 0);
    this.scene.add(hemiLight);

    // 3. Key Sunlight (Warm, crisp, rich shadows)
    const sunLight = new THREE.DirectionalLight(0xfff7ed, 1.65);
    sunLight.position.set(420, 680, 360);
    sunLight.castShadow = true;

    sunLight.shadow.mapSize.width = 2048;
    sunLight.shadow.mapSize.height = 2048;
    sunLight.shadow.camera.near = 50;
    sunLight.shadow.camera.far = 1800;

    const shadowBoxSize = 460;
    sunLight.shadow.camera.left = -shadowBoxSize;
    sunLight.shadow.camera.right = shadowBoxSize;
    sunLight.shadow.camera.top = shadowBoxSize;
    sunLight.shadow.camera.bottom = -shadowBoxSize;
    sunLight.shadow.bias = -0.0004;

    this.scene.add(sunLight);
    this.sunLight = sunLight;

    // 4. Secondary Fill / Rim Light
    const fillLight = new THREE.DirectionalLight(0x38bdf8, 0.45);
    fillLight.position.set(-360, 400, -360);
    this.scene.add(fillLight);

    // 5. Courtyard Fountain Glowing Water Light
    const fountainLight = new THREE.PointLight(0x0ea5e9, 2.5, 180);
    fountainLight.position.set(0, 26, 0);
    this.scene.add(fountainLight);

    // 6. Astraea Portico Warmth (Sky/Silver Accent)
    const astraeaLight = new THREE.PointLight(0x7dd3fc, 1.3, 190);
    astraeaLight.position.set(185, 34, -150);
    this.scene.add(astraeaLight);

    // 7. Hermetica Gold Warmth
    const hermeticaLight = new THREE.PointLight(0xf59e0b, 1.5, 170);
    hermeticaLight.position.set(-195, 34, -140);
    this.scene.add(hermeticaLight);

    // 8. Valkyrie Cobalt Accent
    const valkyrieLight = new THREE.PointLight(0x2563eb, 1.4, 170);
    valkyrieLight.position.set(190, 32, 190);
    this.scene.add(valkyrieLight);

    // 9. Shared Lounge Hearth (Golden Amber Warmth)
    const loungeLight = new THREE.PointLight(0xf59e0b, 1.6, 150);
    loungeLight.position.set(0, 28, 215);
    this.scene.add(loungeLight);
  }

  resize() {
    const parent = this.canvas.parentElement;
    if (!parent) return;

    const width = parent.clientWidth;
    const height = parent.clientHeight;

    this.canvas.width = width * this.dpr;
    this.canvas.height = height * this.dpr;
    this.canvas.style.width = `${width}px`;
    this.canvas.style.height = `${height}px`;

    this.renderer.setSize(width, height, false);
    this.cameraController.resize(width, height);
  }

  start() {
    if (this.isRunning) return;
    this.isRunning = true;
    this.lastFrameTime = performance.now();
    this._loop();
  }

  stop() {
    this.isRunning = false;
  }

  _loop() {
    if (!this.isRunning) return;

    const now = performance.now();
    const deltaMs = now - this.lastFrameTime;
    this.lastFrameTime = now;

    // FPS Measurement
    this.frameCount++;
    if (now - this.lastFpsUpdate >= 1000) {
      this.fps = Math.round((this.frameCount * 1000) / (now - this.lastFpsUpdate));
      this.frameCount = 0;
      this.lastFpsUpdate = now;
    }

    const timeSec = now / 1000;

    // Update Camera damping
    this.cameraController.update();

    // Update 3D Character Figurine idle bobs & positions
    this.characters.update(timeSec);

    // Render Scene
    this.renderer.render(this.scene, this.camera);

    requestAnimationFrame(this._boundLoop);
  }

  setCatalog(catalog) {
    this.characters.setCatalog(catalog);
  }

  updatePresences(presences) {
    this.characters.updatePresences(presences);
  }

  panToRoom(roomId) {
    const meshGroup = this.architecture.buildingGroups.get(roomId);
    if (!meshGroup) return;
    this.selectedRoomId = roomId;
    this.cameraController.panToCoordinates(meshGroup.position.x, meshGroup.position.z);
  }
}
