"use client";

import { motion, useReducedMotion } from "motion/react";

/**
 * Phrase d'ouverture en majuscules grasses, mot par mot : chaque mot monte et se dévoile à la
 * suite ; le dernier mot (ex. DIGITALES) est mis en valeur en orange et brille doucement.
 */
export default function PhraseAnimee({ texte }: { texte: string }) {
  const reduit = useReducedMotion();
  const mots = texte.trim().split(/\s+/);
  return (
    <p className="phrase-animee" aria-label={texte}>
      {mots.map((mot, i) => {
        const dernier = i === mots.length - 1;
        return (
          <span key={i}>
          <span className="pa-mot" aria-hidden="true">
            <motion.span
              className={dernier ? "pa-accent" : undefined}
              initial={reduit ? false : { y: "110%", opacity: 0, filter: "blur(8px)" }}
              animate={{ y: 0, opacity: 1, filter: "blur(0px)" }}
              transition={{ duration: 0.7, delay: 0.25 + i * 0.09, ease: [0.22, 1, 0.36, 1] }}
            >
              {mot}
            </motion.span>
          </span>
          {!dernier && " "}
          </span>
        );
      })}
    </p>
  );
}
