import React, { useRef, useEffect, useState } from 'react';
import { Play, Pause, RefreshCw, Eye, Video, ShieldCheck } from 'lucide-react';

interface TrafficCanvasProps {
  nsGreen: boolean;
  ewGreen: boolean;
  activeGreenSec: number;
}

export const TrafficCanvasPlayer: React.FC<TrafficCanvasProps> = ({ nsGreen, ewGreen, activeGreenSec }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [isPlaying, setIsPlaying] = useState(true);
  const [simTime, setSimTime] = useState(0.0);
  const [useMp4Video, setUseMp4Video] = useState(false);

  useEffect(() => {
    let animId: number;
    let lastTs = performance.now();

    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Vehicle positions state
    const vehicles = [
      { id: 1, type: 'car', dir: 'N', x: 280, y: -40, speed: 2.2, stopped: false },
      { id: 2, type: 'bus', dir: 'N', x: 280, y: -120, speed: 1.6, stopped: false },
      { id: 3, type: 'car', dir: 'N', x: 280, y: -200, speed: 2.4, stopped: false },
      { id: 4, type: 'moto', dir: 'N', x: 280, y: -270, speed: 3.2, stopped: false },

      { id: 5, type: 'car', dir: 'S', x: 320, y: 440, speed: 2.5, stopped: false },
      { id: 6, type: 'car', dir: 'S', x: 320, y: 520, speed: 2.0, stopped: false },
      { id: 7, type: 'bus', dir: 'S', x: 320, y: 600, speed: 1.5, stopped: false },

      { id: 8, type: 'car', dir: 'E', x: 640, y: 180, speed: 2.2, stopped: false },
      { id: 9, type: 'moto', dir: 'E', x: 720, y: 180, speed: 3.0, stopped: false },

      { id: 10, type: 'car', dir: 'W', x: -40, y: 220, speed: 2.4, stopped: false },
      { id: 11, type: 'car', dir: 'W', x: -120, y: 220, speed: 2.1, stopped: false },
    ];

    const render = (now: number) => {
      const dt = (now - lastTs) / 1000;
      lastTs = now;

      if (isPlaying) {
        setSimTime((prev) => (prev + dt) % 15.0);

        // Update positions
        vehicles.forEach((v) => {
          let stop = false;
          if (v.dir === 'N') {
            if (!nsGreen && v.y >= 90 && v.y <= 130) stop = true;
            if (!stop) v.y += v.speed;
            if (v.y > 420) v.y = -60;
          } else if (v.dir === 'S') {
            if (!nsGreen && v.y <= 280 && v.y >= 240) stop = true;
            if (!stop) v.y -= v.speed;
            if (v.y < -60) v.y = 440;
          } else if (v.dir === 'E') {
            if (!ewGreen && v.x <= 360 && v.x >= 320) stop = true;
            if (!stop) v.x -= v.speed;
            if (v.x < -60) v.x = 640;
          } else if (v.dir === 'W') {
            if (!ewGreen && v.x >= 200 && v.x <= 240) stop = true;
            if (!stop) v.x += v.speed;
            if (v.x > 640) v.x = -60;
          }
          v.stopped = stop;
        });
      }

      // Draw background
      ctx.fillStyle = '#0f172a';
      ctx.fillRect(0, 0, 600, 400);

      // Draw Roads
      ctx.fillStyle = '#1e293b';
      ctx.fillRect(250, 0, 100, 400); // Vertical
      ctx.fillRect(0, 150, 600, 100); // Horizontal

      // Intersection Box
      ctx.fillStyle = '#0f172a';
      ctx.fillRect(250, 150, 100, 100);
      ctx.strokeStyle = '#334155';
      ctx.lineWidth = 2;
      ctx.strokeRect(250, 150, 100, 100);

      // Yellow Center Lines
      ctx.strokeStyle = '#f59e0b';
      ctx.lineWidth = 2;
      ctx.setLineDash([8, 8]);
      ctx.beginPath();
      ctx.moveTo(300, 0); ctx.lineTo(300, 150);
      ctx.moveTo(300, 250); ctx.lineTo(300, 400);
      ctx.moveTo(0, 200); ctx.lineTo(250, 200);
      ctx.moveTo(350, 200); ctx.lineTo(600, 200);
      ctx.stroke();
      ctx.setLineDash([]);

      // Stop Lines
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(250, 145, 50, 5); // N
      ctx.fillRect(300, 250, 50, 5); // S
      ctx.fillRect(245, 150, 5, 50); // W
      ctx.fillRect(350, 200, 5, 50); // E

      // Signal Light Indicators
      ctx.fillStyle = nsGreen ? '#10b981' : '#ef4444';
      ctx.beginPath(); ctx.arc(235, 135, 10, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(365, 265, 10, 0, Math.PI * 2); ctx.fill();

      ctx.fillStyle = ewGreen ? '#10b981' : '#ef4444';
      ctx.beginPath(); ctx.arc(365, 135, 10, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(235, 265, 10, 0, Math.PI * 2); ctx.fill();

      // Draw Vehicles & YOLO Bounding Boxes
      vehicles.forEach((v) => {
        let w = 24, h = 16, color = '#3b82f6';
        if (v.type === 'bus') { w = 32; h = 18; color = '#ef4444'; }
        if (v.type === 'moto') { w = 14; h = 10; color = '#f59e0b'; }

        // Swap w and h for N/S vehicles
        if (v.dir === 'N' || v.dir === 'S') {
          const temp = w; w = h; h = temp;
        }

        // Draw vehicle fill
        ctx.fillStyle = color;
        ctx.fillRect(v.x - w / 2, v.y - h / 2, w, h);

        // Draw Bounding Box
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.5;
        ctx.strokeRect(v.x - w / 2 - 3, v.y - h / 2 - 3, w + 6, h + 6);

        // Label
        ctx.fillStyle = '#ffffff';
        ctx.font = '9px monospace';
        ctx.fillText(`#${v.id}`, v.x - w / 2 - 2, v.y - h / 2 - 5);
      });

      animId = requestAnimationFrame(render);
    };

    animId = requestAnimationFrame(render);
    return () => cancelAnimationFrame(animId);
  }, [isPlaying, nsGreen, ewGreen]);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <span className="badge badge-green">
            <Eye size={12} /> LIVE 15s AI VIDEO SIMULATION
          </span>
          <button
            onClick={() => setUseMp4Video(!useMp4Video)}
            style={{
              background: 'rgba(255,255,255,0.06)', border: '1px solid var(--border-color)',
              color: '#fff', fontSize: '0.75rem', padding: '4px 10px', borderRadius: '6px', cursor: 'pointer'
            }}
          >
            {useMp4Video ? 'Switch to Canvas Rendering' : 'Switch to Generated 1080p MP4 Video'}
          </button>
        </div>

        <button
          onClick={() => setIsPlaying(!isPlaying)}
          style={{
            background: 'rgba(59, 130, 246, 0.2)', border: '1px solid var(--accent-blue)',
            color: 'var(--accent-blue)', fontSize: '0.8rem', fontWeight: 600, padding: '4px 12px',
            borderRadius: '6px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '4px'
          }}
        >
          {isPlaying ? <Pause size={12} /> : <Play size={12} />}
          {isPlaying ? 'Pause Simulation' : 'Play Simulation'}
        </button>
      </div>

      {useMp4Video ? (
        <div style={{ width: '100%', borderRadius: '12px', overflow: 'hidden', border: '1px solid rgba(255,255,255,0.15)' }}>
          <video
            src="/traffic_simulation_15s.mp4"
            autoPlay
            loop
            muted
            controls
            style={{ width: '100%', display: 'block', maxHeight: '380px', objectFit: 'cover' }}
          />
        </div>
      ) : (
        <div style={{ position: 'relative', width: '100%', display: 'flex', justifyContent: 'center' }}>
          <canvas
            ref={canvasRef}
            width={600}
            height={400}
            style={{ width: '100%', maxHeight: '380px', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.15)', background: '#0f172a' }}
          />
        </div>
      )}
    </div>
  );
};
