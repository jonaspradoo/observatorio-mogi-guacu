import AcessoFiscalizacao from "@/components/acesso-fiscalizacao";
import {SiteHeader,SiteFooter} from "@/components/site-shell";
import ContadorSubsidios from "@/components/contador-subsidios";
import {VereadoresMirim,AtividadeMirim} from "@/components/mogi-mirim";
import ExecutivoMirim from "@/components/executivo-mirim";
import {DespesasMirim,ComprasMirim} from "@/components/financas-mirim";
import {fontesMirim as f} from "@/lib/mogi-mirim";
export const metadata={title:"Observatório Mogi Mirim | Transparência municipal"};
export default function MogiMirim(){
 return <><SiteHeader cidade="mirim"/><main id="conteudo" className="citizen-home">
 <section className="citizen-hero"><div className="container citizen-hero-inner"><div className="citizen-kicker"><span className="citizen-live-dot"/><span>Seu radar da política municipal</span><span className="citizen-city">Mogi Mirim · SP</span></div><h1>A política da sua cidade.<span> Sem enrolação.</span></h1><p>O que a Prefeitura gasta, quem decide e o que a Câmara faz. Tudo explicado para quem vive aqui.</p><a className="citizen-hero-link" href="#vereadores">Ver os 17 vereadores ↘</a> <a className="citizen-hero-link" href="#licitacoes">Acompanhar licitações ↗</a> <a className="citizen-hero-link" href="#executivo">Prefeito e equipe ↗</a></div></section>
 <div className="citizen-counter-wrap"><ContadorSubsidios cidade="mirim"/></div>
 <AcessoFiscalizacao cidade="mirim"/>
 <VereadoresMirim/>
 <AtividadeMirim/>
 <ExecutivoMirim/>
 <DespesasMirim/>
 <ComprasMirim/>
 <section id="fontes" className="container mirim-section"><h2>Fontes e metodologia</h2><p>Dados independentes de Mogi Guaçu. Código IBGE 3530805. A lista de vereadores e os subsídios têm origem nos registros oficiais consultados em 24/12/2026.</p><div className="mirim-grid">{[["Prefeitura",f.prefeitura],["Câmara · lista oficial",f.camara],["Sistema legislativo",f.legislativo],["TCE-SP · despesas",f.tce],["PNCP · contratações",f.pncp],["Folha de pagamento",f.folha],["Votos eleitorais · posse",f.posse]].map(([nome,url])=><a className="mg-card" key={nome} href={url}>{nome} ↗</a>)}</div><p>As fontes TCE-SP e PNCP têm coleta própria. O histórico do SISCAM identifica matérias, autoria, presença e resultados das sessões consultadas. Votos pessoais são exibidos apenas quando constam nominalmente na fonte. A equipe do Executivo segue o diretório municipal consultado em 25/12/2026. A folha efetivamente paga depende de validação adicional. Informações pendentes não aparecem como zero.</p></section>
 </main><SiteFooter cidade="mirim"/></>
}
