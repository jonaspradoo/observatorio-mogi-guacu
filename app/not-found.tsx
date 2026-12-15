import Link from "next/link";
import { SiteFooter, SiteHeader } from "@/components/site-shell";

export default function NotFound() {
  return (
    <>
      <SiteHeader />
      <main className="container not-found-page" id="conteudo">
        <p className="eyebrow">Página não encontrada</p>
        <h1>Não encontramos esta página.</h1>
        <p>Consulte a lista de órgãos acompanhados pelo Observatório.</p>
        <Link href="/#orgaos" className="text-link">← Ver órgãos monitorados</Link>
      </main>
      <SiteFooter />
    </>
  );
}
