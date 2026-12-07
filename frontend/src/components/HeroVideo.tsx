"use client";

import { ChevronDown, Volume2, VolumeX } from "lucide-react";
import { useEffect, useRef, useState } from "react";

/**
 * Ouverture en vidéo plein écran, sans texte : lecture automatique en boucle. Les navigateurs
 * n'acceptent la lecture automatique qu'en sourdine ; un bouton permet d'activer le son.
 */
export default function HeroVideo({ src, affiche, titre }: { src: string; affiche?: string | null; titre: string }) {
  const ref = useRef<HTMLVideoElement>(null);
  const [muet, setMuet] = useState(true);

  useEffect(() => {
    const v = ref.current;
    if (!v) return;
    v.muted = true;
    v.play().catch(() => {});
  }, []);

  const basculerSon = () => {
    const v = ref.current;
    if (!v) return;
    v.muted = !v.muted;
    if (!v.muted && v.paused) v.play().catch(() => {});
    setMuet(v.muted);
  };

  return (
    <section className="hero-video" aria-label={titre}>
      <h1 className="sr-only">{titre}</h1>
      <video ref={ref} src={src} poster={affiche ?? undefined} autoPlay muted loop playsInline preload="auto" />
      <button type="button" className="hero-video-son" onClick={basculerSon}
              aria-label={muet ? "Activer le son" : "Couper le son"}>
        {muet ? <VolumeX size={20} /> : <Volume2 size={20} />}
        <span>{muet ? "Activer le son" : "Couper le son"}</span>
      </button>
      <a href="#contenu" className="hero-video-bas" aria-label="Voir la suite"><ChevronDown size={30} strokeWidth={1.5} /></a>
    </section>
  );
}
