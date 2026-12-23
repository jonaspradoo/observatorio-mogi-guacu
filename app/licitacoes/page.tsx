import { SiteHeader, SiteFooter } from "@/components/site-shell";
import Compras from "@/components/compras";

export const metadata = { title: "Licitações e compras públicas | Observatório Mogi Guaçu" };

export default function Licitacoes() {
  return <>
    <SiteHeader />
    <main id="conteudo"><Compras /></main>
    <SiteFooter />
  </>;
}
