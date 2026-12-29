"use client";
import {propostaLink} from "@/lib/fiscalizacao";
import {chaveNome} from "@/lib/mandatos-mirim";
import {useEffect,useState} from "react";
import {useMandatosMirim,IndicadoresMirim,HistoricoMirim,CoberturaMirim} from "@/components/mandatos-mirim";
import {fontesMirim as f,vereadoresMirim as vereadores,perfisMirim,fotosMirim} from "@/lib/mogi-mirim";
const raiz="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/mogi-mirim/2026/";
const normal=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
export function VereadoresMirim(){
 const [q,Q]=useState(""),[p,P]=useState(""),[selecionado,S]=useState<string|null>(null);
 const dados=useMandatosMirim();
 const lista=vereadores.filter(v=>(!p||p===v[1])&&normal(v[0]).includes(normal(q)));
 return <section id="vereadores" className="container mirim-section">
 <p className="citizen-section-kicker">Câmara de Mogi Mirim · 2026</p><h2>Os 17 vereadores de Mogi Mirim</h2>
 <p className="mg-note">Composição oficial consultada em 24/12/2026. Os votos eleitorais são de 2024. Os votos de Marcos Antonio Franco constam com valores divergentes em duas páginas oficiais e estão em conferência.</p>
 {dados&&<CoberturaMirim dados={dados}/>}<div className="mg-controls"><input type="search" aria-label="Nome do vereador" placeholder="Buscar vereador por nome" value={q} onChange={e=>Q(e.target.value)}/><select aria-label="Partido" value={p} onChange={e=>P(e.target.value)}><option value="">Todos os partidos</option>{[...new Set(vereadores.map(v=>v[1]))].sort().map(v=><option key={v}>{v}</option>)}</select></div>
 <p role="status">{lista.length} vereadores</p>
 <div className="mg-grid">{lista.map(([nome,partido,votos])=><article className="mg-card" key={nome}><div className="mg-person"><span className="mirim-initials" aria-hidden="true" style={{position:"relative",overflow:"hidden"}}>{nome.split(" ").slice(0,2).map(x=>x[0]).join("")}<img src={fotosMirim[vereadores.findIndex(v=>v[0]===nome)]} alt="" loading="lazy" width="74" height="80" style={{position:"absolute",inset:0,width:"100%",height:"100%",objectFit:"cover"}} onError={e=>e.currentTarget.hidden=true}/></span><div><b>{partido}</b><h3>{nome}</h3><small>{votos===null?"Votos de 2024 em conferência":votos.toLocaleString("pt-BR")+" votos em 2024"}</small></div></div>{dados&&selecionado!==nome&&<IndicadoresMirim dados={dados} nome={nome}/>}<a className="audit-card-link" href={propostaLink("mirim",chaveNome(nome))}>Ler todas as propostas →</a><button className="mg-btn" type="button" aria-expanded={selecionado===nome} onClick={()=>S(selecionado===nome?null:nome)}>Acompanhar mandato {selecionado===nome?"−":"+"}</button>{selecionado===nome&&<div>{dados?<IndicadoresMirim dados={dados} nome={nome} aberto/>:<p className="mg-note">Indicadores em apuração.</p>}<a className="mirim-source" href={perfisMirim[vereadores.findIndex(v=>v[0]===nome)]}>Ficha oficial na Câmara ↗</a><a className="mirim-source" href={f.legislativo}>Consultar atividade legislativa ↗</a></div>}</article>)}</div></section>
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
