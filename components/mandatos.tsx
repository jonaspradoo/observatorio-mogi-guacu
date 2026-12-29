"use client";

import {propostaLink} from "@/lib/fiscalizacao";
import { classificar } from "../lib/assuntos";
import { useState, useEffect } from "react";
import perfis from "../lib/perfis.json";

const raiz="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/mandatos/";
const normal=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const num=(x:number)=>x.toLocaleString("pt-BR");
type Perfil=typeof perfis[number];
type Materia={tema:string;trecho:string;id:string;tipo:string;texto:string;url:string;autores:number[]};
type Votacao={id:string;data:string;texto:string;url:string;resultado:string;sim:number;nao:number;abs:number;ausentes:number;votos:Record<string,string>;sessao:string};
type Dados={data:string;ano:number;presenca:Record<string,{P:number;A:number;F:number;suplente:boolean}>;materias:Materia[];votacoes:Votacao[]};
function Pessoa({v}:{v:Perfil}){
 return <div className="mg-person"><img src={v.foto} alt="" loading="lazy" width="84" height="92" onError={e=>{e.currentTarget.hidden=true}}/><div><b>{v.partido}</b><h3>{v.apelido}</h3><small>{num(v.eleicao)} votos em 2024</small></div></div>
}

export default function Mandatos(){
 const [dados,setDados]=useState<Dados>();
 const [erro,setErro]=useState(false);
 const [busca,setBusca]=useState("");
 const [partido,setPartido]=useState("");
 const [ordem,setOrdem]=useState("Nome");
 const [id,setId]=useState(0);
 const [termo,setTermo]=useState("");
 const [tema,setTema]=useState("");
 const [expandido,setExpandido]=useState(false);
 const [tipo,setTipo]=useState("");
 const [votando,setVotando]=useState(false);
 const [limite,setLimite]=useState(6);
 useEffect(()=>{
  function navegar(){
   if(location.hash==="#atividade")return;
   const n=Number(location.hash.split("vereador-")[1]);
   setId(n||0);setTema("");setExpandido(false); setTipo("");setTermo("");setLimite(6);setVotando(false);
   if(n||location.hash==="#vereadores")requestAnimationFrame(()=>document.getElementById("vereadores")?.scrollIntoView());
  }
  navegar(); window.addEventListener("hashchange",navegar);
  fetch(raiz+"2026.json").then(r=>{if(!r.ok)throw Error();return r.json()}).then((d:Dados)=>setDados({...d,materias:d.materias.map(x=>({...x,...classificar(x.texto)}))})).catch(()=>setErro(true));
  return ()=>window.removeEventListener("hashchange",navegar);
 },[]);
 const lista=perfis.map(v=>{
  const itens=dados?.materias.filter(x=>x.autores.includes(v.id))||[];
  const votos=dados?.votacoes.filter(x=>x.votos[v.nome])||[];
  const f=dados?.presenca[v.id];
  const contar=(tipo:string)=>itens.filter(x=>x.tipo===tipo).length;
  const stats:Record<string,number>={
   "Propostas":itens.length,"Indicações":contar("Indicação"),"Projetos":itens.filter(x=>x.tipo.startsWith("Projeto")).length,
   "Requerimentos":contar("Requerimento"),"Moções":contar("Moção"),"Votos nominais":votos.filter(x=>["Sim","Não"].includes(x.votos[v.nome])).length
  };
  return {...v,itens,votos,f,stats};
 });
 const escolhido=lista.find(x=>x.id===id);
 const mostrar=lista.filter(x=>(!partido||x.partido===partido)&&normal(x.apelido+" "+x.nome).includes(normal(busca))).sort((a,b)=>ordem==="Nome"?a.apelido.localeCompare(b.apelido,"pt-BR"):ordem==="Eleição"?b.eleicao-a.eleicao:b.stats[ordem]-a.stats[ordem]);
 const materias=escolhido?.itens||dados?.materias||[];
 const votacoes=escolhido?.votos||dados?.votacoes||[];
 const base=materias.filter(x=>(!tipo||x.tipo===tipo)&&normal(x.texto+" "+x.id).includes(normal(termo)));
 const contagem=new Map<string,number>();
 for(const x of base)contagem.set(x.tema,(contagem.get(x.tema)||0)+1);
 const grupos=Array.from(contagem).sort((a,b)=>b[1]-a[1]);
 const m=tema?base.filter(x=>x.tema===tema):base;
 const vs=votacoes.filter(x=>normal(x.texto+" "+x.id).includes(normal(termo)));

 const [mensagem,setMensagem]=useState("");
 async function compartilhar(){
  try{
   if(navigator.share)await navigator.share({title:escolhido?.apelido,url:location.href});
   else{await navigator.clipboard.writeText(location.href);setMensagem("Link copiado")}
  }catch{setMensagem("Você pode copiar o endereço desta página.")}
 }
 function indicadores(v:typeof lista[number]){
  if(!dados)return null;
  return <><dl className="mg-stats">{Object.entries(v.stats).map(([k,n])=><div key={k}><dt>{k}</dt><dd>{k==="Votos nominais"?num(n):<a className="audit-stat-link" href={propostaLink("guacu",String(v.id),({"Indicações":"Indicação","Projetos":"Projetos","Requerimentos":"Requerimento","Moções":"Moção"} as Record<string,string>)[k])} aria-label={num(n)+" "+k+" de "+v.apelido}>{num(n)} ↗</a>}</dd></div>)}</dl>
  {v.f&&<p className="mg-note">Presença em <strong>{v.f.P} de {v.f.P+v.f.A+v.f.F}</strong> sessões registradas{v.f.suplente?" · Suplente":""}</p>}</>
 }
 return <section className="container" id="vereadores">
 <p className="citizen-section-kicker">Câmara de Mogi Guaçu · 2026</p>
 <h2>{escolhido?"Como atua "+escolhido.apelido+"?":"Os 13 vereadores de Mogi Guaçu"}</h2>
 {dados?<p className="mg-note">Até {dados.data} · {num(dados.materias.length)} propostas com participação dos atuais vereadores · {dados.votacoes.length} votações nominais na Câmara</p>:<p role="status">{erro?"Indicadores indisponíveis no momento. Consulte as fichas oficiais abaixo.":"Buscando os dados da Câmara…"}</p>}
 <p className="mg-note">Os números mostram a atividade registrada. Para avaliar o mandato, considere o tempo em exercício, o conteúdo e os resultados das propostas.</p>
 {escolhido?<div className="mg-profile">
 <div className="mg-tabs"><a href="#vereadores">← Todos os vereadores</a><button onClick={compartilhar}>Compartilhar ficha ↗</button><span role="status">{mensagem}</span></div>
 <Pessoa v={escolhido}/><p>{escolhido.nome} · Natural de {escolhido.origem}</p>
 <a href={escolhido.link} target="_blank" rel="noreferrer">Biografia na Câmara ↗</a>
 {indicadores(escolhido)}
 {escolhido.f&&<p>{escolhido.f.A} ausências justificadas · {escolhido.f.F} faltas</p>}
 {dados&&<p>{["Sim","Não","Abstenção","Ausente","Na Presidência"].map(k=>escolhido.votos.filter(x=>x.votos[escolhido.nome]===k).length+" "+k.toLowerCase()).join(" · ")}</p>}
 </div>:<>
 <div className="mg-tabs"><a href="#atividade" onClick={()=>setVotando(false)}>Propostas por assunto ↓</a><a href="#atividade" onClick={()=>setVotando(true)}>Quem votou ↓</a></div>
 <div className="mg-controls">
 <input type="search" placeholder="Buscar vereador por nome" aria-label="Nome do vereador" value={busca} onChange={e=>setBusca(e.target.value)}/>
 <select aria-label="Partido" value={partido} onChange={e=>setPartido(e.target.value)}><option value="">Todos os partidos</option>{Array.from(new Set(perfis.map(v=>v.partido))).sort().map(x=><option key={x}>{x}</option>)}</select>
 <select aria-label="Ordenar por" value={ordem} onChange={e=>setOrdem(e.target.value)}>{["Nome","Eleição",...Object.keys(lista[0].stats)].map(x=><option key={x} value={x}>{x==="Nome"?"Nome de A a Z":x==="Eleição"?"Mais votos em 2024":"Mais "+x.toLowerCase()}</option>)}</select>
 </div>
 {!mostrar.length&&<p>Nenhum vereador encontrado com esses filtros.</p>}
 <div className="mg-grid">{mostrar.map(v=><article key={v.id} className="mg-card"><Pessoa v={v}/>{indicadores(v)}<a className="audit-card-link" href={propostaLink("guacu",String(v.id))}>Ler todas as propostas →</a><button className="mg-btn" onClick={()=>{setMensagem("");location.hash="vereador-"+v.id}}>Ver atuação <span>↗</span></button></article>)}</div>
 </>}
 <div id="atividade">
 <h2>{votando?"Como votou a Câmara?":"Últimas propostas"}</h2>
 <div className="mg-tabs">{[false,true].map(b=><button className="mg-btn" key={String(b)} aria-pressed={b===votando} onClick={()=>{setVotando(b);setTema("");setTermo("");setLimite(6)}}>{b?"Votações nominais":"Propostas"} {dados&&num(b?votacoes.length:materias.length)}</button>)}</div>
 <p className="mg-note">{votando?"Somente decisões com registro nominal. A falta de um nome na lista não comprova ausência.":"Por código de cadastro, do maior para o menor. Indicações são pedidos de melhoria. A execução depende do órgão responsável."}</p>
 <div className="mg-controls"><input aria-label="Pesquisar matérias" type="search" placeholder="Rua, bairro, assunto ou número" value={termo} onChange={e=>{setTema("");setTermo(e.target.value);setLimite(6)}}/>
 {!votando&&<select aria-label="Tipo de proposta" value={tipo} onChange={e=>{setTema("");setTipo(e.target.value);setLimite(6)}}><option value="">Todos os tipos</option>{Array.from(new Set(materias.map(x=>x.tipo))).sort().map(t=><option key={t} value={t}>{t} ({materias.filter(x=>x.tipo===t).length})</option>)}</select>}</div>

 {!votando&&base.length>0&&<section className="mg-topics" aria-label="Distribuição das propostas">
  <h3>{escolhido?"O que "+escolhido.apelido+" tem proposto?":"Quais assuntos aparecem nas propostas?"}</h3>
  <p className="mg-note">Sobre {num(base.length)} {base.length===1?"proposta":"propostas"} no recorte acima. Selecione um assunto para ler os registros.</p>
  <div className="mg-bars">
   {grupos.slice(0,expandido?undefined:6).map(([nome,n])=>{
    const percentual=n*100/base.length;
    return <button key={nome} aria-pressed={tema===nome} onClick={()=>{setTema(tema===nome?"":nome);setLimite(6)}}>
      <span>{nome}</span><strong>{num(n)}</strong><small>{percentual.toLocaleString("pt-BR",{maximumFractionDigits:1})}%</small>
      <i aria-hidden="true"><i style={{width:percentual+"%"}}/></i>
    </button>
   })}
  </div>
  {grupos.length>6&&<button className="mg-all" onClick={()=>setExpandido(!expandido)}>{expandido?"Mostrar menos":"Ver todos os grupos ("+grupos.length+")"}</button>}
  <details><summary>Como classificamos</summary>
   <p>O sistema procura expressões na ementa oficial, sem distinguir acentos e maiúsculas. Cada proposta entra em um grupo. A primeira regra correspondente prevalece.</p>
   <p>Por exemplo, um pedido de informações sobre um hospital entra em pedidos de informação. Sem correspondência, a proposta fica sem classificação. Palavras isoladas podem gerar erros.</p>
   <p>O grupo de orçamento e tributos indica menção ao tema. O impacto financeiro exige análise própria.</p>
   <a href="https://github.com/jonaspradoo/observatorio-mogi-guacu/blob/main/lib/assuntos.ts" target="_blank" rel="noreferrer">Consultar regras na ordem de aplicação ↗</a>
  </details>
 </section>}
 {!votando&&tema&&<button className="mg-btn" onClick={()=>{setTema("");setLimite(6)}}>Limpar filtro · {tema} ×</button>}
 {dados&&<p aria-live="polite">{num(votando?vs.length:m.length)} resultados</p>}
 {votando?vs.slice(0,limite).map((x,i)=><details className="mg-item" key={x.url+i}><summary>{x.id} · {x.data} · {x.resultado}<span>{x.sim} sim · {x.nao} não · {x.abs} abstenções · {x.ausentes} ausentes {escolhido&&" · "+escolhido.apelido+" — "+x.votos[escolhido.nome]}</span>{x.texto}</summary>
 <p>{x.sessao}</p><ul>{Object.entries(x.votos).map(([nome,voto])=><li key={nome}>{perfis.find(v=>v.nome===nome)?.apelido||nome} · <strong>{voto}</strong></li>)}</ul><a href={x.url} target="_blank" rel="noreferrer">Conferir matéria ↗</a></details>):
 m.slice(0,limite).map(x=><article className="mg-item" key={x.url}><strong>{x.tipo} · {x.id}</strong><p className="mg-note"><b>{x.tema}</b>{x.trecho&&<> · Expressão identificada “{x.trecho}”</>}</p><p>{x.texto}</p><p>{perfis.filter(v=>x.autores.includes(v.id)).map(v=><a key={v.id} href={"#vereador-"+v.id}>{v.apelido} </a>)}</p><a href={x.url} target="_blank" rel="noreferrer">Abrir documento na Câmara ↗</a></article>)}
 {(votando?vs.length:m.length)>limite&&<button className="mg-btn" onClick={()=>setLimite(limite+12)}>Mostrar mais</button>}
 </div>
 <details className="mg-item"><summary>Como contamos e onde conferir</summary>
 <p>O total de propostas reúne os tipos disponíveis no filtro, incluindo coautorias. Uma matéria aparece uma vez na lista geral e uma vez por signatário entre os 13 perfis. Os projetos incluem leis, leis complementares, resoluções e decretos legislativos. A quantidade de propostas não mede aprovação ou qualidade.</p>
 <p>Os votos nominais somam apenas sim e não. Presença considera a ordem do dia, nas sessões com registro para cada vereador. Os períodos de exercício podem variar.</p>
 <a href="https://sistema.camaramogiguacu.sp.gov.br/relatorios_administrativos/relatorios_administrativos_index_html">Relatórios da Câmara</a> · <a href="https://camaramogiguacu.sp.gov.br/vereadores/">Fotos, partidos e votos eleitorais</a></details>
 </section>
}
