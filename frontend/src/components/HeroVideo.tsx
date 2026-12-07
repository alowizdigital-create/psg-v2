"use client";

import { ChevronDown, Volume2, VolumeX } from "lucide-react";
import { useEffect, useRef, useState } from "react";

const GESTES = ["pointerdown", "keydown", "touchstart"] as const;

/**
 * Ouverture en vidéo plein écran, sans texte, lue automatiquement avec le son.
 *
 * Les navigateurs n'autorisent le son automatique que si le visiteur a déjà interagi avec le site
 * (par exemple en cliquant sur le menu pour arriver ici). Sinon la vidéo démarre en sourdine et le
 * son s'active dès le premier clic, toucher ou touche du clavier, n'importe où sur la page. La
 * vidéo se met en pause quand on la fait défiler hors de l'écran, pour ne pas gêner la lecture.
 */
export default function HeroVideo({ src, affiche, titre }: { src: string; affiche?: string | null; titre: string }) {
  const ref = useRef<HTMLVideoElement>(null);
  const section = useRef<HTMLElement>(null);
  const [muet, setMuet] = useState(true);
  const choixVisiteur = useRef(false); // le visiteur a utilisé le bouton : on ne touche plus au son

  useEffect(() => {
    const v = ref.current;
    if (!v) return;

    const activerAuGeste = () => {
      if (!choixVisiteur.current && v.muted) {
        v.muted = false;
        v.play().then(() => setMuet(false)).catch(() => { v.muted = true; });
      }
      GESTES.forEach((g) => window.removeEventListener(g, activerAuGeste));
    };

    // 1. Essai avec le son.
    v.muted = false;
    v.play()
      .then(() => setMuet(false))
      .catch(() => {
        // 2. Refusé par le navigateur : lecture en sourdine, son au premier geste du visiteur.
        v.muted = true;
        setMuet(true);
        v.play().catch(() => {});
        GESTES.forEach((g) => window.addEventListener(g, activerAuGeste, { passive: true }));
      });

    // Pause hors de l'écran, reprise au retour.
    const obs = new IntersectionObserver(([entree]) => {
      if (entree.intersectionRatio < 0.3) v.pause();
      else v.play().catch(() => {});
    }, { threshold: [0, 0.3, 1] });
    if (section.current) obs.observe(section.current);

    return () => {
      obs.disconnect();
      GESTES.forEach((g) => window.removeEventListener(g, activerAuGeste));
    };
  }, []);

  const basculerSon = (ev: React.MouseEvent) => {
    ev.stopPropagation();
    const v = ref.current;
    if (!v) return;
    choixVisiteur.current = true;
    v.muted = !v.muted;
    if (!v.muted && v.paused) v.play().catch(() => {});
    setMuet(v.muted);
  };

  return (
    <section ref={section} className="hero-video" aria-label={titre}>
      <h1 className="sr-only">{titre}</h1>
      <video ref={ref} src={src} poster={affiche ?? undefined} loop playsInline preload="auto" />
      <button type="button" className="hero-video-son" onPointerDown={(e) => { e.stopPropagation(); choixVisiteur.current = true; }}
              onClick={basculerSon} aria-label={muet ? "Activer le son" : "Couper le son"}>
        {muet ? <VolumeX size={20} /> : <Volume2 size={20} />}
        <span>{muet ? "Activer le son" : "Couper le son"}</span>
      </button>
      <a href="#contenu" className="hero-video-bas" aria-label="Voir la suite"><ChevronDown size={30} strokeWidth={1.5} /></a>
    </section>
  );
}
