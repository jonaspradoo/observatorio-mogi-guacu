import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="container header-inner">
        <Link className="brand" href="/" aria-label="Observatório Mogi Guaçu — página inicial">
          <span className="brand-mark" aria-hidden="true">O.</span>
          <span className="brand-name">Observatório <strong>Mogi Guaçu</strong></span>
        </Link>
        <nav className="main-nav" aria-label="Navegação principal">
          <Link href="/executivo">Prefeito</Link>
          <Link href="/#vereadores">Vereadores</Link>
          <Link href="/metodologia">Como funciona</Link>
        </nav>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="container footer-inner">
        <p>Observatório Mogi Guaçu · iniciativa independente</p>
        <Link href="/metodologia">Fontes e metodologia</Link>
      </div>
    </footer>
  );
}
