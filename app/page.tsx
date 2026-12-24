import Mandatos from "@/components/mandatos";
import Link from "next/link";
import { orgaos } from "@/lib/orgaos";
import { SiteFooter, SiteHeader } from "@/components/site-shell";
import ContadorSubsidios from "@/components/contador-subsidios";

const chamadas: Record<string, { pergunta: string; acao: string }> = {
  prefeitura: {
    pergunta: "Para onde vai o dinheiro da Prefeitura?",
    acao: "Ver gastos e contratações",
  },
  "hospital-municipal": {
    pergunta: "O que o Hospital está comprando?",
    acao: "Acompanhar o Hospital",
  },
  "camara-municipal": {
    pergunta: "O que acontece na Câmara?",
    acao: "Ver pautas e projetos",
  },
};

export default function Home() {
  return (
    <>
      <SiteHeader />
      <main id="conteudo" className="citizen-home">
        <section className="citizen-hero" aria-labelledby="titulo-principal">
          <div className="container citizen-hero-inner">
            <div className="citizen-kicker">
              <span className="citizen-live-dot" aria-hidden="true" />
              <span>Seu radar da política municipal</span>
              <span className="citizen-city">Mogi Guaçu · SP</span>
            </div>
            <h1 id="titulo-principal">
              A política da sua cidade.
              <span> Sem enrolação.</span>
            </h1>
            <p>
              O que a Prefeitura gasta, o que o Hospital contrata e o que a Câmara faz.
              Tudo explicado para quem vive aqui.
            </p>
            <a className="citizen-hero-link" href="#vereadores">
              Ver os 13 vereadores <span aria-hidden="true">↘</span>
            </a>
            <Link className="citizen-hero-link" href="/licitacoes">Acompanhar licitações ↗</Link>
          </div>
        </section>

        <div className="citizen-counter-wrap">
          <ContadorSubsidios />
        </div>

        <div className="container"><Link className="exec-link" href="/executivo"><span>Quanto custa a equipe do prefeito?</span><span>Gabinete e secretarias ↗</span></Link></div>
        <Mandatos />
        <section className="citizen-entry" id="comece" aria-labelledby="inicio-exploracao">
          <div className="container">
            <p className="citizen-section-kicker">Outras consultas</p>
            <div className="citizen-section-heading">
              <h2 id="inicio-exploracao">Explore os órgãos municipais</h2>

            </div>
            <div className="citizen-agency-grid" id="orgaos">
              {orgaos.map((orgao, index) => {
                const chamada = chamadas[orgao.slug];
                return (
                  <Link className="citizen-agency-card" href={`/orgaos/${orgao.slug}`} key={orgao.slug}>
                    <span className="citizen-agency-art">
                      <img
                        src={orgao.ilustracao}
                        width="480"
                        height="270"
                        loading={index === 0 ? "eager" : "lazy"}
                        alt=""
                      />
                    </span>
                    <span className="citizen-agency-body">
                      <span className="citizen-agency-label">{orgao.nome}</span>
                      <span className="citizen-agency-question">{chamada.pergunta}</span>
                      <span className="citizen-agency-link">
                        {chamada.acao} <span aria-hidden="true">↗</span>
                      </span>
                    </span>
                  </Link>
                );
              })}
            </div>
          </div>
        </section>

        <section className="citizen-why" aria-labelledby="por-que">
          <div className="container citizen-why-inner">
            <div>
              <p className="citizen-section-kicker">Por que isso importa?</p>
              <h2 id="por-que">A fiscalização começa na nossa rua.</h2>
            </div>
            <div>
              <p>
                Decisões municipais afetam o atendimento de saúde, as obras, os serviços
                e o dinheiro público. O Observatório aproxima você dos documentos e
                explica o que eles mostram — e o que ainda não podemos concluir.
              </p>
              <Link className="citizen-about-link" href="/metodologia">
                Veja como investigamos os dados <span aria-hidden="true">↗</span>
              </Link>
            </div>
          </div>
        </section>
      </main>
      <SiteFooter />
    </>
  );
}
