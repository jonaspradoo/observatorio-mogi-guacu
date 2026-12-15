import type { Metadata } from "next";
import Link from "next/link";
import { SiteFooter, SiteHeader } from "@/components/site-shell";

export const metadata: Metadata = {
  title: "Sobre e metodologia | Observatório Mogi Guaçu",
  description: "Como o Observatório Mogi Guaçu organiza informações públicas e verifica suas fontes.",
};

export default function Metodologia() {
  return (
    <>
      <SiteHeader />
      <main className="container methodology-page" id="conteudo">
        <nav className="breadcrumbs" aria-label="Você está aqui">
          <Link href="/">Início</Link><span aria-hidden="true">/</span><span aria-current="page">Sobre o projeto</span>
        </nav>
        <p className="eyebrow">Projeto independente</p>
        <h1>Informação pública, com contexto.</h1>
        <p className="lead">O Observatório Mogi Guaçu organiza registros de interesse coletivo para facilitar a consulta dos cidadãos.</p>
        <div className="methodology-items">
          <section>
            <h2>De onde vêm os dados?</h2>
            <p>De fontes oficiais como o Tribunal de Contas do Estado de São Paulo, a Câmara Municipal e o Portal Nacional de Contratações Públicas. Cada fonte tem limites de atualização e cobertura.</p>
          </section>
          <section>
            <h2>O que os números significam?</h2>
            <p>Empenhos, liquidações e pagamentos são etapas diferentes da despesa pública. Não somamos essas etapas como se fossem pagamentos independentes.</p>
          </section>
          <section>
            <h2>Como são publicadas análises?</h2>
            <p>Registros coletados são organizados e submetidos à revisão editorial. Nenhuma suspeita é tratada como irregularidade comprovada sem documentação verificável.</p>
          </section>
          <section>
            <h2>Quem mantém o Observatório?</h2>
            <p>Uma iniciativa independente, sem vínculo institucional com a Prefeitura, a Câmara ou outros órgãos públicos.</p>
          </section>
        </div>
        <div className="back-row"><Link className="text-link" href="/#orgaos">← Ver órgãos monitorados</Link></div>
      </main>
      <SiteFooter />
    </>
  );
}
