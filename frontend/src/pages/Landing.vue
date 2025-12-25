<template>
  <div class="landing-container" ref="container">
    <!-- Three.js Canvas -->
    <canvas ref="webglCanvas" class="webgl-canvas"></canvas>

    <!-- Content Sections -->
    <!-- Section 1: Hero (Neural Network State) -->
    <section class="section hero-section">
      <div class="content hero-content">
        <!-- Removed data-aos to fix typing visibility issue -->
        <h1 class="main-title gradient-text">
          {{ displayedTitle }}<span class="cursor">|</span>
        </h1>
        <p class="subtitle">{{ displayedSubtitle }}</p>
        
        <div class="scroll-down-wrapper">
            <div class="scroll-down">
                <span class="scroll-text">자세히 알아보기</span>
                <div class="arrow">↓</div>
            </div>
        </div>
      </div>
    </section>

    <!-- Section 2: Problem (Tetrahedron State) -->
    <section class="section problem-section">
      <div class="content left-align" data-aos="fade-right">
        <div class="section-label">THE PROBLEM</div>
        <h2 class="section-title">영어의 벽과<br>방대한 정보</h2>
        <p class="section-desc">
          대부분 영어로 작성된 해외 논문들.<br>
          그 양과 난이도에 발길을 돌렸던 초보 연구자와 학생들을 위해.
        </p>
      </div>
    </section>

    <!-- Section 3: Solution (Cube State) -->
    <section class="section solution-section">
      <div class="content right-align" data-aos="fade-left">
        <div class="section-label">THE SOLUTION</div>
        <h2 class="section-title">당신의 맥락을<br>이해하는 추천</h2>
        <p class="section-desc">
          단순 검색을 넘어, 유튜브 영상이나 PDF 자료와<br>
          의미적으로 유사한 arXiv 논문을 정교하게 연결합니다.
        </p>
      </div>
    </section>

    <!-- Section 4: Features (Sphere State) -->
    <section class="section features-section">
      <div class="content center-align" data-aos="fade-up">
        <div class="section-label">THE CORE</div>
        <h2 class="section-title">수준별 요약으로<br>완벽한 이해</h2>
        <p class="section-desc">
          논문의 핵심을 한눈에 파악하세요.
        </p>
      </div>
    </section>

    <!-- Section 5: CTA (Explosion State) -->
    <section class="section cta-section">
      <div class="login-wrapper" data-aos="zoom-in" data-aos-duration="1000">
        <h2 class="cta-title"> Start Your Journey </h2>
        <div id="google-btn-landing" class="google-btn-wrapper"></div>
        <div class="divider">또는</div>
        <button class="email-btn" @click="router.push('/login')">
          이메일로 시작하기
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import * as THREE from 'three'
import gsap from 'gsap'
import ScrollTrigger from 'gsap/ScrollTrigger'
import AOS from 'aos'
import 'aos/dist/aos.css'

gsap.registerPlugin(ScrollTrigger)

const router = useRouter()
const { googleLogin } = useAuth()
const webglCanvas = ref(null)

// Typewriter
const displayedTitle = ref('')
const displayedSubtitle = ref('')
const fullTitle = 'CSSite'
const fullSubtitle = 'arXiv 기반 맞춤형 해외 논문 추천 서비스'

const typeWriter = async (text, targetRef, speed) => {
  for (let i = 0; i < text.length; i++) {
    targetRef.value += text.charAt(i)
    await new Promise(resolve => setTimeout(resolve, speed))
  }
}

const startTyping = async () => {
    // Reset refs first to ensure clean state
    displayedTitle.value = ''
    displayedSubtitle.value = ''
    await typeWriter(fullTitle, displayedTitle, 150)
    await new Promise(resolve => setTimeout(resolve, 300))
    await typeWriter(fullSubtitle, displayedSubtitle, 40)
}

// Three.js Variables
let scene, camera, renderer, particles
let geometry, material
let currentPositions
let targetTetrahedron, targetCube, targetSphere, targetExplosion
const PARTICLE_COUNT = 3000
let rotationSpeed = { y: 0.001, x: 0.0005 } // Reactive object for rotation

const initThree = () => {
    scene = new THREE.Scene()
    camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000)
    camera.position.z = 30

    renderer = new THREE.WebGLRenderer({
        canvas: webglCanvas.value,
        alpha: true,
        antialias: true
    })
    renderer.setSize(window.innerWidth, window.innerHeight)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))

    geometry = new THREE.BufferGeometry()
    currentPositions = new Float32Array(PARTICLE_COUNT * 3)
    targetTetrahedron = new Float32Array(PARTICLE_COUNT * 3)
    targetCube = new Float32Array(PARTICLE_COUNT * 3)
    targetSphere = new Float32Array(PARTICLE_COUNT * 3)
    targetExplosion = new Float32Array(PARTICLE_COUNT * 3)
    
    // 1. Initial State (Random Network)
    for (let i = 0; i < PARTICLE_COUNT * 3; i++) {
        currentPositions[i] = (Math.random() - 0.5) * 50
    }

    // 2. Tetrahedron (Volume + Edges for definition)
    const tetraVertices = [
        new THREE.Vector3(10, 10, 10),
        new THREE.Vector3(-10, -10, 10),
        new THREE.Vector3(-10, 10, -10),
        new THREE.Vector3(10, -10, -10)
    ]
    for (let i = 0; i < PARTICLE_COUNT; i++) {
        const v1 = tetraVertices[Math.floor(Math.random() * 4)]
        const v2 = tetraVertices[Math.floor(Math.random() * 4)]
        const p = new THREE.Vector3().lerpVectors(v1, v2, Math.random())
        targetTetrahedron[i*3] = p.x + (Math.random()-0.5)
        targetTetrahedron[i*3+1] = p.y + (Math.random()-0.5)
        targetTetrahedron[i*3+2] = p.z + (Math.random()-0.5)
    }
    
    // 3. Cube (Corners + Edges + Faces for sharp definition)
    const cubeSize = 12
    const cornerCount = 200 // Particles dedicated to corners
    const edgeCount = 1000  // Particles dedicated to edges
    
    // Corners
    const corners = [
        [1,1,1], [1,1,-1], [1,-1,1], [1,-1,-1],
        [-1,1,1], [-1,1,-1], [-1,-1,1], [-1,-1,-1]
    ]
    
    // Edges (pairs of indices in corners array) - manually defining 12 edges would be tedious, 
    // let's just pick axis-aligned lines.
    
    for (let i = 0; i < PARTICLE_COUNT; i++) {
        let x, y, z
        
        if (i < cornerCount) {
             // 1. Highlight Corners (Clustered tightly)
             const corner = corners[i % 8]
             x = corner[0] * cubeSize + (Math.random() - 0.5) * 0.5
             y = corner[1] * cubeSize + (Math.random() - 0.5) * 0.5
             z = corner[2] * cubeSize + (Math.random() - 0.5) * 0.5
        } else if (i < cornerCount + edgeCount) {
             // 2. Highlight Edges
             // Pick an axis (0=x, 1=y, 2=z) and fixed values for others
             const axis = Math.floor(Math.random() * 3)
             const fixed1 = Math.random() > 0.5 ? 1 : -1
             const fixed2 = Math.random() > 0.5 ? 1 : -1
             const progress = (Math.random() - 0.5) * 2 // -1 to 1
             
             if (axis === 0) { // varying x, fixed y, z
                 x = progress * cubeSize
                 y = fixed1 * cubeSize
                 z = fixed2 * cubeSize
             } else if (axis === 1) { // varying y, fixed x, z
                 x = fixed1 * cubeSize
                 y = progress * cubeSize
                 z = fixed2 * cubeSize
             } else { // varying z, fixed x, y
                 x = fixed1 * cubeSize
                 y = fixed2 * cubeSize
                 z = progress * cubeSize
             }
             
             // Add slight noise to edge
             x += (Math.random() - 0.5) * 0.2
             y += (Math.random() - 0.5) * 0.2
             z += (Math.random() - 0.5) * 0.2

        } else {
            // 3. Fill Faces (Remaining particles)
            const face = Math.floor(Math.random() * 6)
            const u = (Math.random() - 0.5) * 2 * cubeSize
            const v = (Math.random() - 0.5) * 2 * cubeSize
            
            switch(face) {
                case 0: x=cubeSize; y=u; z=v; break;
                case 1: x=-cubeSize; y=u; z=v; break;
                case 2: x=u; y=cubeSize; z=v; break;
                case 3: x=u; y=-cubeSize; z=v; break;
                case 4: x=u; y=v; z=cubeSize; break;
                case 5: x=u; y=v; z=-cubeSize; break;
            }
        }

        targetCube[i*3] = x 
        targetCube[i*3+1] = y 
        targetCube[i*3+2] = z 
    }

    // 4. Sphere (Surface Only - for shell effect)
    const radius = 12
    for (let i = 0; i < PARTICLE_COUNT; i++) {
        const theta = Math.random() * Math.PI * 2
        const phi = Math.acos((Math.random() * 2) - 1)
        
        targetSphere[i*3] = radius * Math.sin(phi) * Math.cos(theta)
        targetSphere[i*3+1] = radius * Math.sin(phi) * Math.sin(theta)
        targetSphere[i*3+2] = radius * Math.cos(phi)
    }
    
    // 5. Explosion
    for (let i = 0; i < PARTICLE_COUNT * 3; i++) {
        targetExplosion[i] = (Math.random() - 0.5) * 300
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(currentPositions, 3))
    material = new THREE.PointsMaterial({
        size: 0.2,
        color: 0x2c3e50,
        transparent: true,
        opacity: 0.8,
        sizeAttenuation: true
    })

    particles = new THREE.Points(geometry, material)
    scene.add(particles)
}

const animate = () => {
    renderer.render(scene, camera)
    requestAnimationFrame(animate)
    
    // Dynamic Rotation
    particles.rotation.y += rotationSpeed.y
    particles.rotation.x += rotationSpeed.x
}

const setupRobustScroll = () => {
    const morphState = { t: 0 }
    
    // We clone initial positions to use as source 0
    // Be careful: currentPositions was modified by Three to be a BufferAttribute buffer
    // But here we need a static copy of the "Random" state
    const sourceRandom = new Float32Array(PARTICLE_COUNT * 3)
    for(let i=0; i<PARTICLE_COUNT*3; i++) sourceRandom[i] = (Math.random() - 0.5) * 50

    gsap.to(morphState, {
        t: 4,
        ease: "none",
        scrollTrigger: {
            trigger: ".landing-container",
            start: "top top",
            end: "bottom bottom",
            scrub: 0.1 // Tighter scrub for better responsiveness
        },
        onUpdate: () => {
            const time = morphState.t
            const pos = geometry.attributes.position.array
            
            let source, target, mix
            let targetPosX = 0

            if (time <= 1) {
                // Random -> Tetra (Move Right)
                source = sourceRandom
                target = targetTetrahedron
                mix = time
                targetPosX = mix * 15 
                rotationSpeed.y = 0.001 + (mix * 0.002) // Speed up slightly
            } else if (time <= 2) {
                // Tetra -> Cube (Move Left)
                source = targetTetrahedron
                target = targetCube
                mix = time - 1
                targetPosX = 15 - (mix * 30) // +15 -> -15
                
                // Spin Cube Faster
                rotationSpeed.y = 0.003 + (mix * 0.005)
                rotationSpeed.x = 0.0005 + (mix * 0.002)
            } else if (time <= 3) {
                // Cube -> Sphere (Center)
                source = targetCube
                target = targetSphere
                mix = time - 2
                targetPosX = -15 + (mix * 15) // -15 -> 0
                
                // Slow down for Sphere
                rotationSpeed.y = 0.008 - (mix * 0.006)
                rotationSpeed.x = 0.0025 - (mix * 0.002)
            } else {
                // Sphere -> Explosion
                source = targetSphere
                target = targetExplosion
                mix = time - 3
                targetPosX = 0
                rotationSpeed.y = 0.002
            }

            // Smooth Interpolation
            for(let i=0; i < PARTICLE_COUNT * 3; i++) {
                // Cubic easing for mix could be nicer: t*t*(3-2*t)
                const smoothMix = mix * mix * (3 - 2 * mix)
                pos[i] = source[i] + (target[i] - source[i]) * smoothMix
            }
            
            geometry.attributes.position.needsUpdate = true
            particles.position.x = targetPosX
        }
    })
}


const handleResize = () => {
    if (camera && renderer) {
        camera.aspect = window.innerWidth / window.innerHeight
        camera.updateProjectionMatrix()
        renderer.setSize(window.innerWidth, window.innerHeight)
    }
}

// Google Auth
const handleGoogleCallback = async (response) => {
  try {
    await googleLogin(response.credential)
    router.push('/home')
  } catch (err) {
    console.error('Google login error:', err)
    alert('Login Failed')
  }
}

onMounted(async () => {
    // 1. Initialize Visuals Immediately
    AOS.init()
    
    // 2. Initialize Three.js
    try {
        initThree()
        animate()
        setupRobustScroll()
    } catch (e) {
        console.error("ThreeJS Init Failed:", e)
    }

    // 3. Event Listeners
    window.addEventListener('resize', handleResize)

    // 4. Google Auth
    if (window.google) {
        window.google.accounts.id.initialize({
            client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,
            callback: handleGoogleCallback
        })
        const btn = document.getElementById("google-btn-landing")
        if (btn) {
           window.google.accounts.id.renderButton(btn, { theme: "outline", size: "large", width: "320" })
        }
    }

    // 5. Start Typing Animation (Non-blocking)
    startTyping()
})

onUnmounted(() => {
    window.removeEventListener('resize', handleResize)
    ScrollTrigger.getAll().forEach(t => t.kill())
    if (renderer) renderer.dispose()
})
</script>

<style scoped>
.landing-container {
    background: #f8f9fa;
    color: #2c3e50;
    font-family: 'Outfit', sans-serif;
}

/* Three.js Canvas Fixed Background */
.webgl-canvas {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 1;
    pointer-events: none; /* Let clicks pass through */
}

/* Sections */
.section {
    position: relative;
    height: 100vh;
    width: 100%;
    z-index: 10;
    display: flex;
    align-items: center;
    padding: 0 10%;
    box-sizing: border-box;
}

/* Text Positioning */
.center-align { text-align: center; margin: 0 auto; }
.left-align { text-align: left; margin-right: auto; }
.right-align { text-align: right; margin-left: auto; }

/* Typography */
.section-label { font-size: 0.9rem; font-weight: 700; color: #adb5bd; letter-spacing: 2px; margin-bottom: 1rem; }
.section-title { font-size: 3.5rem; font-weight: 800; line-height: 1.1; margin-bottom: 1.5rem; }
.section-desc { font-size: 1.5rem; color: #495057; line-height: 1.6; max-width: 800px; }

/* Hero Specific */
.hero-section {
    justify-content: center;
    text-align: center;
}
.main-title {
    font-size: 5rem; font-weight: 900; margin-bottom: 1rem;
    background: linear-gradient(45deg, #2c3e50, #3a7bd5);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.subtitle { font-size: 1.5rem; color: #868e96; margin-bottom: 2rem; min-height: 2rem;}

.scroll-down-wrapper {
    position: absolute; bottom: 10%; left: 50%; transform: translateX(-50%);
    animation: bounce 2s infinite; color: #adb5bd;
}
.arrow { font-size: 1.5rem; margin-top: 0.5rem; }
@keyframes bounce { 0%, 100% {transform:translate(-50%,0);} 50% {transform:translate(-50%,-10px);} }

/* CTA Specific */
.cta-section { 
    justify-content: center; 
}

.login-wrapper {
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(20px);
    padding: 3.5rem 2.5rem;
    border-radius: 24px;
    text-align: center;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.08);
    width: 100%;
    max-width: 400px;
}

.cta-title {
    margin-bottom: 2.5rem;
    font-size: 1.8rem;
    font-weight: 800;
}

.google-btn-wrapper {
    margin-bottom: 1rem;
    display: flex;
    justify-content: center;
}

.divider {
    margin: 1.5rem 0;
    display: flex;
    align-items: center;
    color: #adb5bd;
    font-size: 0.9rem;
    font-weight: 500;
}

.divider::before, .divider::after {
    content: "";
    flex: 1;
    height: 1px;
    background: #e9ecef;
}

.divider::before { margin-right: 1rem; }
.divider::after { margin-left: 1rem; }

.email-btn {
    padding: 1rem 2rem;
    background: #2c3e50;
    color: white;
    border: none;
    border-radius: 12px;
    cursor: pointer;
    width: 100%;
    font-size: 1.1rem;
    font-weight: 600;
    transition: all 0.3s ease;
}

.email-btn:hover {
    background: #1a252f;
    transform: translateY(-2px);
    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
}
</style>
