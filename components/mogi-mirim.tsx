"use client";
import {useEffect,useState} from "react";
import {useMandatosMirim,IndicadoresMirim,HistoricoMirim,CoberturaMirim} from "@/components/mandatos-mirim";
import {fontesMirim as f,vereadoresMirim as vereadores,perfisMirim,fotosMirim} from "@/lib/mogi-mirim";
const raiz="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/mogi-mirim/2026/";
const normal=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const fmt=(n:number)=>n.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
type Linha={mes:number;orgao:string;tipo_original:string;quantidade_linhas:number;valor_somado_reais:string};
type Tce={municipio:string;exercicio:number;quantidade_registros:number;agregados:Linha[];fonte:string};
type Compra={municipio_ibge_unidade:number;id:string;orgao:string;objeto:string;publicado_em:string;modalidade:string;valor_estimado:string|null;valor_homologado:string|null;url_documental:string};
type Pncp={municipio_ibge:number;ano_publicacao:number;janela_ultima_consulta:{inicio:string;fim:string};total_registros_historico:number;registros:Compra[]};
const fases=["Empenhado","Valor Liquidado","Valor Pago"];
function validarTce(v:Tce){return v.municipio==="Mogi Mirim"&&v.exercicio===2026&&v.fonte==="https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-mirim-2026.zip"&&Array.isArray(v.agregados)&&v.agregados.length>0&&v.agregados.every(x=>Number.isInteger(x.mes)&&x.mes>=1&&x.mes<=12&&typeof x.orgao==="string"&&typeof x.tipo_original==="string"&&Number.isFinite(Number(x.valor_somado_reais))&&Number.isSafeInteger(x.quantidade_linhas)&&x.quantidade_linhas>0)&&v.agregados.reduce((s,x)=>s+x.quantidade_linhas,0)===v.quantidade_registros}
function validarPncp(v:Pncp){return v.municipio_ibge===3530805&&v.ano_publicacao===2026&&Array.isArray(v.registros)&&v.registros.length===v.total_registros_historico&&new Set(v.registros.map(x=>x.id)).size===v.registros.length&&v.registros.every(x=>x.municipio_ibge_unidade===3530805&&x.publicado_em.startsWith("2026-")&&x.url_documental.startsWith("https://pncp.gov.br/app/editais/"))}
export function VereadoresMirim(){
 const [q,Q]=useState(""),[p,P]=useState(""),[selecionado,S]=useState<string|null>(null);
 const dados=useMandatosMirim();
 const lista=vereadores.filter(v=>(!p||p===v[1])&&normal(v[0]).includes(normal(q)));
 return <section id="vereadores" className="container mirim-section">
 <p className="citizen-section-kicker">Câmara de Mogi Mirim · 2026</p><h2>Os 17 vereadores de Mogi Mirim</h2>
 <p className="mg-note">Composição oficial consultada em 24/12/2026. Os votos eleitorais são de 2024. Os votos de Marcos Antonio Franco constam com valores divergentes em duas páginas oficiais e estão em conferência.</p>
 {dados&&<CoberturaMirim dados={dados}/>}<div className="mg-controls"><input type="search" aria-label="Nome do vereador" placeholder="Buscar vereador por nome" value={q} onChange={e=>Q(e.target.value)}/><select aria-label="Partido" value={p} onChange={e=>P(e.target.value)}><option value="">Todos os partidos</option>{[...new Set(vereadores.map(v=>v[1]))].sort().map(v=><option key={v}>{v}</option>)}</select></div>
 <p role="status">{lista.length} vereadores</p>
 <div className="mg-grid">{lista.map(([nome,partido,votos])=><article className="mg-card" key={nome}><div className="mg-person"><span className="mirim-initials" aria-hidden="true" style={{position:"relative",overflow:"hidden"}}>{nome.split(" ").slice(0,2).map(x=>x[0]).join("")}<img src={fotosMirim[vereadores.findIndex(v=>v[0]===nome)]} alt="" loading="lazy" width="74" height="80" style={{position:"absolute",inset:0,width:"100%",height:"100%",objectFit:"cover"}} onError={e=>e.currentTarget.hidden=true}/></span><div><b>{partido}</b><h3>{nome}</h3><small>{votos===null?"Votos de 2024 em conferência":votos.toLocaleString("pt-BR")+" votos em 2024"}</small></div></div>{dados&&selecionado!==nome&&<IndicadoresMirim dados={dados} nome={nome}/>}<button className="mg-btn" type="button" aria-expanded={selecionado===nome} onClick={()=>S(selecionado===nome?null:nome)}>Acompanhar mandato {selecionado===nome?"−":"+"}</button>{selecionado===nome&&<div>{dados?<IndicadoresMirim dados={dados} nome={nome} aberto/>:<p className="mg-note">Indicadores em apuração.</p>}<a className="mirim-source" href={perfisMirim[vereadores.findIndex(v=>v[0]===nome)]}>Ficha oficial na Câmara ↗</a><a className="mirim-source" href={f.legislativo}>Consultar atividade legislativa ↗</a></div>}</article>)}</div></section>
}
export function DadosMirim(){
 const [tce,T]=useState<Tce|null>(null),[pncp,P]=useState<Pncp|null>(null),[org,O]=useState(""),[compra,C]=useState(""),[termo,B]=useState(""),[limite,L]=useState(12),[fase,F]=useState("Valor Pago");
 useEffect(()=>{
  fetch(raiz+"tce.json").then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(validarTce(v))T(v)}).catch(()=>{});
  fetch(raiz+"pncp.json").then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(validarPncp(v))P(v)}).catch(()=>{});
 },[]);
 const grupos=[...new Set(tce?.agregados.map(x=>x.orgao)||[])].sort();
 const linhas=tce?.agregados.filter(x=>(!org||x.orgao===org)&&x.tipo_original===fase)||[];
 const total=linhas.reduce((s,x)=>s+Math.round(Number(x.valor_somado_reais)*100),0)/100;
 const meses=[...new Set(linhas.map(x=>x.mes))].sort((a,b)=>a-b);
 const compras=pncp?.registros.filter(x=>(!compra||x.orgao===compra)&&normal(x.objeto).includes(normal(termo)))||[];
 return <>
 <section id="despesas" className="container mirim-section"><p className="citizen-section-kicker">Dinheiro público · TCE-SP</p><h2>Quanto a cidade gasta?</h2>
 {tce?<><div className="mg-controls"><select aria-label="Órgão da despesa" value={org} onChange={e=>O(e.target.value)}><option value="">Todos os órgãos do arquivo</option>{grupos.map(x=><option key={x}>{x}</option>)}</select><select aria-label="Fase da despesa" value={fase} onChange={e=>F(e.target.value)}>{fases.map(x=><option key={x}>{x}</option>)}</select></div><div className="mg-card"><p>{fase} · competências disponíveis de 2026</p><strong className="mirim-kpi">{linhas.length?fmt(total):"Sem registros nesta fase"}</strong><p className="mg-note">Meses no arquivo: {meses.join(", ")||"—"}. Não somamos fases diferentes.</p></div><div className="mirim-table">{meses.map(m=><details key={m}><summary>Mês {String(m).padStart(2,"0")} · {fmt(linhas.filter(x=>x.mes===m).reduce((s,x)=>s+Math.round(Number(x.valor_somado_reais)*100),0)/100)}</summary>{linhas.filter(x=>x.mes===m).map(x=><p key={x.orgao}>{x.orgao} · {fmt(Number(x.valor_somado_reais))}</p>)}</details>)}</div></>:<p role="status">Aguardando arquivo de despesas validado de Mogi Mirim. Consulte a fonte oficial.</p>}
 <a className="mirim-source" href={f.tce}>Despesas no TCE-SP ↗</a></section>
 <section id="licitacoes" className="container mirim-section"><p className="citizen-section-kicker">Compras públicas · PNCP</p><h2>Licitações e contratações</h2>
 {pncp?<><p>{pncp.total_registros_historico} registros coletados em 2026. Última janela: {pncp.janela_ultima_consulta.inicio} a {pncp.janela_ultima_consulta.fim}. Histórico parcial.</p><div className="mg-controls"><select aria-label="Órgão da compra" value={compra} onChange={e=>{C(e.target.value);L(12)}}><option value="">Todos os órgãos</option>{[...new Set(pncp.registros.map(x=>x.orgao))].sort().map(x=><option key={x}>{x}</option>)}</select><input type="search" aria-label="Buscar contratação" value={termo} onChange={e=>{B(e.target.value);L(12)}} placeholder="Buscar produto ou serviço"/></div><p>{compras.length} registros no filtro</p><div className="mirim-table">{compras.slice(0,limite).map(x=><details key={x.id}><summary>{x.orgao} · {x.publicado_em}<p>{x.objeto}</p><span>{x.valor_estimado===null?"Estimativa não informada":fmt(Number(x.valor_estimado))+" estimados"}</span></summary><p>{x.modalidade}</p><p>Homologado: {x.valor_homologado===null?"Não informado":fmt(Number(x.valor_homologado))}</p><a className="mirim-source" href={x.url_documental}>Abrir documento PNCP ↗</a></details>)}</div>{compras.length>limite&&<button className="mg-btn" onClick={()=>L(limite+12)}>Ver mais</button>}</>:<p role="status">Aguardando catálogo validado de Mogi Mirim.</p>}
 <p className="mg-note">Estimativa, homologação e pagamento são valores diferentes. Nenhuma irregularidade é inferida automaticamente.</p><a className="mirim-source" href={f.pncp}>Portal Nacional de Contratações Públicas ↗</a></section>
 </>;
}

type Proposta={titulo:string;data:string;texto:string;url:string};
export function AtividadeMirim(){
  const dados=useMandatosMirim();
  const [lista,atualizar]=useState<Proposta[]|null>(null);
  useEffect(()=>{fetch(raiz+"legislativo.json").then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(v.municipio_ibge===3530805&&v.fonte===f.legislativo&&Array.isArray(v.registros)&&v.registros.length&&v.registros.every((x:Proposta)=>x.url.startsWith("https://mogimirim.siscam.com.br/")&&x.data.startsWith("2026-")&&typeof x.texto==="string"))atualizar(v.registros)}).catch(()=>{})},[]);
  return <section id="atividade" className="container mirim-section"><p className="citizen-section-kicker">Atividade legislativa</p><h2>Propostas, votações e sessões</h2>
  {dados?<HistoricoMirim dados={dados}/>:lista?<><p>{lista.length} registros recentes no histórico parcial. Não representa o total da legislatura.</p><div className="mirim-table">{lista.slice(0,12).map(x=><details key={x.url}><summary>{x.titulo} · {x.data}</summary><p>{x.texto}</p><a className="mirim-source" href={x.url}>Conferir documento ↗</a></details>)}</div></>:<><p>Consulta documental de 24/12/2026. Aguardando a primeira atualização automática.</p><div className="mirim-grid">{[["Projeto de Lei 125/2026","14/12/2026","Campanha de prevenção a golpes digitais contra idosos"],["Indicação 794/2026","14/12/2026","Proposta de gratuidade em vagas reservadas a pessoas com deficiência"],["Indicação 792/2026","11/12/2026","Pedido de tapa-buracos no Jardim Silvânia"]].map(([titulo,data,info])=><article key={titulo} className="mg-card"><small>{data}</small><h3>{titulo}</h3><p>{info}</p><a className="mirim-source" href={f.legislativo}>Consultar no SISCAM ↗</a></article>)}</div></>}
  {!dados&&<p className="mg-note">Autoria e votação individual em apuração.</p>}<div className="mirim-card-actions"><a href={f.legislativo}>Todas as proposituras ↗</a><a href={f.sessoes}>Sessões e votações ↗</a></div></section>
}
