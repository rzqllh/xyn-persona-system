/**
 * XYN Living Academy — 3D Procedural Architecture & Environment Builder v3.0
 * Author: Miori Xyn (System Architect) & Hibiki Xyn (Frontend Lead)
 * True 3D geometry with shadows, distinct faction styles, lighting, and landscaping.
 */

import * as THREE from 'three';

export class Architecture3D {
  constructor(scene) {
    this.scene = scene;
    this.buildingGroups = new Map(); // roomId -> THREE.Group
    this.interactiveObjects = []; // Meshes for raycasting
    this.materials = this._initMaterials();

    this.buildWorld();
  }

  _initMaterials() {
    return {
      // Ground & Plinth (Lush anime tones)
      terrainPlinth: new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.8, metalness: 0.2 }),
      plinthCornice: new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.6, metalness: 0.3 }),
      grassLawn: new THREE.MeshStandardMaterial({ color: 0x166534, roughness: 0.8, metalness: 0.05 }), // Rich deep anime emerald lawn
      plazaTile: new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.75, metalness: 0.2 }),
      plazaAccent: new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.6, metalness: 0.3 }),
      plazaCenterStar: new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.5, metalness: 0.4 }),
      cobblestonePath: new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.8, metalness: 0.2 }),
      pathBorder: new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.6, metalness: 0.3 }),

      // Central Fountain
      fountainStone: new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.35, metalness: 0.4 }),
      fountainWater: new THREE.MeshPhysicalMaterial({
        color: 0x0284c7,
        emissive: 0x0ea5e9,
        emissiveIntensity: 0.85,
        roughness: 0.05,
        metalness: 0.3,
        transmission: 0.5,
        transparent: true,
        opacity: 0.95
      }),

      // Landscaping (Vibrant Blooming Sakura / Cherry Blossom)
      trunkWood: new THREE.MeshStandardMaterial({ color: 0x451a03, roughness: 0.85, metalness: 0.0 }),
      foliageSakura1: new THREE.MeshStandardMaterial({ color: 0xec4899, roughness: 0.6, metalness: 0.0 }), // Deep Sakura Pink
      foliageSakura2: new THREE.MeshStandardMaterial({ color: 0xf43f5e, roughness: 0.6, metalness: 0.0 }), // Rose Crimson Pink
      foliageSakura3: new THREE.MeshStandardMaterial({ color: 0xf472b6, roughness: 0.55, metalness: 0.0 }), // Soft Blooming Pink
      foliageEvergreen: new THREE.MeshStandardMaterial({ color: 0x14532d, roughness: 0.75, metalness: 0.0 }),

      // Street Furniture
      benchWood: new THREE.MeshStandardMaterial({ color: 0x92400e, roughness: 0.5, metalness: 0.1 }),
      lampPostMetal: new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.3, metalness: 0.85 }),
      lanternGlow: new THREE.MeshStandardMaterial({
        color: 0xfef08a,
        emissive: 0xfef08a,
        emissiveIntensity: 1.2
      }),

      // Astraea Faction (Navy / Silver / Slate)
      astraeaWall: new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.65, metalness: 0.25 }),
      astraeaNavyTrim: new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.55, metalness: 0.35 }),
      astraeaRoofSlate: new THREE.MeshStandardMaterial({ color: 0x1d4ed8, roughness: 0.45, metalness: 0.4 }),
      astraeaSilverTrim: new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.25, metalness: 0.8 }),
      astraeaWindowGlow: new THREE.MeshStandardMaterial({
        color: 0x7dd3fc,
        emissive: 0x38bdf8,
        emissiveIntensity: 1.2,
        roughness: 0.1
      }),

      // Hermetica Faction (Charcoal / Gold / Amber)
      hermeticaWall: new THREE.MeshStandardMaterial({ color: 0x27272a, roughness: 0.8, metalness: 0.2 }),
      hermeticaCharcoal: new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.75, metalness: 0.25 }),
      hermeticaRoof: new THREE.MeshStandardMaterial({ color: 0x3f3f46, roughness: 0.55, metalness: 0.3 }),
      hermeticaGoldTrim: new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.3, metalness: 0.85 }),
      hermeticaCopperDome: new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.35, metalness: 0.7 }),
      hermeticaWindowGlow: new THREE.MeshStandardMaterial({
        color: 0xfde047,
        emissive: 0xf59e0b,
        emissiveIntensity: 1.3,
        roughness: 0.15
      }),

      // Valkyrie Faction (White / Cobalt / Cyan)
      valkyrieWall: new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.35, metalness: 0.15 }),
      valkyrieCobaltTrim: new THREE.MeshStandardMaterial({ color: 0x1d4ed8, roughness: 0.25, metalness: 0.7 }),
      valkyrieRoof: new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.35, metalness: 0.55 }),
      valkyrieWindowGlow: new THREE.MeshStandardMaterial({
        color: 0x93c5fd,
        emissive: 0x3b82f6,
        emissiveIntensity: 1.25,
        roughness: 0.1
      }),

      // Common Facilities
      loungeTimber: new THREE.MeshStandardMaterial({ color: 0x92400e, roughness: 0.7, metalness: 0.1 }),
      loungeRoof: new THREE.MeshStandardMaterial({ color: 0x78350f, roughness: 0.55, metalness: 0.15 }),
      loungeStoneChimney: new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.85, metalness: 0.15 }),
      warmWindowGlow: new THREE.MeshStandardMaterial({
        color: 0xfef08a,
        emissive: 0xfbbf24,
        emissiveIntensity: 1.3,
        roughness: 0.15
      }),

      libraryWall: new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.75, metalness: 0.25 }),
      libraryRoof: new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.5, metalness: 0.35 }),
      studioSawtoothRoof: new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.35, metalness: 0.5 }),
      studioWall: new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.65, metalness: 0.25 }),
      gameLoungeWall: new THREE.MeshStandardMaterial({ color: 0x2e1065, roughness: 0.55, metalness: 0.35 }),
      gameLoungeNeon: new THREE.MeshStandardMaterial({
        color: 0xa855f7,
        emissive: 0x818cf8,
        emissiveIntensity: 1.5,
        roughness: 0.15
      }),
    };
  }

  buildWorld() {
    this._buildTerrainPlinth();
    this._buildPathways();
    this._buildCourtyard();
    this._buildAstraeaDorm();
    this._buildHermeticaDorm();
    this._buildValkyrieDorm();
    this._buildSharedLounge();
    this._buildLibraryArchives();
    this._buildCreativeStudio();
    this._buildGameLounge();
    this._distributeLandscaping();
  }

  _buildTerrainPlinth() {
    const group = new THREE.Group();

    // 1. Master Base Plinth (Granite Retaining Wall)
    const baseGeo = new THREE.BoxGeometry(680, 26, 680);
    const baseMesh = new THREE.Mesh(baseGeo, this.materials.terrainPlinth);
    baseMesh.position.y = -13;
    baseMesh.receiveShadow = true;
    group.add(baseMesh);

    // Stone Retaining Cornice
    const corniceGeo = new THREE.BoxGeometry(690, 4, 690);
    const corniceMesh = new THREE.Mesh(corniceGeo, this.materials.plinthCornice);
    corniceMesh.position.y = -1;
    corniceMesh.receiveShadow = true;
    group.add(corniceMesh);

    // 2. Vibrant Green Anime Lawn Bed
    const lawnGeo = new THREE.BoxGeometry(650, 2, 650);
    const lawnMesh = new THREE.Mesh(lawnGeo, this.materials.grassLawn);
    lawnMesh.position.y = 1;
    lawnMesh.receiveShadow = true;
    group.add(lawnMesh);

    // 3. Central Plaza Raised Terrace (Courtyard Ground)
    const plazaGeo = new THREE.BoxGeometry(220, 3, 220);
    const plazaMesh = new THREE.Mesh(plazaGeo, this.materials.plazaTile);
    plazaMesh.position.set(0, 2.5, 0);
    plazaMesh.receiveShadow = true;
    group.add(plazaMesh);

    // Decorative Plaza Border
    const borderGeo = new THREE.BoxGeometry(228, 2.2, 228);
    const borderMesh = new THREE.Mesh(borderGeo, this.materials.plazaAccent);
    borderMesh.position.set(0, 1.8, 0);
    borderMesh.receiveShadow = true;
    group.add(borderMesh);

    // Plaza Center Radial Star Inlay
    const starGeo = new THREE.BoxGeometry(120, 3.2, 120);
    const starMesh = new THREE.Mesh(starGeo, this.materials.plazaCenterStar);
    starMesh.rotation.y = Math.PI / 4;
    starMesh.position.set(0, 2.6, 0);
    starMesh.receiveShadow = true;
    group.add(starMesh);

    this.scene.add(group);
  }

  _buildPathways() {
    const group = new THREE.Group();

    const paths = [
      // To Astraea (East / North-East)
      { x1: 95, z1: -95, x2: 175, z2: -165, w: 28 },
      // To Hermetica (West / North-West)
      { x1: -95, z1: -95, x2: -180, z2: -160, w: 28 },
      // To Valkyrie (South-East / South)
      { x1: 95, z1: 95, x2: 175, z2: 155, w: 28 },
      // To Shared Lounge (South / Center)
      { x1: 0, z1: 95, x2: 0, z2: 165, w: 30 },
      // To Creative Studio (South-West)
      { x1: -95, z1: 85, x2: -160, z2: 145, w: 26 },
      // To Library Archives (North-North-West)
      { x1: -40, z1: -95, x2: -75, z2: -180, w: 26 },
      // To Game Lounge (South-East flank)
      { x1: 85, z1: 40, x2: 155, z2: 45, w: 26 },
    ];

    paths.forEach(({ x1, z1, x2, z2, w }) => {
      const dx = x2 - x1;
      const dz = z2 - z1;
      const length = Math.hypot(dx, dz);
      const angle = Math.atan2(dx, dz);

      const pathGeo = new THREE.BoxGeometry(w, 2.5, length);
      const pathMesh = new THREE.Mesh(pathGeo, this.materials.cobblestonePath);
      pathMesh.position.set((x1 + x2) / 2, 2.3, (z1 + z2) / 2);
      pathMesh.rotation.y = angle;
      pathMesh.receiveShadow = true;
      group.add(pathMesh);

      // Path curb edges
      const curbGeo = new THREE.BoxGeometry(w + 3.5, 2.8, length);
      const curbMesh = new THREE.Mesh(curbGeo, this.materials.pathBorder);
      curbMesh.position.set((x1 + x2) / 2, 2.0, (z1 + z2) / 2);
      curbMesh.rotation.y = angle;
      curbMesh.receiveShadow = true;
      group.add(curbMesh);
    });

    this.scene.add(group);
  }

  _buildCourtyard() {
    const group = new THREE.Group();
    group.position.set(0, 0, 0);

    // 1. Centerpiece Scaled Tiered Fountain
    // Base Basin (Hexadecagon Cylinder with molded rim)
    const basinGeo = new THREE.CylinderGeometry(34, 38, 9, 20);
    const basinMesh = new THREE.Mesh(basinGeo, this.materials.fountainStone);
    basinMesh.position.y = 7;
    basinMesh.castShadow = true;
    basinMesh.receiveShadow = true;
    group.add(basinMesh);

    // Water Pool in Basin
    const waterGeo = new THREE.CylinderGeometry(31, 31, 1.5, 20);
    const waterMesh = new THREE.Mesh(waterGeo, this.materials.fountainWater);
    waterMesh.position.y = 10.5;
    group.add(waterMesh);

    // Tier 2 Fluted Pedestal & Basin
    const tier2PedGeo = new THREE.CylinderGeometry(6, 8, 12, 16);
    const tier2PedMesh = new THREE.Mesh(tier2PedGeo, this.materials.fountainStone);
    tier2PedMesh.position.y = 17;
    tier2PedMesh.castShadow = true;
    group.add(tier2PedMesh);

    const tier2BasinGeo = new THREE.CylinderGeometry(20, 22, 5, 20);
    const tier2BasinMesh = new THREE.Mesh(tier2BasinGeo, this.materials.fountainStone);
    tier2BasinMesh.position.y = 23;
    tier2BasinMesh.castShadow = true;
    group.add(tier2BasinMesh);

    // Tier 3 Spire
    const spireGeo = new THREE.ConeGeometry(4, 14, 16);
    const spireMesh = new THREE.Mesh(spireGeo, this.materials.fountainStone);
    spireMesh.position.y = 31;
    spireMesh.castShadow = true;
    group.add(spireMesh);

    // Water Spray Crest (Stylized translucent icosphere)
    const sprayGeo = new THREE.DodecahedronGeometry(3.5, 1);
    const sprayMesh = new THREE.Mesh(sprayGeo, this.materials.fountainWater);
    sprayMesh.position.y = 38;
    group.add(sprayMesh);

    // 2. Courtyard Benches & Lamp Posts
    const radius = 72;
    for (let i = 0; i < 4; i++) {
      const angle = (i * Math.PI) / 2 + Math.PI / 4;
      const bx = Math.cos(angle) * radius;
      const bz = Math.sin(angle) * radius;

      const benchGroup = this._createBench();
      benchGroup.position.set(bx, 3.5, bz);
      benchGroup.rotation.y = angle + Math.PI / 2;
      group.add(benchGroup);

      const lampAngle = angle + 0.38;
      const lx = Math.cos(lampAngle) * (radius + 20);
      const lz = Math.sin(lampAngle) * (radius + 20);
      const lampGroup = this._createLampPost();
      lampGroup.position.set(lx, 3.5, lz);
      group.add(lampGroup);
    }

    this._tagBuilding(group, 'courtyard', 'Central Courtyard', { x: 0, y: 0, z: 0 });
    this.scene.add(group);
  }

  _buildAstraeaDorm() {
    const group = new THREE.Group();
    group.position.set(185, 0, -175);

    // 0. Monumental Elevated Citadel Sub-Terrace (Pinnacle Effect)
    const terraceGeo = new THREE.BoxGeometry(136, 10, 86);
    const terrace = new THREE.Mesh(terraceGeo, this.materials.terrainPlinth);
    terrace.position.y = 5;
    terrace.receiveShadow = true;
    terrace.castShadow = true;
    group.add(terrace);

    const terraceCorniceGeo = new THREE.BoxGeometry(140, 2.5, 90);
    const terraceCornice = new THREE.Mesh(terraceCorniceGeo, this.materials.plinthCornice);
    terraceCornice.position.y = 10;
    terraceCornice.receiveShadow = true;
    group.add(terraceCornice);

    // Monumental Entrance Steps
    for (let s = 0; s < 4; s++) {
      const stepGeo = new THREE.BoxGeometry(54 - s * 4, 2.5, 8);
      const stepMesh = new THREE.Mesh(stepGeo, this.materials.astraeaSilverTrim);
      stepMesh.position.set(0, 2.5 * s + 1.25, 46 + (3 - s) * 5);
      stepMesh.receiveShadow = true;
      group.add(stepMesh);
    }

    // Main Central Wing
    const mainBodyGeo = new THREE.BoxGeometry(115, 56, 68);
    const mainBody = new THREE.Mesh(mainBodyGeo, this.materials.astraeaWall);
    mainBody.position.y = 38;
    mainBody.castShadow = true;
    mainBody.receiveShadow = true;
    group.add(mainBody);

    // Grand Slate Roof
    const roofGeo = new THREE.ConeGeometry(60, 36, 4);
    const roof = new THREE.Mesh(roofGeo, this.materials.astraeaRoofSlate);
    roof.position.y = 83;
    roof.rotation.y = Math.PI / 4;
    roof.scale.set(1.4, 1.0, 0.85);
    roof.castShadow = true;
    group.add(roof);

    // Silver Ridge Spire
    const spireGeo = new THREE.CylinderGeometry(1.5, 3.5, 26, 8);
    const spire = new THREE.Mesh(spireGeo, this.materials.astraeaSilverTrim);
    spire.position.y = 112;
    spire.castShadow = true;
    group.add(spire);

    // Classical Entrance Portico
    const porticoBaseGeo = new THREE.BoxGeometry(48, 6, 22);
    const porticoBase = new THREE.Mesh(porticoBaseGeo, this.materials.astraeaSilverTrim);
    porticoBase.position.set(0, 13, 36);
    porticoBase.receiveShadow = true;
    group.add(porticoBase);

    // 4 White Classical Doric Columns
    for (let c = -1.5; c <= 1.5; c += 1) {
      const colGeo = new THREE.CylinderGeometry(2.2, 2.8, 36, 12);
      const colMesh = new THREE.Mesh(colGeo, this.materials.astraeaSilverTrim);
      colMesh.position.set(c * 12, 32, 42);
      colMesh.castShadow = true;
      group.add(colMesh);
    }

    // Triangular Pediment over Portico
    const pedimentGeo = new THREE.ConeGeometry(28, 14, 3);
    const pediment = new THREE.Mesh(pedimentGeo, this.materials.astraeaNavyTrim);
    pediment.position.set(0, 54, 42);
    pediment.rotation.z = Math.PI;
    pediment.rotation.y = Math.PI / 2;
    pediment.scale.set(1.0, 0.45, 1.0);
    pediment.castShadow = true;
    group.add(pediment);

    // Flanking Towers
    [-60, 60].forEach((xOff) => {
      const towerGeo = new THREE.CylinderGeometry(15, 17, 72, 14);
      const tower = new THREE.Mesh(towerGeo, this.materials.astraeaNavyTrim);
      tower.position.set(xOff, 46, 10);
      tower.castShadow = true;
      group.add(tower);

      const towerSpireGeo = new THREE.ConeGeometry(17, 30, 14);
      const towerSpire = new THREE.Mesh(towerSpireGeo, this.materials.astraeaRoofSlate);
      towerSpire.position.set(xOff, 96, 10);
      towerSpire.castShadow = true;
      group.add(towerSpire);
    });

    // Glowing Arch Windows
    this._addGlowingWindows(group, [
      { x: -30, y: 42, z: 35, w: 9, h: 16, mat: this.materials.astraeaWindowGlow },
      { x: -10, y: 42, z: 35, w: 9, h: 16, mat: this.materials.astraeaWindowGlow },
      { x: 10, y: 42, z: 35, w: 9, h: 16, mat: this.materials.astraeaWindowGlow },
      { x: 30, y: 42, z: 35, w: 9, h: 16, mat: this.materials.astraeaWindowGlow },
      { x: 0, y: 26, z: 35, w: 14, h: 20, mat: this.materials.astraeaWindowGlow },
    ]);

    this._tagBuilding(group, 'dorm_astraea', 'Astraea Dormitory', { x: 185, y: 0, z: -175 });
    this.scene.add(group);
  }

  _buildHermeticaDorm() {
    const group = new THREE.Group();
    group.position.set(-195, 0, -165);

    // Main Masonry Block
    const bodyGeo = new THREE.BoxGeometry(100, 52, 68);
    const body = new THREE.Mesh(bodyGeo, this.materials.hermeticaWall);
    body.position.y = 28;
    body.castShadow = true;
    body.receiveShadow = true;
    group.add(body);

    // Charcoal Mansard Roof with Gold Trim
    const roofGeo = new THREE.BoxGeometry(92, 24, 60);
    const roof = new THREE.Mesh(roofGeo, this.materials.hermeticaRoof);
    roof.position.y = 62;
    roof.castShadow = true;
    group.add(roof);

    // Astronomical Observatory Turret & Copper/Gold Dome
    const turretGeo = new THREE.CylinderGeometry(20, 20, 32, 18);
    const turret = new THREE.Mesh(turretGeo, this.materials.hermeticaCharcoal);
    turret.position.set(24, 70, 0);
    turret.castShadow = true;
    group.add(turret);

    const domeGeo = new THREE.SphereGeometry(20, 18, 14, 0, Math.PI * 2, 0, Math.PI / 2);
    const dome = new THREE.Mesh(domeGeo, this.materials.hermeticaCopperDome);
    dome.position.set(24, 86, 0);
    dome.castShadow = true;
    group.add(dome);

    const finialGeo = new THREE.SphereGeometry(3.5, 8, 8);
    const finial = new THREE.Mesh(finialGeo, this.materials.hermeticaGoldTrim);
    finial.position.set(24, 108, 0);
    group.add(finial);

    // Gothic Pointed Buttresses
    [-52, -26, 0, 52].forEach((xOff) => {
      const buttressGeo = new THREE.BoxGeometry(7, 46, 11);
      const buttress = new THREE.Mesh(buttressGeo, this.materials.hermeticaGoldTrim);
      buttress.position.set(xOff, 25, 36);
      buttress.castShadow = true;
      group.add(buttress);
    });

    // Amber Stained Glass Windows
    this._addGlowingWindows(group, [
      { x: -38, y: 28, z: 35, w: 8, h: 20, mat: this.materials.hermeticaWindowGlow },
      { x: -13, y: 28, z: 35, w: 8, h: 20, mat: this.materials.hermeticaWindowGlow },
      { x: 26, y: 28, z: 35, w: 10, h: 24, mat: this.materials.hermeticaWindowGlow },
    ]);

    this._tagBuilding(group, 'dorm_hermetica', 'Hermetica Dormitory', { x: -195, y: 0, z: -165 });
    this.scene.add(group);
  }

  _buildValkyrieDorm() {
    const group = new THREE.Group();
    group.position.set(190, 0, 160);

    // Sleek Asymmetric Tiered Pavilion
    const tier1Geo = new THREE.BoxGeometry(110, 38, 72);
    const tier1 = new THREE.Mesh(tier1Geo, this.materials.valkyrieWall);
    tier1.position.y = 21;
    tier1.castShadow = true;
    tier1.receiveShadow = true;
    group.add(tier1);

    // Upper Cantilevered Deck
    const tier2Geo = new THREE.BoxGeometry(80, 28, 56);
    const tier2 = new THREE.Mesh(tier2Geo, this.materials.valkyrieWall);
    tier2.position.set(-10, 50, -4);
    tier2.castShadow = true;
    group.add(tier2);

    // Aerodynamic Cobalt Eaves (Thickened 7.5 units to prevent shadow peter-panning)
    const wingGeo = new THREE.BoxGeometry(120, 7.5, 78);
    const wing = new THREE.Mesh(wingGeo, this.materials.valkyrieCobaltTrim);
    wing.position.y = 41;
    wing.castShadow = true;
    group.add(wing);

    const roofWingGeo = new THREE.BoxGeometry(88, 7.5, 62);
    const roofWing = new THREE.Mesh(roofWingGeo, this.materials.valkyrieRoof);
    roofWing.position.set(-10, 65, -4);
    roofWing.castShadow = true;
    group.add(roofWing);

    // Ribbon Windows with Cyan Energy Glow
    this._addGlowingWindows(group, [
      { x: -16, y: 24, z: 37, w: 48, h: 9, mat: this.materials.valkyrieWindowGlow },
      { x: -10, y: 52, z: 25, w: 58, h: 10, mat: this.materials.valkyrieWindowGlow },
      { x: 20, y: 14, z: 52, w: 20, h: 11, mat: this.materials.valkyrieWindowGlow },
    ]);

    this._tagBuilding(group, 'dorm_valkyrie', 'Valkyrie Dormitory', { x: 190, y: 0, z: 160 });
    this.scene.add(group);
  }

  _buildSharedLounge() {
    const group = new THREE.Group();
    group.position.set(0, 0, 185);

    // Cedar Wood Main Lodge
    const bodyGeo = new THREE.BoxGeometry(95, 38, 60);
    const body = new THREE.Mesh(bodyGeo, this.materials.loungeTimber);
    body.position.y = 21;
    body.castShadow = true;
    body.receiveShadow = true;
    group.add(body);

    // Steep Pitched Gable Roof
    const roofGeo = new THREE.ConeGeometry(50, 28, 4);
    const roof = new THREE.Mesh(roofGeo, this.materials.loungeRoof);
    roof.position.y = 51;
    roof.rotation.y = Math.PI / 4;
    roof.scale.set(1.45, 1.0, 0.95);
    roof.castShadow = true;
    group.add(roof);

    // Stone Chimney
    const chimneyGeo = new THREE.BoxGeometry(11, 52, 11);
    const chimney = new THREE.Mesh(chimneyGeo, this.materials.loungeStoneChimney);
    chimney.position.set(34, 40, -12);
    chimney.castShadow = true;
    group.add(chimney);

    // Covered Porch Entrance
    const porchFloorGeo = new THREE.BoxGeometry(52, 4, 20);
    const porchFloor = new THREE.Mesh(porchFloorGeo, this.materials.benchWood);
    porchFloor.position.set(0, 4, 34);
    porchFloor.receiveShadow = true;
    group.add(porchFloor);

    const porchRoofGeo = new THREE.BoxGeometry(56, 3, 22);
    const porchRoof = new THREE.Mesh(porchRoofGeo, this.materials.loungeRoof);
    porchRoof.position.set(0, 26, 34);
    porchRoof.castShadow = true;
    group.add(porchRoof);

    // Porch Posts
    [-22, 22].forEach((xOff) => {
      const postGeo = new THREE.CylinderGeometry(1.6, 1.6, 20, 8);
      const post = new THREE.Mesh(postGeo, this.materials.benchWood);
      post.position.set(xOff, 14, 41);
      post.castShadow = true;
      group.add(post);
    });

    // Warm Interior Windows
    this._addGlowingWindows(group, [
      { x: -28, y: 20, z: 31, w: 13, h: 13, mat: this.materials.warmWindowGlow },
      { x: 28, y: 20, z: 31, w: 13, h: 13, mat: this.materials.warmWindowGlow },
      { x: 0, y: 15, z: 31, w: 11, h: 18, mat: this.materials.warmWindowGlow },
      { x: 0, y: 40, z: 30, w: 9, h: 9, mat: this.materials.warmWindowGlow },
    ]);

    this._tagBuilding(group, 'shared_lounge', 'Shared Lounge', { x: 0, y: 0, z: 185 });
    this.scene.add(group);
  }

  _buildLibraryArchives() {
    const group = new THREE.Group();
    group.position.set(-85, 0, -200);

    const hallGeo = new THREE.BoxGeometry(86, 48, 65);
    const hall = new THREE.Mesh(hallGeo, this.materials.libraryWall);
    hall.position.y = 26;
    hall.castShadow = true;
    hall.receiveShadow = true;
    group.add(hall);

    const roofGeo = new THREE.BoxGeometry(80, 18, 58);
    const roof = new THREE.Mesh(roofGeo, this.materials.libraryRoof);
    roof.position.y = 56;
    roof.castShadow = true;
    group.add(roof);

    // Archival Triangular Glass Skylights (Miori Recommendation)
    [-18, 18].forEach((xOff) => {
      const skylightGeo = new THREE.ConeGeometry(10, 14, 3);
      const skylight = new THREE.Mesh(skylightGeo, this.materials.hermeticaWindowGlow);
      skylight.position.set(xOff, 67, 0);
      skylight.rotation.z = Math.PI / 2;
      skylight.rotation.y = Math.PI / 2;
      skylight.scale.set(1.2, 0.6, 1.2);
      skylight.castShadow = true;
      group.add(skylight);
    });

    this._addGlowingWindows(group, [
      { x: -25, y: 28, z: 34, w: 10, h: 24, mat: this.materials.hermeticaWindowGlow },
      { x: 0, y: 28, z: 34, w: 10, h: 24, mat: this.materials.hermeticaWindowGlow },
      { x: 25, y: 28, z: 34, w: 10, h: 24, mat: this.materials.hermeticaWindowGlow },
    ]);

    this._tagBuilding(group, 'library_archives', 'Library Archives', { x: -85, y: 0, z: -200 });
    this.scene.add(group);
  }

  _buildCreativeStudio() {
    const group = new THREE.Group();
    group.position.set(-175, 0, 150);

    const bodyGeo = new THREE.BoxGeometry(84, 34, 62);
    const body = new THREE.Mesh(bodyGeo, this.materials.studioWall);
    body.position.y = 19;
    body.castShadow = true;
    body.receiveShadow = true;
    group.add(body);

    for (let i = -1; i <= 1; i++) {
      const sawGeo = new THREE.ConeGeometry(15, 20, 3);
      const sawMesh = new THREE.Mesh(sawGeo, this.materials.studioSawtoothRoof);
      sawMesh.position.set(i * 25, 42, 0);
      sawMesh.rotation.z = Math.PI / 2;
      sawMesh.rotation.y = Math.PI / 2;
      sawMesh.scale.set(1.4, 0.8, 1.4);
      sawMesh.castShadow = true;
      group.add(sawMesh);
    }

    this._addGlowingWindows(group, [
      { x: -22, y: 17, z: 32, w: 19, h: 15, mat: this.materials.valkyrieWindowGlow },
      { x: 20, y: 17, z: 32, w: 19, h: 15, mat: this.materials.valkyrieWindowGlow },
    ]);

    this._tagBuilding(group, 'creative_studio', 'Creative Studio', { x: -175, y: 0, z: 150 });
    this.scene.add(group);
  }

  _buildGameLounge() {
    const group = new THREE.Group();
    group.position.set(170, 0, 45);

    const bodyGeo = new THREE.BoxGeometry(82, 36, 58);
    const body = new THREE.Mesh(bodyGeo, this.materials.gameLoungeWall);
    body.position.y = 20;
    body.castShadow = true;
    body.receiveShadow = true;
    group.add(body);

    const roofGeo = new THREE.BoxGeometry(88, 5, 64);
    const roof = new THREE.Mesh(roofGeo, this.materials.gameLoungeNeon);
    roof.position.y = 39;
    roof.castShadow = true;
    group.add(roof);

    this._addGlowingWindows(group, [
      { x: -20, y: 19, z: 30, w: 22, h: 13, mat: this.materials.gameLoungeNeon },
      { x: 20, y: 19, z: 30, w: 22, h: 13, mat: this.materials.gameLoungeNeon },
    ]);

    this._tagBuilding(group, 'game_lounge', 'Game Lounge', { x: 170, y: 0, z: 45 });
    this.scene.add(group);
  }

  _distributeLandscaping() {
    const group = new THREE.Group();

    // Stylized Cherry Blossom Trees (Sakura)
    const treeCoords = [
      { x: -80, z: -70, scale: 1.5, type: 'sakura1' },
      { x: 80, z: -70, scale: 1.55, type: 'sakura2' },
      { x: -80, z: 70, scale: 1.45, type: 'sakura3' },
      { x: 80, z: 70, scale: 1.6, type: 'sakura1' },
      { x: -135, z: -40, scale: 1.7, type: 'sakura2' },
      { x: 135, z: -75, scale: 1.65, type: 'sakura3' },
      { x: -45, z: 125, scale: 1.4, type: 'sakura1' },
      { x: 65, z: 125, scale: 1.45, type: 'sakura2' },
      { x: -245, z: 55, scale: 1.8, type: 'evergreen' },
      { x: 245, z: -35, scale: 1.85, type: 'evergreen' },
      { x: 115, z: 235, scale: 1.55, type: 'sakura1' },
      { x: -125, z: 225, scale: 1.6, type: 'sakura2' },
    ];

    treeCoords.forEach(({ x, z, scale, type }) => {
      const tree = this._createTree(type);
      tree.position.set(x, 2, z);
      tree.scale.setScalar(scale);
      group.add(tree);
    });

    this.scene.add(group);
  }

  _createTree(type) {
    const group = new THREE.Group();

    // Gnarled Trunk
    const trunkGeo = new THREE.CylinderGeometry(2.5, 4.2, 22, 10);
    const trunk = new THREE.Mesh(trunkGeo, this.materials.trunkWood);
    trunk.position.y = 11;
    trunk.castShadow = true;
    group.add(trunk);

    const mat = type === 'sakura1' ? this.materials.foliageSakura1 :
                type === 'sakura2' ? this.materials.foliageSakura2 :
                type === 'sakura3' ? this.materials.foliageSakura3 :
                this.materials.foliageEvergreen;

    const clusters = [
      { y: 26, r: 14, x: 0, z: 0 },
      { y: 31, r: 11, x: 5, z: -4 },
      { y: 30, r: 10, x: -5, z: 5 },
      { y: 37, r: 8.5, x: 0, z: 1 },
    ];

    clusters.forEach(({ y, r, x, z }) => {
      const folGeo = new THREE.DodecahedronGeometry(r, 1);
      const folMesh = new THREE.Mesh(folGeo, mat);
      folMesh.position.set(x, y, z);
      folMesh.castShadow = true;
      group.add(folMesh);
    });

    return group;
  }

  _createBench() {
    const group = new THREE.Group();

    const seatGeo = new THREE.BoxGeometry(18, 2.4, 7);
    const seat = new THREE.Mesh(seatGeo, this.materials.benchWood);
    seat.position.y = 3.5;
    seat.castShadow = true;
    group.add(seat);

    [-7, 7].forEach((xOff) => {
      const legGeo = new THREE.BoxGeometry(2.2, 4.5, 6);
      const leg = new THREE.Mesh(legGeo, this.materials.fountainStone);
      leg.position.set(xOff, 2.2, 0);
      leg.castShadow = true;
      group.add(leg);
    });

    return group;
  }

  _createLampPost() {
    const group = new THREE.Group();

    const postGeo = new THREE.CylinderGeometry(1.2, 2.0, 26, 8);
    const post = new THREE.Mesh(postGeo, this.materials.lampPostMetal);
    post.position.y = 13;
    post.castShadow = true;
    group.add(post);

    const lanternGeo = new THREE.DodecahedronGeometry(3.0, 0);
    const lantern = new THREE.Mesh(lanternGeo, this.materials.lanternGlow);
    lantern.position.y = 27;
    group.add(lantern);

    return group;
  }

  _addGlowingWindows(parent, windows) {
    windows.forEach(({ x, y, z, w, h, mat }) => {
      const winGeo = new THREE.BoxGeometry(w, h, 2.5);
      const winMesh = new THREE.Mesh(winGeo, mat);
      winMesh.position.set(x, y, z);
      parent.add(winMesh);
    });
  }

  _tagBuilding(group, roomId, name, anchor) {
    group.userData = {
      isBuilding: true,
      roomId,
      name,
      anchor,
    };

    group.traverse((child) => {
      if (child.isMesh) {
        child.userData = {
          isBuilding: true,
          roomId,
          name,
          parentBuilding: group,
        };
        this.interactiveObjects.push(child);
      }
    });

    this.buildingGroups.set(roomId, group);
  }

  getBuildingAnchor(roomId) {
    const b = this.buildingGroups.get(roomId);
    if (!b) return new THREE.Vector3(0, 0, 0);
    return b.position.clone();
  }
}
