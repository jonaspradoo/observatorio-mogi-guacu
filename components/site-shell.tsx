import Link from "next/link";

export function SiteHeader({cidade="guacu"}:{cidade?:"guacu"|"mirim"}) {
  const mirim=cidade==="mirim", base=mirim?"/mogi-mirim":"/";
  return (
    <header className="site-header">
      <div className="container header-inner">
        <Link className="brand" href={base} aria-label="Observatório — página inicial">
          <span className="brand-mark" aria-hidden="true">O.</span>
          <span className="brand-name">Observatório <strong>{mirim?"Mogi Mirim":"Mogi Guaçu"}</strong></span>
        </Link>
        <nav className="main-nav" aria-label="Navegação principal">
          <Link href={base+"#vereadores"}>Vereadores</Link>
          <Link href={"/propostas?cidade="+cidade}>Propostas</Link>
          <Link href={"/fiscalizacao?cidade="+cidade}>Fiscalização</Link>
          {mirim&&<Link href={base+"#executivo"}>Prefeito</Link>}
          <Link href={mirim?base+"#fontes":"/metodologia"}>Como funciona</Link>
        </nav>
      </div>
      <div className="container city-switch" aria-label="Município">
        <Link className={!mirim?"city-active":""} aria-current={!mirim?"page":undefined} href="/">Mogi Guaçu</Link>
        <Link className={mirim?"city-active":""} aria-current={mirim?"page":undefined} href="/mogi-mirim">Mogi Mirim</Link>
      </div>
    </header>
  );
}

export function SiteFooter({cidade="guacu"}:{cidade?:"guacu"|"mirim"}) {
  return (
    <footer className="site-footer"><div className="container footer-inner">
      <p>Observatório {cidade==="mirim"?"Mogi Mirim":"Mogi Guaçu"} · iniciativa independente</p>
      <Link href={cidade==="mirim"?"/mogi-mirim#fontes":"/metodologia"}>Fontes e metodologia</Link>
    </div></footer>
  );
}
