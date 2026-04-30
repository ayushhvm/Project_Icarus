import { useRef, useEffect } from 'react';

const ParticleField = () => {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    let animationFrameId;
    let particles = [];
    
    // Config
    const TARGET_PARTICLES = 150;
    const START_TIME = Date.now();
    const POPULATION_DURATION = 3000; // ms
    
    const resize = () => {
      if (!canvas.parentElement) return;
      canvas.width = canvas.parentElement.clientWidth;
      canvas.height = canvas.parentElement.clientHeight;
    };
    
    const observer = new ResizeObserver(resize);
    observer.observe(canvas.parentElement);
    resize();

    class Particle {
      constructor(isInitial = false) {
        this.x = Math.random() * canvas.width;
        this.y = Math.random() * canvas.height;
        this.size = Math.random() * 1.5 + 0.5; // 0.5 to 2.0
        // Drift slowly upwards and slightly left/right
        this.vx = (Math.random() - 0.5) * 0.3;
        this.vy = (Math.random() * -0.5) - 0.1;
        // Sparkle base opacity
        this.baseOpacity = Math.random() * 0.4 + 0.1;
        this.color = Math.random() > 0.8 ? 'rgba(232, 98, 74, ' : 'rgba(240, 237, 232, '; // mostly white, some accent-primary
        this.opacity = isInitial ? this.baseOpacity : 0;
      }

      update(timeRatio) {
        this.x += this.vx;
        this.y += this.vy;

        // Wrap around
        if (this.y < 0) this.y = canvas.height;
        if (this.x < 0) this.x = canvas.width;
        if (this.x > canvas.width) this.x = 0;

        // Fade in newly added particles
        if (this.opacity < this.baseOpacity) {
          this.opacity += 0.01;
        }

        // Slight twinkle
        const twinkle = Math.sin(Date.now() * 0.002 + this.x) * 0.1;
        const currentOpacity = Math.max(0, Math.min(1, this.opacity + twinkle));

        ctx.fillStyle = `${this.color}${currentOpacity})`;
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    // Start with a few particles
    for (let i = 0; i < 20; i++) {
      particles.push(new Particle(true));
    }

    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      const now = Date.now();
      const elapsed = now - START_TIME;
      const ratio = Math.min(1, elapsed / POPULATION_DURATION);
      
      // Gradually add particles based on time ratio
      const currentTarget = 20 + Math.floor((TARGET_PARTICLES - 20) * ratio);
      if (particles.length < currentTarget) {
        particles.push(new Particle(false));
      }

      particles.forEach(p => p.update(ratio));
      
      animationFrameId = requestAnimationFrame(render);
    };
    
    render();

    return () => {
      if (canvas.parentElement) {
        observer.unobserve(canvas.parentElement);
      }
      observer.disconnect();
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return (
    <canvas 
      ref={canvasRef} 
      className="absolute inset-0 pointer-events-none opacity-60 z-0"
    />
  );
};

export default ParticleField;
