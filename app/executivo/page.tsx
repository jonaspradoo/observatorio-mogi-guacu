import Link from "next/link";
import { SiteFooter, SiteHeader } from "@/components/site-shell";
import pastas from "@/lib/secretarias.json";
import { formatarCentavos } from "@/lib/subsidios";

export const metadata = { title: "Quanto custa a equipe do prefeito? | Observatório Mogi Guaçu" };
const portal = "https://mogiguacu.sp.gov.br/orgao/";
const vice = "Major Marcos Luiz Tuckumantel";
const chefe = "Ruben Coimbra Novaes";
const prefeito = "Rodrigo Falsetti";
const base = 1340000, titular = 2280000, opcaoVice = 1140000;
const demais = new Set(pastas.map(p=>p.name).filter(n=>![vice, chefe, prefeito].includes(n)));
const subtotal = titular + (demais.size + 1) * base;
const reais = formatarCentavos;
const intervalo = (meses:number) => [opcaoVice,base].map(v=>reais((subtotal+v)*meses)).join(" a ");
const gabinete = [
  ["Prefeito",prefeito,reais(titular)],
  ["Vice-prefeito",vice,reais(opcaoVice)+" ou "+reais(base)],
  ["Chefe de Gabinete",chefe,reais(base)]
];

export default function Executivo(){
  return <>
    <SiteHeader/>
    <main id="conteudo" className="container executivo">
      <p className="citizen-section-kicker">Mogi Guaçu · Executivo municipal</p>
      <h1>Quanto custa a equipe do prefeito?</h1>
      <p>Retrato parcial de 23/12/2026 · {pastas.length} secretarias consultadas · {demais.size+3} pessoas na simulação</p>
      <section className="exec-total">
        <h2>Subsídios de referência por mês</h2>
        <strong>{intervalo(1)}</strong>
        <p>Em 12 meses com a mesma equipe, {intervalo(12)}.</p>
        <p>Simulação com os valores originais da Lei 5.733/2023. A folha paga, eventuais reajustes, encargos, adicionais, adjuntos e assessores ficam fora dessa conta.</p>
      </section>
      <h2>Gabinete do prefeito</h2>
      <div className="exec-grid">{gabinete.map(([cargo,nome,valor])=>
        <article key={cargo}><small>{cargo}</small><h3>{nome}</h3><b>{valor}</b></article>)}</div>
      <p>O vice também aparece em Governo. O art. 5º prevê a escolha de um dos subsídios. A opção ainda precisa ser confirmada. A chefia de Gabinete tem a mesma referência de secretário e aparece também em Finanças.</p>
      <a href={portal+"gabinete-do-prefeito/"}>Consultar gabinete ↗</a>{" · "}
      <a href="https://www.dosp.com.br/leituratexto?p=MTI2NDk1NQ%3D%3D">Lei 5.733/2023, arts. 1º a 5º ↗</a>
      <details><summary>Como a conta foi feita?</summary>
        <p>Prefeito ({reais(titular)}) + chefia ({reais(base)}) + {demais.size} outros titulares ({reais(demais.size*base)}) + uma das duas opções do vice. Consideramos uma referência por nome distinto no diretório. As páginas podem mudar em datas diferentes.</p>
        <p>A projeção usa 12 parcelas iguais, sem 13º ou férias. Os valores originais de 2025–2028 admitem revisão. A faixa representa apenas a escolha do vice e não limita o custo real.</p>
      </details>
      <h2>Assessores e adjuntos</h2>
      <p>O diretório identifica {pastas.filter(p=>p.adjunto).length} adjuntos nas páginas consultadas. O número de assessores em exercício e o custo dos dois grupos estão em apuração. Uma nomeação isolada não confirma que a pessoa segue no cargo.</p>
      <details><summary>Como conferir na folha?</summary><p>Na seção Folha de Pagamento, selecione a Prefeitura e o mês. Confira cargo, lotação e remuneração bruta. Separe assessores do gabinete dos lotados nas secretarias. Para apurar o custo completo, confira também os encargos patronais em separado.</p>
        <a href="https://gpmodmogiguacu.intertecsolucoes.com.br/GPMODMGG/f?p=109:1:::::id_entidade:1">Abrir Portal da Transparência ↗</a>
      </details>
      <h2>Quem responde por cada secretaria?</h2>
      <p>Referência mensal de {reais(base)} por titular. Clique no nome da pasta para consultar a ficha oficial.</p>
      <div className="exec-grid">{pastas.map(p=><article key={p.slug}>
        <a href={portal+p.slug+"/"}>{p.title} ↗</a>
        <h3>{p.name}</h3>
        {p.name===vice||p.name===chefe?<b>Já contado no gabinete</b>:<b>{reais(base)}</b>}
        {p.adjunto && <p>Adjunto(a) · {p.adjunto}</p>}
      </article>)}</div>
      <Link href="/orgaos/prefeitura">Ver despesas e licitações da Prefeitura →</Link>
    </main><SiteFooter/>
  </>;
}
