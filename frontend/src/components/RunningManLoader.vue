<template>
  <div class="running-man-dots">
    <div class="dots-wrapper">
      <div v-for="n in 36" :key="n" :class="['dot', `d-${n}`]"></div>
    </div>
  </div>
</template>

<style scoped>
.running-man-dots {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 160px;
  width: 100%;
}

.dots-wrapper {
  position: relative;
  width: 80px;
  height: 100px;
}

.dot {
  position: absolute;
  width: 4px;
  height: 4px;
  background: #3b82f6;
  border-radius: 50%;
  box-shadow: 0 0 8px rgba(59, 130, 246, 0.5);
  animation: running-animation 1.2s infinite ease-in-out;
}

@keyframes running-animation {
  0%, 100% { transform: translate(var(--x1), var(--y1)); }
  25% { transform: translate(var(--x2), var(--y2)); }
  50% { transform: translate(var(--x3), var(--y3)); }
  75% { transform: translate(var(--x4), var(--y4)); }
}

/* Head positions (Dots 1-4) */
.d-1 { --x1: 35px; --y1: 5px; --x2: 37px; --y2: 7px; --x3: 35px; --y3: 5px; --x4: 33px; --y4: 7px; }
.d-2 { --x1: 40px; --y1: 5px; --x2: 42px; --y2: 7px; --x3: 40px; --y3: 5px; --x4: 38px; --y4: 7px; }
.d-3 { --x1: 35px; --y1: 10px; --x2: 37px; --y2: 12px; --x3: 35px; --y3: 10px; --x4: 33px; --y4: 12px; }
.d-4 { --x1: 40px; --y1: 10px; --x2: 42px; --y2: 12px; --x3: 40px; --y3: 10px; --x4: 38px; --y4: 12px; }

/* Torso (Dots 5-12) */
.d-5 { --x1: 37px; --y1: 20px; --x2: 38px; --y2: 22px; --x3: 37px; --y3: 20px; --x4: 36px; --y4: 22px; }
.d-6 { --x1: 37px; --y1: 25px; --x2: 38px; --y2: 27px; --x3: 37px; --y3: 25px; --x4: 36px; --y4: 27px; }
.d-7 { --x1: 37px; --y1: 30px; --x2: 38px; --y2: 32px; --x3: 37px; --y3: 30px; --x4: 36px; --y4: 32px; }
.d-8 { --x1: 37px; --y1: 35px; --x2: 38px; --y2: 37px; --x3: 37px; --y3: 35px; --x4: 36px; --y4: 37px; }
.d-9 { --x1: 37px; --y1: 40px; --x2: 38px; --y2: 42px; --x3: 37px; --y3: 40px; --x4: 36px; --y4: 42px; }
.d-10 { --x1: 37px; --y1: 15px; --x2: 38px; --y2: 17px; --x3: 37px; --y3: 15px; --x4: 36px; --y4: 17px; }
.d-11 { --x1: 32px; --y1: 25px; --x2: 33px; --y2: 27px; --x3: 32px; --y3: 25px; --x4: 31px; --y4: 27px; }
.d-12 { --x1: 42px; --y1: 25px; --x2: 43px; --y2: 27px; --x3: 42px; --y3: 25px; --x4: 41px; --y4: 27px; }

/* Left Arm (Dots 13-18) */
.d-13 { --x1: 30px; --y1: 20px; --x2: 40px; --y2: 25px; --x3: 50px; --y3: 30px; --x4: 40px; --y4: 25px; }
.d-14 { --x1: 25px; --y1: 25px; --x2: 45px; --y2: 30px; --x3: 55px; --y3: 35px; --x4: 45px; --y4: 30px; }
.d-15 { --x1: 20px; --y1: 30px; --x2: 50px; --y2: 35px; --x3: 60px; --y3: 40px; --x4: 50px; --y4: 35px; }
.d-16 { --x1: 15px; --y1: 35px; --x2: 55px; --y2: 40px; --x3: 65px; --y3: 45px; --x4: 55px; --y4: 40px; }
.d-17 { --x1: 10px; --y1: 40px; --x2: 60px; --y2: 45px; --x3: 70px; --y3: 50px; --x4: 60px; --y4: 45px; }
.d-18 { --x1: 5px; --y1: 45px; --x2: 65px; --y2: 50px; --x3: 75px; --y3: 55px; --x4: 65px; --y4: 50px; }

/* Right Arm (Dots 19-24) */
.d-19 { --x1: 45px; --y1: 20px; --x2: 35px; --y2: 25px; --x3: 25px; --y3: 30px; --x4: 35px; --y4: 25px; }
.d-20 { --x1: 50px; --y1: 25px; --x2: 30px; --y2: 30px; --x3: 20px; --y3: 35px; --x4: 30px; --y4: 30px; }
.d-21 { --x1: 55px; --y1: 30px; --x2: 25px; --y2: 35px; --x3: 15px; --y3: 40px; --x4: 25px; --y4: 35px; }
.d-22 { --x1: 60px; --y1: 35px; --x2: 20px; --y2: 40px; --x3: 10px; --y3: 45px; --x4: 20px; --y4: 40px; }
.d-23 { --x1: 65px; --y1: 40px; --x2: 15px; --y2: 45px; --x3: 5px; --y3: 50px; --x4: 15px; --y4: 45px; }
.d-24 { --x1: 70px; --y1: 45px; --x2: 10px; --y2: 50px; --x3: 0px; --y3: 55px; --x4: 10px; --y4: 50px; }

/* Left Leg (Dots 25-30) */
.d-25 { --x1: 35px; --y1: 45px; --x2: 45px; --y2: 55px; --x3: 35px; --y3: 65px; --x4: 25px; --y4: 55px; }
.d-26 { --x1: 30px; --y1: 55px; --x2: 55px; --y2: 65px; --x3: 30px; --y3: 75px; --x4: 15px; --y4: 65px; }
.d-27 { --x1: 25px; --y1: 65px; --x2: 65px; --y2: 75px; --x3: 25px; --y3: 85px; --x4: 5px; --y4: 75px; }
.d-28 { --x1: 20px; --y1: 75px; --x2: 75px; --y2: 80px; --x3: 20px; --y3: 95px; --x4: -5px; --y4: 80px; }
.d-29 { --x1: 15px; --y1: 85px; --x2: 80px; --y2: 85px; --x3: 15px; --y3: 100px; --x4: -10px; --y4: 85px; }
.d-30 { --x1: 10px; --y1: 95px; --x2: 85px; --y2: 90px; --x3: 10px; --y3: 105px; --x4: -15px; --y4: 90px; }

/* Right Leg (Dots 31-36) */
.d-31 { --x1: 40px; --y1: 45px; --x2: 30px; --y2: 55px; --x3: 40px; --y3: 65px; --x4: 50px; --y4: 55px; }
.d-32 { --x1: 45px; --y1: 55px; --x2: 20px; --y2: 65px; --x3: 45px; --y3: 75px; --x4: 65px; --y4: 65px; }
.d-33 { --x1: 50px; --y1: 65px; --x2: 10px; --y2: 75px; --x3: 50px; --y3: 85px; --x4: 75px; --y4: 75px; }
.d-34 { --x1: 55px; --y1: 75px; --x2: 0px; --y2: 80px; --x3: 55px; --y3: 95px; --x4: 85px; --y4: 80px; }
.d-35 { --x1: 60px; --y1: 85px; --x2: -5px; --y2: 85px; --x3: 60px; --y3: 100px; --x4: 90px; --y4: 85px; }
.d-36 { --x1: 65px; --y1: 95px; --x2: -10px; --y2: 90px; --x3: 65px; --y3: 105px; --x4: 95px; --y4: 90px; }

</style>
