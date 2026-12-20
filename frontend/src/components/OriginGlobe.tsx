import { useEffect, useRef, useState } from "react";

import type { CountryOriginPrediction } from "../types/lookup";
import { LAND_DOTS, projectPoint } from "../utils/globeGeometry";

const MIN_ZOOM = 1;
const MAX_ZOOM = 3.2;

interface OriginGlobeProps {
  origins: CountryOriginPrediction[];
  activeOrigin: CountryOriginPrediction | null;
}

export function OriginGlobe({ origins, activeOrigin }: OriginGlobeProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [zoomDisplay, setZoomDisplay] = useState(1);

  const stateRef = useRef({
    lon: 19.5,
    lat: 38,
    targetLon: 19.5,
    targetLat: 38,
    zoom: 1,
    targetZoom: 1,
    size: 278,
    dragging: false,
    pinchDistance: null as number | null,
    lastX: 0,
    lastY: 0,
    markers: origins,
    activeCode: activeOrigin?.code ?? null,
  });

  useEffect(() => {
    const state = stateRef.current;
    state.markers = origins;
    state.activeCode = activeOrigin?.code ?? null;
    if (activeOrigin) {
      state.targetLat = Math.max(-60, Math.min(60, activeOrigin.lat));
      state.targetLon = state.lon + (((activeOrigin.lon - state.lon + 540) % 360) - 180);
    }
  }, [origins, activeOrigin]);

  function applyZoom(nextZoom: number) {
    const clamped = Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, nextZoom));
    stateRef.current.targetZoom = clamped;
    setZoomDisplay(clamped);
  }

  useEffect(() => {
    applyZoom(1);
  }, [origins]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const context = canvas.getContext("2d");
    if (!context) return;

    const state = stateRef.current;
    let frameId = 0;

    function syncResolution() {
      if (!canvas || !context) return;
      const rect = canvas.getBoundingClientRect();
      const cssSize = Math.max(220, Math.round(rect.width || 278));
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      state.size = cssSize;
      if (canvas.width !== cssSize * dpr || canvas.height !== cssSize * dpr) {
        canvas.width = cssSize * dpr;
        canvas.height = cssSize * dpr;
      }
      context.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function drawGlobe() {
      if (!context) return;
      const width = state.size;
      const height = state.size;
      const centerX = width / 2;
      const centerY = height / 2;
      const radius = width * 0.43 * state.zoom;

      const styles = getComputedStyle(document.documentElement);
      const bg = styles.getPropertyValue("--bg").trim();
      const surface = styles.getPropertyValue("--surface").trim();
      const hairline = styles.getPropertyValue("--hairline").trim();
      const hairlineStrong = styles.getPropertyValue("--hairline-strong").trim();
      const muted = styles.getPropertyValue("--muted").trim();
      const ink = styles.getPropertyValue("--ink").trim();
      const accent = styles.getPropertyValue("--accent").trim();
      const chart2 = styles.getPropertyValue("--chart-2").trim();

      context.clearRect(0, 0, width, height);

      context.beginPath();
      context.arc(centerX, centerY, radius, 0, Math.PI * 2);
      context.fillStyle = bg;
      context.fill();
      context.strokeStyle = hairlineStrong;
      context.lineWidth = 1;
      context.stroke();

      const centerLatRad = (state.lat * Math.PI) / 180;
      const centerLonRad = (state.lon * Math.PI) / 180;

      context.strokeStyle = hairline;
      context.lineWidth = 0.75;
      for (let lat = -60; lat <= 60; lat += 30) {
        const latRad = (lat * Math.PI) / 180;
        const cosLat = Math.cos(latRad);
        const sinLat = Math.sin(latRad);
        context.beginPath();
        let drawing = false;
        for (let lon = -180; lon <= 180; lon += 4) {
          const projected = projectPoint(
            cosLat,
            sinLat,
            (lon * Math.PI) / 180,
            centerLatRad,
            centerLonRad,
          );
          if (projected.z > 0) {
            if (!drawing) {
              context.moveTo(centerX + projected.x * radius, centerY - projected.y * radius);
              drawing = true;
            } else {
              context.lineTo(centerX + projected.x * radius, centerY - projected.y * radius);
            }
          } else {
            drawing = false;
          }
        }
        context.stroke();
      }

      for (let lon = -180; lon < 180; lon += 30) {
        const lonRad = (lon * Math.PI) / 180;
        context.beginPath();
        let drawing = false;
        for (let lat = -88; lat <= 88; lat += 4) {
          const latRad = (lat * Math.PI) / 180;
          const projected = projectPoint(
            Math.cos(latRad),
            Math.sin(latRad),
            lonRad,
            centerLatRad,
            centerLonRad,
          );
          if (projected.z > 0) {
            if (!drawing) {
              context.moveTo(centerX + projected.x * radius, centerY - projected.y * radius);
              drawing = true;
            } else {
              context.lineTo(centerX + projected.x * radius, centerY - projected.y * radius);
            }
          } else {
            drawing = false;
          }
        }
        context.stroke();
      }

      context.fillStyle = muted;
      for (const dot of LAND_DOTS) {
        const projected = projectPoint(dot[0], dot[1], dot[2], centerLatRad, centerLonRad);
        if (projected.z <= 0) continue;
        context.globalAlpha = 0.2 + 0.56 * projected.z;
        const dotRadius = (0.65 + 0.4 * projected.z) * Math.sqrt(state.zoom);
        context.beginPath();
        context.arc(
          centerX + projected.x * radius,
          centerY - projected.y * radius,
          dotRadius,
          0,
          Math.PI * 2,
        );
        context.fill();
      }
      context.globalAlpha = 1;

      const visibleMarkers = state.markers.flatMap((marker) => {
        const latRad = (marker.lat * Math.PI) / 180;
        const projected = projectPoint(
          Math.cos(latRad),
          Math.sin(latRad),
          (marker.lon * Math.PI) / 180,
          centerLatRad,
          centerLonRad,
        );
        if (projected.z <= 0.02) return [];
        return [{ marker, px: centerX + projected.x * radius, py: centerY - projected.y * radius }];
      });

      if (visibleMarkers.length > 1) {
        const primary = visibleMarkers[0];
        for (const secondary of visibleMarkers.slice(1)) {
          context.beginPath();
          context.moveTo(primary.px, primary.py);
          context.lineTo(secondary.px, secondary.py);
          context.strokeStyle = accent;
          context.globalAlpha = 0.3;
          context.setLineDash([2.5, 3]);
          context.lineWidth = 1;
          context.stroke();
          context.setLineDash([]);
          context.globalAlpha = 1;
        }
      }

      for (const { marker, px, py } of visibleMarkers) {
        const isActive = marker.code === state.activeCode;
        const pinRadius = isActive ? 4.5 : Math.max(3, 2.5 + marker.probability * 0.025);

        if (isActive) {
          context.beginPath();
          context.arc(px, py, pinRadius + 6, 0, Math.PI * 2);
          context.strokeStyle = accent;
          context.globalAlpha = 0.35;
          context.lineWidth = 1.25;
          context.stroke();
          context.globalAlpha = 1;
        }

        context.beginPath();
        context.arc(px, py, pinRadius, 0, Math.PI * 2);
        context.fillStyle = isActive ? accent : chart2;
        context.fill();
        context.strokeStyle = surface;
        context.lineWidth = 1.5;
        context.stroke();
      }

      const activePin = visibleMarkers.find(({ marker }) => marker.code === state.activeCode);
      if (!activePin) return;

      const { marker, px, py } = activePin;
      context.font = '500 12px "Inter", sans-serif';
      const labelWidth = context.measureText(marker.name).width + 20;
      const boxX = Math.max(4, Math.min(width - labelWidth - 4, px - labelWidth / 2));
      const boxY = py > 48 ? py - 46 : py + 18;
      context.fillStyle = surface;
      context.strokeStyle = accent;
      context.lineWidth = 1;
      context.beginPath();
      context.roundRect(boxX, boxY, labelWidth, 26, 4);
      context.fill();
      context.stroke();
      context.fillStyle = ink;
      context.fillText(marker.name, boxX + 10, boxY + 17);
    }

    function startDrag(x: number, y: number) {
      state.dragging = true;
      state.lastX = x;
      state.lastY = y;
    }

    function moveDrag(x: number, y: number) {
      if (!state.dragging) return;
      const speed = 1 / state.zoom;
      state.lon -= (x - state.lastX) * 0.45 * speed;
      state.lat = Math.max(-75, Math.min(75, state.lat + (y - state.lastY) * 0.35 * speed));
      state.lastX = x;
      state.lastY = y;
      state.targetLon = state.lon;
      state.targetLat = state.lat;
    }

    function endDrag() {
      state.dragging = false;
      state.pinchDistance = null;
    }

    function touchDistance(first: Touch, second: Touch): number {
      return Math.hypot(first.clientX - second.clientX, first.clientY - second.clientY);
    }

    const handleMouseDown = (event: MouseEvent) => startDrag(event.clientX, event.clientY);
    const handleMouseMove = (event: MouseEvent) => moveDrag(event.clientX, event.clientY);
    const handleDoubleClick = () => {
      if (state.targetZoom >= 2.6) applyZoom(1);
      else applyZoom(state.targetZoom * 1.5);
    };
    const handleWheel = (event: WheelEvent) => {
      if (!event.ctrlKey && !event.metaKey) return;
      event.preventDefault();
      const factor = event.deltaY < 0 ? 1.12 : 1 / 1.12;
      applyZoom(state.targetZoom * factor);
    };
    const handleTouchStart = (event: TouchEvent) => {
      if (event.touches.length === 2) {
        state.dragging = false;
        state.pinchDistance = touchDistance(event.touches[0], event.touches[1]);
      } else if (event.touches.length === 1) {
        startDrag(event.touches[0].clientX, event.touches[0].clientY);
      }
    };
    const handleTouchMove = (event: TouchEvent) => {
      if (event.touches.length === 2 && state.pinchDistance) {
        event.preventDefault();
        const nextDistance = touchDistance(event.touches[0], event.touches[1]);
        applyZoom(state.targetZoom * (nextDistance / state.pinchDistance));
        state.pinchDistance = nextDistance;
      } else if (state.dragging && event.touches.length === 1) {
        moveDrag(event.touches[0].clientX, event.touches[0].clientY);
      }
    };

    syncResolution();
    window.addEventListener("resize", syncResolution);
    canvas.addEventListener("mousedown", handleMouseDown);
    window.addEventListener("mousemove", handleMouseMove);
    window.addEventListener("mouseup", endDrag);
    canvas.addEventListener("dblclick", handleDoubleClick);
    canvas.addEventListener("wheel", handleWheel, { passive: false });
    canvas.addEventListener("touchstart", handleTouchStart, { passive: true });
    canvas.addEventListener("touchmove", handleTouchMove, { passive: false });
    window.addEventListener("touchend", endDrag);

    function animate() {
      if (!state.dragging) {
        state.lon += (state.targetLon - state.lon) * 0.09;
        state.lat += (state.targetLat - state.lat) * 0.09;
      }
      state.zoom += (state.targetZoom - state.zoom) * 0.14;
      if (canvas && canvas.getClientRects().length > 0) {
        drawGlobe();
      }
      frameId = window.requestAnimationFrame(animate);
    }

    frameId = window.requestAnimationFrame(animate);

    return () => {
      window.cancelAnimationFrame(frameId);
      window.removeEventListener("resize", syncResolution);
      canvas.removeEventListener("mousedown", handleMouseDown);
      window.removeEventListener("mousemove", handleMouseMove);
      window.removeEventListener("mouseup", endDrag);
      canvas.removeEventListener("dblclick", handleDoubleClick);
      canvas.removeEventListener("wheel", handleWheel);
      canvas.removeEventListener("touchstart", handleTouchStart);
      canvas.removeEventListener("touchmove", handleTouchMove);
      window.removeEventListener("touchend", endDrag);
    };
  }, []);

  return (
    <div className="globe-stage" title="Drag to rotate globe">
      <canvas ref={canvasRef} className="globe-canvas" aria-hidden="true" />
      <div className="zoom-controls" role="group" aria-label="Globe zoom controls">
        <button
          className="iconbtn zoom-btn zoom-step"
          type="button"
          onClick={() => applyZoom(stateRef.current.targetZoom * 1.35)}
          disabled={zoomDisplay >= MAX_ZOOM - 0.01}
          aria-label="Zoom in"
        >
          +
        </button>
        <button
          className="iconbtn zoom-btn"
          type="button"
          onClick={() => applyZoom(1)}
          aria-label="Reset zoom"
          title="Reset zoom"
        >
          {zoomDisplay.toFixed(1)}×
        </button>
        <button
          className="iconbtn zoom-btn zoom-step"
          type="button"
          onClick={() => applyZoom(stateRef.current.targetZoom / 1.35)}
          disabled={zoomDisplay <= MIN_ZOOM + 0.01}
          aria-label="Zoom out"
        >
          −
        </button>
      </div>
    </div>
  );
}
