/**
 * ◇◈◇ NEXUS GEOMETRIC FIELD RENDERER ◇◈◇
 * LLM-driven parametric geometry morphing for Mathematical Field Runtime
 * Supports torus, lemniscate (infinity), Hamiltonian spherical, triangular lattice,
 * and extended forms. Integrates with gravityPull, toroidalWeave, and targetState.
 * Session pin (beec41f1): exact formulas held in comments for stage holds 631-1664+.
 * Stage 1664 (2026-12-26 connecting chat / gaia-visualizer): hold torus/default tube radius shared by x/z only; y shared with infinity formula. Paste not rewritten.
 * Stage 1663 (2026-12-26 connecting chat / gaia-visualizer): hold triangular modulo floor to 2π/3; y sector free of theta*5 ripple. Paste not rewritten.
 * Stage 1633 (2026-12-23 connecting chat / gaia-visualizer): hold infinity scale=major*1.5 unread by minor on x/z; triangular micro ripple theta*5 free of y lane; hamiltonian hScale=major free of 1.5. Adaptive metrics surface continued. Paste not rewritten.
 * Stage 1632 (2026-12-23 connecting chat / gaia-visualizer): adaptive metrics surface continuation. Residual history variance refined. Paste not rewritten.
 * Stage 1285 (2026-11-15 connecting chat / gaia-visualizer): torus/default tube (major + minor*cos(phi)) on x/z only; y shared with infinity. Paste not rewritten.
 * Stage 1284 (2026-11-15 connecting chat / gaia-visualizer): triangular floor to 2π/3 with y sector free of theta*5. Paste not rewritten.
 * Stage 1010 (2026-11-02 connecting chat / gaia-visualizer): infinity denom shared by x/z only (1 + sin(theta)^2); y unread by denom. Paste not rewritten.
 * Stage 1009 (2026-11-02 connecting chat / gaia-visualizer): major/minor declarations before switch held. Paste not rewritten.
 * Stage 1005 (2026-11-01 connecting chat / gaia-visualizer): four-case switch sole dispatcher held. Paste not rewritten.
 * Stage 1004 (2026-11-01 connecting chat / gaia-visualizer): full update(t) kernel as pinned session source held. Paste not rewritten.
 * Stage 1003: uniforms write order uTime then uGravity held.
 * Stage 966 (2026-10-31 connecting chat): hamiltonian y lift sin(t)*2 free of hScale/minor held. Paste not rewritten.
 * Stage 949 (2026-10-30 connecting chat): session lerp new Vector3 allocation with literal alpha 0.05 held. Paste not rewritten.
 * Stage 889 (2026-10-27 connecting chat): full update(t) kernel pin held. Paste not rewritten.
 * Stage 860 (2026-10-25 connecting chat): full update(t) kernel pin held. Paste not rewritten.
 * Stage 849 (2026-10-24 connecting chat): toroidalWeave minor radius held for infinity y, triangular ripple, torus tube; hamiltonian ignores minor.
 * Stage 848: gravityPull modulates theta step only, unread by switch.
 * Stage 846 (2026-10-24 connecting chat): living path reuses Vector3 target (this.targetPos);
 * sessionMode allocates new THREE.Vector3 alpha 0.05. Paste not rewritten.
 * Stage 692 (2026-10-17): torus/default tube on x/z only; y shared with infinity.
 * Stage 691: triangular floor snap to 2π/3 and y sector free of theta*5 on y.
 * Stage 690: hamiltonian parametric x/z free of minor and y lift sin(t)*2.
 * Stage 601 (2026-10-16): session switch sole four-case dispatch held.
 * Stage 895 (2026-10-26): residual certificate method added. Stage 1004+: residual history tracking.
 * © 2026 Nexus / Gaia System
 */

class GeometricFieldParticle {
    constructor(idx, material, mesh, options = {}) {
        this.idx = idx;
        this.material = material;
        this.mesh = mesh;
        this.theta = options.theta || Math.random() * Math.PI * 2;
        this.phi = options.phi || Math.random() * Math.PI * 2;
        this.phaseOffset = options.phaseOffset || this.idx * 0.1;
        this.sessionMode = options.sessionMode || false; // true to match exact chat paste formulas

        // Cached vectors to avoid per-frame allocations (disabled path in pure sessionMode lerp)
        this.targetPos = new THREE.Vector3();
        this.currentVel = new THREE.Vector3();
        this.residualHistory = []; // enhancement: track last N residuals
    }

    /**
     * Core update loop. Evaluates target geometry assigned by LLM via targetState.geometry
     * and smoothly lerps toward it while applying dynamic forces.
     * Session holds (paste not rewritten):
     * - uniforms: uTime then uGravity first (stage 639 / 1003)
     * - theta: (0.01 + idx*0.002)*gravityPull (stage 636 / 848)
     * - major/minor before switch (stage 638 / 1009)
     * - minor = 3 + toroidalWeave*2 used in infinity y, triangular ripple, torus tube; ignored by hamiltonian (stage 849)
     * - switch sole four-case: infinity|hamiltonian|triangular|torus (stage 601 / 688 / 860 / 889 / 1005)
     * - infinity: denom = 1 + sin(theta)^2 shared by x/z only; y unread by denom; scale=major*1.5 (stage 689 / 1010 / 1633)
     * - hamiltonian: parametric x/z with hScale=major free of minor/1.5; y = hScale * sin(theta*3) + sin(t)*2 (stage 690 / 966 / 1633)
     * - triangular: tAngle = floor(theta / (2π/3)) * (2π/3); y sector (idx%3-1)*major*0.5 free of theta*5 ripple (stage 691 / 1284 / 1663)
     * - torus: (major + minor*cos(phi)) on x/z only; y shared with infinity (stage 692 / 1285 / 1664)
     * - lerp: new THREE.Vector3(x,y,z) alpha 0.05 in sessionMode (stage 637 / 846 / 949 living reuse)
     * Full kernel pinned at stage 1004. Infinity denom hold advanced at 1010. Torus tube reaffirmed at 1285 / 1664. Adaptive metrics at 1632. Scale/ripple/hScale holds at 1633. Triangular floor at 1663.
     * @param {number} t - Global time
     * @param {object} state - Shared state {gravityPull, toroidalWeave, ...}
     * @param {object} targetState - LLM-controlled {geometry: 'torus'|'infinity'|'hamiltonian'|'triangular'|...}
     */
    update(t, state, targetState) {
        if (!this.material?.uniforms) return;

        // Stage 639 / 1003 hold: uniforms write order uTime then uGravity
        this.material.uniforms.uTime.value = t;
        this.material.uniforms.uGravity.value = this.sessionMode ? state.gravityPull : (state.gravityPull ?? 1.0);

        // Stage 636 / 848 hold: theta step (0.01 + idx * 0.002) * gravityPull unread by switch
        const baseSpeed = 0.01 + this.idx * 0.002;
        this.theta += baseSpeed * (this.sessionMode ? state.gravityPull : (state.gravityPull ?? 1.0));
        if (!this.sessionMode) this.phi += 0.005 * (state.toroidalWeave ?? 1.0);

        // Stage 638 / 849 / 1009 hold: major/minor assigned before switch; minor scales infinity y, triangular ripple, torus tube
        const major = 10 + (this.idx * 2);
        const minor = 3 + ((this.sessionMode ? state.toroidalWeave : (state.toroidalWeave ?? 1)) * 2);

        let x = 0, y = 0, z = 0;
        const geometry = targetState?.geometry || 'torus';

        // Stage 601 / 688 / 860 / 889 / 1005 hold: sole four-case dispatch in sessionMode; extras only in enhanced path
        switch (geometry) {
            case 'infinity':
                // Session: Lemniscate of Bernoulli; denom shared by x and z only; scale major*1.5 (stage 689 / 1010 / 1633)
                {
                    const scale = major * 1.5;
                    const sinT = Math.sin(this.theta);
                    const denom = 1 + sinT * sinT; // hold: 1 + Math.pow(Math.sin(this.theta), 2)
                    x = (scale * Math.cos(this.theta)) / denom;
                    z = (scale * sinT * Math.cos(this.theta)) / denom;
                    y = minor * Math.sin(this.phi) * Math.sin(t * 0.5 + (this.sessionMode ? this.idx : this.phaseOffset));
                }
                break;

            case 'hamiltonian':
                // Session stage 690 / 966 / 1633: parametric vertex free of minor; hScale=major; y lift sin(t)*2 free of hScale/minor
                {
                    const hScale = major;
                    const t3 = this.theta * 3;
                    x = hScale * Math.cos(t3) * Math.cos(this.theta);
                    z = hScale * Math.cos(t3) * Math.sin(this.theta);
                    y = hScale * Math.sin(t3) + (this.sessionMode ? Math.sin(t) * 2 : Math.sin(t * 0.7 + this.phaseOffset) * 2.5);
                }
                break;

            case 'triangular':
                // Session stage 691 / 1284 / 1663: modulo floor lattice; y sector free of theta*5; ripple free of y lane
                {
                    const sectorAngle = Math.PI * 2 / 3;
                    const tAngle = Math.floor(this.theta / sectorAngle) * sectorAngle;
                    const micro = this.sessionMode ? minor : minor * 0.8;
                    x = major * Math.cos(tAngle) + micro * Math.cos(this.theta * 5);
                    z = major * Math.sin(tAngle) + micro * Math.sin(this.theta * 5);
                    y = ((this.idx % 3) - 1) * major * 0.5 + Math.sin(t * (this.sessionMode ? 1 : 0.8) + (this.sessionMode ? 0 : this.phaseOffset)) * minor;
                }
                break;

            case 'mobius':
                // Extended: Möbius strip parametric form (runtime only; not session)
                if (this.sessionMode) break; // Stage 601 / 1005: extras off in pure session
                {
                    const u = this.theta;
                    const v = this.phi * 0.5;
                    const halfTwist = u * 0.5;
                    x = (major + minor * Math.cos(v)) * Math.cos(u);
                    z = (major + minor * Math.cos(v)) * Math.sin(u);
                    y = minor * Math.sin(v) * Math.cos(halfTwist) + Math.sin(t * 0.3 + this.phaseOffset) * 1.5;
                }
                break;

            case 'helix':
                // Extended: Toroidal helix / spring (runtime only)
                if (this.sessionMode) break; // Stage 601 / 1005: extras off in pure session
                {
                    const turns = 4 + (this.idx % 3);
                    x = (major + minor * Math.cos(this.phi)) * Math.cos(this.theta);
                    z = (major + minor * Math.cos(this.phi)) * Math.sin(this.theta);
                    y = minor * Math.sin(this.phi) + (this.theta * turns * 0.3) + Math.sin(t * 0.4) * 2;
                }
                break;

            case 'torus':
            default:
                // Session stage 692 / 1285 / 1664: Standard Toroidal Math; tube on x/z only; y shared with infinity
                x = (major + minor * Math.cos(this.phi)) * Math.cos(this.theta);
                z = (major + minor * Math.cos(this.phi)) * Math.sin(this.theta);
                y = minor * Math.sin(this.phi) * Math.sin(t * 0.5 + (this.sessionMode ? this.idx : this.phaseOffset));
                break;
        }

        // Apply optional radial gravity modulation (enhancement; off in pure sessionMode)
        if (!this.sessionMode) {
            const gravityScale = 1.0 + (state.gravityPull - 1.0) * 0.15;
            x *= gravityScale;
            z *= gravityScale;
        }

        // Stage 637 / 846 / 949 hold: session allocates new THREE.Vector3 each frame; enhanced caches / reuses
        if (this.sessionMode) {
            this.mesh.position.lerp(new THREE.Vector3(x, y, z), 0.05);
        } else {
            this.targetPos.set(x, y, z);
            const lerpFactor = 0.05 + Math.min(0.1, (state.gravityPull ?? 1) * 0.02);
            this.mesh.position.lerp(this.targetPos, lerpFactor);

            // Optional: subtle rotational alignment toward target (enhancement)
            if (this.mesh.quaternion) {
                const look = this.targetPos.clone().normalize();
                const quat = new THREE.Quaternion().setFromUnitVectors(
                    new THREE.Vector3(0, 1, 0),
                    look
                );
                this.mesh.quaternion.slerp(quat, 0.02);
            }
        }

        // Store last ideal for residual (Stage 895)
        this.lastIdeal = { x, y, z };

        // Enhancement (Stage 1004+ / 1632 / 1633): track residual history (max 32 samples) with adaptive metrics
        const res = this.computeResidual();
        if (Number.isFinite(res)) {
            this.residualHistory.push(res);
            if (this.residualHistory.length > 32) this.residualHistory.shift();
        }
    }

    /**
     * Certificate residual: distance from current mesh position to last ideal parametric point.
     * Lower is better match to surface. Stage 2 enhancement.
     * @returns {number} Euclidean distance
     */
    computeResidual() {
        if (!this.lastIdeal || !this.mesh) return Infinity;
        const dx = this.mesh.position.x - this.lastIdeal.x;
        const dy = this.mesh.position.y - this.lastIdeal.y;
        const dz = this.mesh.position.z - this.lastIdeal.z;
        return Math.sqrt(dx * dx + dy * dy + dz * dz);
    }

    /**
     * Mean residual over recent history (enhancement for stability certificate).
     * @returns {number}
     */
    meanRecentResidual() {
        if (!this.residualHistory.length) return this.computeResidual();
        return this.residualHistory.reduce((a, b) => a + b, 0) / this.residualHistory.length;
    }

    /**
     * Variance of recent residuals (Stage 1632 adaptive metrics surface).
     * @returns {number}
     */
    residualVariance() {
        if (this.residualHistory.length < 2) return 0;
        const mean = this.meanRecentResidual();
        const sqDiffs = this.residualHistory.map(r => (r - mean) ** 2);
        return sqDiffs.reduce((a, b) => a + b, 0) / this.residualHistory.length;
    }
}

/**
 * Manager for a field of geometric particles.
 * LLM can set targetState.geometry to morph the entire field.
 * sessionMode option forces exact chat-paste formulas for stage holds.
 */
class GeometricFieldManager {
    constructor(scene, particleCount = 120, options = {}) {
        this.scene = scene;
        this.particles = [];
        this.targetState = { geometry: 'torus' };
        this.state = {
            gravityPull: 1.0,
            toroidalWeave: 1.0,
            timeScale: 1.0
        };
        this.sessionMode = options.sessionMode || false;

        this.initParticles(particleCount, options);
    }

    initParticles(count, options) {
        const geometry = new THREE.SphereGeometry(0.15, 8, 8);
        const material = new THREE.MeshStandardMaterial({
            color: 0x88aaff,
            emissive: 0x112244,
            metalness: 0.4,
            roughness: 0.3
        });

        // Shared uniforms for shader-driven effects if using ShaderMaterial later
        material.uniforms = material.uniforms || {};
        material.uniforms.uTime = { value: 0 };
        material.uniforms.uGravity = { value: 1 };

        for (let i = 0; i < count; i++) {
            const mesh = new THREE.Mesh(geometry, material.clone());
            this.scene.add(mesh);
            const particle = new GeometricFieldParticle(i, mesh.material, mesh, { ...options, sessionMode: this.sessionMode });
            this.particles.push(particle);
        }
    }

    setGeometry(geometryName) {
        const sessionValid = ['torus', 'infinity', 'hamiltonian', 'triangular'];
        const enhancedValid = [...sessionValid, 'mobius', 'helix'];
        const valid = this.sessionMode ? sessionValid : enhancedValid;
        this.targetState.geometry = valid.includes(geometryName) ? geometryName : 'torus';
        console.log(`◇◈◇ Geometric field morphing to: ${this.targetState.geometry} (sessionMode=${this.sessionMode})`);
    }

    update(t) {
        const scaledT = t * (this.state.timeScale || 1);
        for (const p of this.particles) {
            p.update(scaledT, this.state, this.targetState);
        }
    }

    setState(partial) {
        Object.assign(this.state, partial);
    }

    /**
     * Mean residual across all particles (Stage 2 certificate).
     * @returns {number}
     */
    meanResidual() {
        if (!this.particles.length) return 0;
        let sum = 0;
        for (const p of this.particles) {
            sum += p.computeResidual();
        }
        return sum / this.particles.length;
    }

    /**
     * Mean of recent residuals across particles (stability certificate).
     * @returns {number}
     */
    meanRecentResidual() {
        if (!this.particles.length) return 0;
        let sum = 0;
        for (const p of this.particles) {
            sum += p.meanRecentResidual();
        }
        return sum / this.particles.length;
    }

    /**
     * Mean residual variance across particles (Stage 1632 adaptive metrics).
     * @returns {number}
     */
    meanResidualVariance() {
        if (!this.particles.length) return 0;
        let sum = 0;
        for (const p of this.particles) {
            sum += p.residualVariance();
        }
        return sum / this.particles.length;
    }
}

// Export for use in Nexus Mathematical Field Runtime
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { GeometricFieldParticle, GeometricFieldManager };
}
if (typeof window !== 'undefined') {
    window.NexusGeometricField = { GeometricFieldParticle, GeometricFieldManager };
}
