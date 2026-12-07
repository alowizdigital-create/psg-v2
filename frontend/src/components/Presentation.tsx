import { ArrowRight, Check } from "lucide-react";
import Link from "next/link";

import type { Section } from "@/lib/types";

import { BadgeRotatif } from "./BlocOuverture";
import { Reveal } from "./Motion";

/** Présentation : deux photos qui se chevauchent avec un badge tournant, texte, liste cochée, bouton. */
export default function Presentation({ s }: { s: Section }) {
  const photos = s.elements.filter((e) => e.image).slice(0, 2);
  const points = s.elements.filter((e) => !e.image && e.titre);
  const externe = s.bouton_lien.startsWith("http");
  return (
    <section className="section presentation">
      <div className="container presentation-grille">
        <Reveal className="presentation-photos" y={50}>
          {photos[0] && <img src={photos[0].image!} alt={photos[0].titre} className="p1" loading="lazy" />}
          {photos[1] && <img src={photos[1].image!} alt={photos[1].titre} className="p2" loading="lazy" />}
          {s.titre_encadre && <div className="presentation-badge"><BadgeRotatif texte={`${s.titre_encadre} `} /></div>}
        </Reveal>
        <Reveal delay={0.15} className="presentation-texte">
          {s.sur_titre && <span className="eyebrow">{s.sur_titre}</span>}
          {s.titre && <h2>{s.titre}</h2>}
          {s.texte.map((t, i) => <p key={i}>{t}</p>)}
          {points.length > 0 && (
            <ul className="presentation-liste">
              {points.map((p) => <li key={p.id}><span><Check size={14} strokeWidth={3} /></span>{p.titre}</li>)}
            </ul>
          )}
          {s.bouton_label && s.bouton_lien && (
            <Link href={s.bouton_lien} className="btn btn-primary" {...(externe ? { target: "_blank", rel: "noopener" } : {})}>
              {s.bouton_label} <ArrowRight size={18} />
            </Link>
          )}
        </Reveal>
      </div>
    </section>
  );
}
