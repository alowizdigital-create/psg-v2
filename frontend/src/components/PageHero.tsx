import Link from "next/link";
import type { ReactNode } from "react";

import Icon from "./Icon";
import PhraseAnimee from "./PhraseAnimee";
import VideoFond from "./VideoFond";
import { Parallax, Reveal, SplitTitle } from "./Motion";

export default function PageHero({ surTitre, titre, texte, image, video, affiche, phrase, phrase2, alignement, icone, fil, children }: {
  surTitre?: string; titre: string; texte?: string; image?: string | null; video?: string | null;
  affiche?: string | null; phrase?: string; phrase2?: string; alignement?: string; icone?: string;
  fil?: { href: string; label: string }[]; children?: ReactNode;
}) {
  // Vidéo + phrase : seulement une courte phrase bien centrée sur la vidéo.
  if (video && phrase) {
    return (
      <section className={`page-hero page-hero-video page-hero-phrase grain ${alignement === "haut-gauche" ? "phrase-haut-gauche" : ""}`}>
        <VideoFond src={video} affiche={affiche} className="bg-video" />
        <h1 className="sr-only">{titre}</h1>
        <div className="container">
          {alignement === "haut-gauche" ? (
            <PhraseAnimee texte={[phrase, phrase2].filter(Boolean).join(" ")} />
          ) : (
          <Reveal y={24}>
            <p className="page-hero-phrase-texte">
              <span>{phrase}</span>
              {phrase2 && <span className="ligne2">{phrase2}</span>}
            </p>
          </Reveal>
          )}
        </div>
      </section>
    );
  }

  return (
    <section className={`page-hero grain ${video ? "page-hero-video" : ""}`}>
      {video ? <VideoFond src={video} affiche={affiche} className="bg-video" />
        : image && <Parallax src={image} className="bg" />}
      <div className="orb" style={{ width: 380, height: 380, background: "rgba(245,184,0,.16)", right: "-6%", top: "-10%" }} />
      <div className="container">
        {fil && (
          <Reveal y={10}>
            <nav className="breadcrumb" aria-label="Fil d'Ariane">
              <Link href="/">Accueil</Link>
              {fil.map((f) => (
                <span key={f.href}>/ <Link href={f.href}>{f.label}</Link></span>
              ))}
            </nav>
          </Reveal>
        )}
        {surTitre && <Reveal y={10}><span className="eyebrow">{surTitre}</span></Reveal>}
        {icone ? (
          <Reveal y={20}><h1><span className="ico"><Icon name={icone} size={30} /></span>{titre}</h1></Reveal>
        ) : (
          <SplitTitle text={titre} delay={0.05} />
        )}
        {texte && <Reveal delay={0.25}><p>{texte}</p></Reveal>}
        {children}
      </div>
    </section>
  );
}
