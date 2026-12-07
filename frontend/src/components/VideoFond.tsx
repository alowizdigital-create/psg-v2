"use client";

import { useReducedMotion } from "motion/react";
import { useEffect, useRef } from "react";

/** Vidéo de fond : lue en boucle et en sourdine ; image d'attente seule si l'animation est réduite. */
export default function VideoFond({ src, affiche, className }: { src: string; affiche?: string | null; className?: string }) {
  const ref = useRef<HTMLVideoElement>(null);
  const reduit = useReducedMotion();

  useEffect(() => {
    const v = ref.current;
    if (!v || reduit) return;
    v.muted = true; // indispensable pour la lecture automatique sur mobile
    v.play().catch(() => {});
  }, [reduit]);

  if (reduit) return affiche ? <img src={affiche} alt="" className={className} /> : null;
  return (
    <video ref={ref} className={className} src={src} poster={affiche ?? undefined}
           autoPlay muted loop playsInline preload="auto" aria-hidden="true" />
  );
}
