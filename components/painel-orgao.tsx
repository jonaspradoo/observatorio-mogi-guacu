"use client";

import { useEffect, useState } from "react";
import { carregarMonitor, type Monitor, type Compra, br, limpar, dinheiro, grupo, campos, exibir } from "@/lib/monitor-compras";
import { URL_DADOS_FINANCEIROS, PAINEL_TCE, ZIP_OFICIAL, resumoFinanceiroValidado, type FinanceiroOrgao } from "@/lib/financeiro";

const ids:Record<string,string> = {
  prefeitura:"45301264000113", "hospital-municipal":"59015438000196", "camara-municipal":"48198725000162"
};
const explicacoes:Record<string,string> = {
  Empenhado:"Recursos reservados para uma despesa.",
  "Valor Liquidado":"Despesa conferida após a entrega do produto ou serviço.",
  "Valor Pago":"Pagamentos registrados pelo órgão."
};

function Registro({x}:{x:Compra}){
  return <details className="og-row">
    <summary>
      <span><small>{br(x.publicado_em)} · {x.modalidade} · {x.numero_compra}</small>
      <span className="og-object">{x.objeto}</span></span>
      <span className="og-amount"><small>{Number(x.valor_homologado)>0?"Homologado":"Estimado"}</small>
        {Number(x.valor_homologado)>0?dinheiro(x.valor_homologado):Number(x.valor_estimado)>0?dinheiro(x.valor_estimado):"Não informado"}</span>
    </summary>
    <div className="og-more">
      <p>Processo {x.processo||"sem número"} · {x.situacao_informada}</p>
      <p>Estimado · {dinheiro(x.valor_estimado)}</p>
      <p>Homologado · {dinheiro(x.valor_homologado)}</p>
      {x.fim&&<p>Fim do prazo informado · {br(x.fim)} (Brasília)</p>}
      {x.mudancas?.map((m,i)=><p key={i}>{br(m.quando)} · {campos[m.campo]} · {exibir(m.campo,m.antes)} → {exibir(m.campo,m.depois)}</p>)}
      <a href={x.url_documental} target="_blank" rel="noreferrer">Conferir no PNCP ↗</a>
    </div>
  </details>
}

export default function PainelOrgao({slug}:{slug:string}){
  const camara=slug==="camara-municipal";
  const cnpj=ids[slug];
  const [aba,mudar]=useState("resumo");
  const [dados,salvar]=useState<Monitor|null>();
  const [fin,financeiro]=useState<FinanceiroOrgao|null>();
  const [busca,buscar]=useState("");
  const [tipo,filtrar]=useState("");
  const [ordem,ordenar]=useState("data");
  const [limite,mais]=useState(8);
  useEffect(()=>{
    function ler(){
      const hash=location.hash.slice(1);
      if(hash)document.querySelector(".og-nav")?.scrollIntoView();
      mudar(["licitacoes","fontes",camara?"atividade":"despesas"].includes(hash)?hash:"resumo");
    }
    ler();
    window.addEventListener("hashchange",ler);
    carregarMonitor().then(salvar).catch(()=>salvar(null));
    if(!camara)fetch(URL_DADOS_FINANCEIROS).then(r=>r.json()).then(d=>financeiro(resumoFinanceiroValidado(d,slug))).catch(()=>financeiro(null));
    return ()=>window.removeEventListener("hashchange",ler);
  },[camara,slug]);
  const todos=(dados?.registros||[]).filter(x=>x.cnpj_orgao===cnpj).sort((a,b)=>b.publicado_em.localeCompare(a.publicado_em));
  const lista=todos.filter(x=>(!tipo||tipo===x.modalidade)&&limpar([x.objeto,x.processo,x.numero_compra,x.id].join(" ")).includes(limpar(busca.trim())));
  if(ordem==="estimado") lista.sort((a,b)=>Number(b.valor_estimado)-Number(a.valor_estimado));
  if(ordem==="homologado") lista.sort((a,b)=>Number(b.valor_homologado)-Number(a.valor_homologado));
  const pago=fin?.eventos.find(e=>e.tipo==="Valor Pago");
  const resumo=aba==="resumo";
  const abas=[["resumo","Resumo"],camara?["atividade","Atividade"]:["despesas","Despesas"],["licitacoes","Licitações"],["fontes","Fontes"]];
  const legislativo=<div className="og-box"><h2>Atividade legislativa</h2>
    <a href="/#vereadores">Conhecer os 13 vereadores →</a>
    <a href="/#atividade">Consultar propostas e votações →</a>
    <a href="https://camaramogiguacu.sp.gov.br/pautas-das-sessoes/">Pautas das sessões ↗</a>
  </div>;
  return <>
    <nav className="og-nav" aria-label="Seções do órgão"><div className="container">
      {abas.map(([id,label])=><a key={id} href={"#"+id} aria-current={aba===id?"location":undefined}>{label}</a>)}
    </div></nav>
    <div className="container og-body">
      {resumo&&<div className="og-cards">
        {camara?<a href="#atividade"><small>Em exercício</small><strong>13 vereadores</strong>Ver atividade →</a>:
        <a href="#despesas"><small>Valor pago · TCE-SP</small><strong>{pago?.valor??(fin===null?"Indisponível":"Consultando…")}</strong>{fin?.periodo} · Ver despesas →</a>}
        <a href="#licitacoes"><small>Compras publicadas · PNCP</small><strong>{dados?todos.length:dados===null?"Indisponível":"Consultando…"}</strong>Licitações e contratações diretas →</a>
      </div>}
      {aba==="atividade"&&legislativo}
      {aba==="despesas"&&<section className="og-box">
        <h2>Despesas públicas</h2>
        {fin?<><p>{fin.periodo} · TCE-SP</p>
          {fin.eventos.map(e=><div className="og-line" key={e.tipo}><div><b>{e.tipo}</b><p>{explicacoes[e.tipo]}</p></div><strong>{e.valor}</strong></div>)}
          <p>As etapas podem se referir à mesma despesa. Não some os três valores.</p>
        </>:<p>{fin===null?"Dados indisponíveis para conferência.":"Consultando o TCE-SP…"}</p>}
        <a href="#fontes">Ver documentos e critérios →</a>
      </section>}
      {(resumo||aba==="licitacoes")&&<section className="og-box">
        <h2>{resumo?"Últimas compras publicadas":"Licitações e contratações diretas"}</h2>
        {!dados?<p role="status">{dados===null?"Catálogo indisponível. Consulte as fontes oficiais.":"Consultando o PNCP…"}</p>:<>
          <p>Histórico parcial desde 2026 · {todos.filter(x=>grupo(x)==="Licitação").length} licitações e {todos.filter(x=>grupo(x)==="Contratação direta").length} contratações diretas{todos.some(x=>grupo(x)==="Outros procedimentos")?" · inclui outros procedimentos":""}</p>
          {!!dados.falhas?.length&&<p className="og-warning">Atualização parcial do monitor. Confirme os prazos na fonte oficial.</p>}
          {!resumo&&<>
            <div className="mg-controls" onChange={()=>mais(8)}>
              <input type="search" aria-label="Buscar compra" placeholder="Buscar por objeto, processo ou edital" value={busca} onChange={e=>buscar(e.target.value)}/>
              <select aria-label="Modalidade" value={tipo} onChange={e=>filtrar(e.target.value)}><option value="">Todas as modalidades</option>{Array.from(new Set(todos.map(x=>x.modalidade))).sort().map(t=><option key={t}>{t}</option>)}</select>
              <select aria-label="Ordenar compras" value={ordem} onChange={e=>ordenar(e.target.value)}><option value="data">Mais recentes</option><option value="estimado">Maior estimativa</option><option value="homologado">Maior homologação</option></select>
            </div>
            <p aria-live="polite">{lista.length} resultados · <button onClick={()=>{buscar("");filtrar("");ordenar("data");mais(8)}}>Limpar filtros</button></p>
          </>}
          {(resumo?todos.slice(0,3):lista.slice(0,limite)).map(x=><Registro key={x.id} x={x}/>)}
          {!resumo&&limite<lista.length&&<button onClick={()=>mais(limite+12)}>Mostrar mais compras ↓</button>}
          <p>Estimativas e homologações não comprovam pagamento.</p>
        </>}
        {resumo?<a href="#licitacoes">Ver todas as compras do órgão →</a>:<a href={"/licitacoes?orgao="+cnpj}>Abrir monitor de licitações →</a>}
      </section>}
      {aba==="fontes"&&<section className="og-box">
        <h2>Fontes e critérios</h2>
        <p>O monitor reúne publicações do PNCP identificadas pelo CNPJ {cnpj}. A cobertura depende das datas consultadas. Valores zerados podem indicar orçamento não divulgado.</p>
        <a href="https://pncp.gov.br/app/editais">Portal Nacional de Contratações Públicas ↗</a>
        {camara?<a href="https://camaramogiguacu.sp.gov.br/">Câmara Municipal ↗</a>:<>
          <p>Os totais financeiros vêm dos registros validados do TCE-SP de 2026, sujeitos a revisão e sem correção pela inflação.</p>
          <a href={PAINEL_TCE}>Transparência de Mogi Guaçu ↗</a>
          <a href={ZIP_OFICIAL}>Baixar despesas de 2026 (ZIP) ↓</a>
        </>}
        <a href="/metodologia">Metodologia do Observatório →</a>
      </section>}
    </div>
  </>;
}
