"use client";

import { ArrowRight, Check, GraduationCap, Sparkles } from "lucide-react";
import { motion, useReducedMotion } from "motion/react";
import Link from "next/link";

const EASE = [0.22, 1, 0.36, 1] as const;

/**
 * Ouverture « formation » (modèle école en ligne) : texte à gauche (sur-titre, grand titre en deux
 * lignes, points forts cochés, boutons) ; à droite la photo détourée devant un grand anneau, avec des
 * motifs et deux cartes de chiffres qui flottent.
 */
export default function HeroFormation({ surTitre, titre, sousTitre, texte, image, points, chiffres, cta }: {
  surTitre: string; titre: string; sousTitre: string; texte: string; image: string | null;
  points: string[]; chiffres: { valeur: string; libelle: string }[]; cta: { href: string; label: string };
}) {
  const reduit = useReducedMotion();
  const entree = (delai: number, y = 24) => (reduit ? {} : {
    initial: { opacity: 0, y }, animate: { opacity: 1, y: 0 }, transition: { duration: 0.8, delay: delai, ease: EASE },
  });
  const flotte = (amplitude: number, duree: number) => (reduit ? {} : {
    animate: { y: [0, -amplitude, 0] }, transition: { duration: duree, repeat: Infinity, ease: "easeInOut" as const },
  });

  return (
    <section className="hero-formation">
      <span className="hf-motif hf-ondes" aria-hidden="true" />
      <span className="hf-motif hf-points" aria-hidden="true" />
      <span className="hf-motif hf-tache" aria-hidden="true" />
      <div className="container hf-grille">
        <div className="hf-texte">
          <motion.span className="hf-eyebrow" {...entree(0.05, 10)}><i />{surTitre}</motion.span>
          <motion.h1 {...entree(0.15)}>
            <span className="hf-titre">{titre}</span>
            {sousTitre && <span className="hf-sous-titre">{sousTitre}</span>}
          </motion.h1>
          {texte && <motion.p className="hf-intro" {...entree(0.25)}>{texte}</motion.p>}
          {points.length > 0 && (
            <motion.ul className="hf-points-forts" {...entree(0.35)}>
              {points.map((p) => <li key={p}><span><Check size={13} strokeWidth={3} /></span>{p}</li>)}
            </motion.ul>
          )}
          <motion.div className="hf-boutons" {...entree(0.45)}>
            <Link href={cta.href} className="btn btn-primary">{cta.label} <ArrowRight size={18} /></Link>
            <a href="#contenu" className="btn btn-dark">Nos formations <ArrowRight size={18} /></a>
          </motion.div>
        </div>

        <div className="hf-visuel">
          <motion.span className="hf-anneau" aria-hidden="true"
                       initial={reduit ? false : { scale: 0.6, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}
                       transition={{ duration: 1, ease: EASE }} />
          {image && (
            <motion.img src={image} alt="" className="hf-photo"
                        initial={reduit ? false : { opacity: 0, y: 60 }} animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 1, delay: 0.2, ease: EASE }} />
          )}
          {chiffres.map((c, i) => (
            <motion.div key={c.libelle} className={`hf-carte ${i === 0 ? "gauche" : "droite"}`}
                        initial={reduit ? false : { opacity: 0, scale: 0.7 }} animate={{ opacity: 1, scale: 1 }}
                        transition={{ duration: 0.6, delay: 0.7 + i * 0.2, ease: EASE }}>
              <motion.div className="hf-carte-corps" {...flotte(10, 4 + i)}>
                <span className="hf-carte-ico">{i === 0 ? <GraduationCap size={20} /> : <Sparkles size={20} />}</span>
                <span><strong>{c.valeur}</strong><small>{c.libelle}</small></span>
              </motion.div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
