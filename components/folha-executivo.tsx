"use client";

import { useState } from "react";
import meses from "@/lib/folha-executivo.json";
import pastas from "@/lib/secretarias.json";
import { formatarCentavos as reais } from "@/lib/subsidios";

type Registro = {
  vinculo:string; pessoa:string; nome:string; cargo:string; lotacao:string;
  grupo:string; bruto:number; encargos:number|null;
};
type Mes = { mes:string; fonte:string; completa:boolean; registros:Registro[] };
const unidades = [{slug:"gabinete",title:"Gabinete do prefeito"}, ...pastas];
const grupos = ["Prefeito e vice","Chefia de gabinete","Secretários","Adjuntos","Assessores","Outros comissionados"];
const dados: Mes[] = meses;
const disponiveis = dados.filter(m=>m.completa && m.registros.length &&
  /^https:\/\//.test(m.fonte) && /^\d{4}-(0[1-9]|1[0-2])$/.test(m.mes) &&
  dados.filter(x=>x.mes===m.mes).length===1 &&
  new Set(m.registros.map(r=>r.vinculo)).size===m.registros.length &&
  m.registros.every(r=>r.pessoa && r.vinculo && r.nome && r.cargo && grupos.includes(r.grupo) &&
    unidades.some(u=>u.slug===r.lotacao) && Number.isSafeInteger(r.bruto) &&
    (r.encargos===null || Number.isSafeInteger(r.encargos)))
).sort((a,b)=>b.mes.localeCompare(a.mes));
const normal = (s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
const periodo = (s:string)=>s.split("-").reverse().join("/");
const soma = (lista:Registro[])=>lista.reduce((n,r)=>n+r.bruto,0);

export function Folha(){
  const [mes, mudarMes] = useState(disponiveis[0]?.mes ?? "");
  const [pasta, mudarPasta] = useState("");
  const [grupo, mudarGrupo] = useState("");
  const [busca, buscar] = useState("");
  const atual = disponiveis.find(m=>m.mes===mes);
  const filtrar = (m:Mes)=>m.registros.filter(r=>(!pasta||r.lotacao===pasta)&&(!grupo||r.grupo===grupo));
  const lista = atual ? filtrar(atual) : [];
  const visiveis = lista.filter(r=>normal(r.nome+" "+r.cargo).includes(normal(busca))).sort((a,b)=>b.bruto-a.bruto);
  const serie = disponiveis.slice(0,12).reverse().map(m=>({mes:m.mes,total:soma(filtrar(m))}));
  const max = Math.max(1,...serie.map(m=>m.total));
  const encargos = lista.some(r=>r.encargos===null) ? null : lista.reduce((n,r)=>n+(r.encargos??0),0);
  const indicadores = [
    ["Pessoas",new Set(lista.map(r=>r.pessoa)).size],
    ["Bruto no mês",reais(soma(lista))],
    ["Encargos patronais",encargos===null?"Pendente":reais(encargos)],
    ["Bruto + encargos",encargos===null?"Pendente":reais(soma(lista)+encargos)]
  ];
  return <section id="folha">
    <h2>Folha da equipe do prefeito</h2>
    <p>Gabinete, secretários, adjuntos, assessores e demais comissionados da Prefeitura. Servidores de carreira sem essas funções ficam de fora.</p>
    {atual ? <div className="ex-filtros">
      <label>Mês<select value={mes} onChange={e=>mudarMes(e.target.value)}>{disponiveis.map(m=><option key={m.mes} value={m.mes}>{periodo(m.mes)}</option>)}</select></label>
      <label>Lotação<select value={pasta} onChange={e=>mudarPasta(e.target.value)}><option value="">Todas as unidades</option>{unidades.map(u=><option key={u.slug} value={u.slug}>{u.title}</option>)}</select></label>
      <label>Função<select value={grupo} onChange={e=>mudarGrupo(e.target.value)}><option value="">Todas as funções</option>{grupos.map(g=><option key={g}>{g}</option>)}</select></label>
    </div> : <div className="ex-aviso"><b>Folha ainda não disponível</b><p>Os valores acima são referências da lei. Quando a folha for conferida, você poderá consultar pagamentos por mês, secretaria e função, inclusive dos assessores.</p><a href="#pastas">Ver titulares e adjuntos já identificados ↓</a></div>}
    <div className="ex-kpis" aria-live="polite">{indicadores.map(([label,valor])=><div key={label}><span>{label}</span><strong>{atual?valor:"—"}</strong></div>)}</div>
    {atual && <>
      <a href={atual.fonte}>Fonte da folha de {periodo(mes)} ↗</a>
      <h3>Remuneração bruta por mês</h3>
      <p>Até 12 competências disponíveis para a lotação e a função selecionadas.</p>
      {serie.map(m=><button type="button" className="ex-bar" key={m.mes} aria-pressed={mes===m.mes} onClick={()=>mudarMes(m.mes)}><span>{periodo(m.mes)}</span><i style={{width:Math.max(0,100*m.total/max)+"%"}}/>{reais(m.total)}</button>)}
      <h3>Quem recebeu em {periodo(mes)}?</h3>
      <label>Buscar na lista por nome ou cargo<input type="search" value={busca} onChange={e=>buscar(e.target.value)}/></label>
      <p>{visiveis.length} vínculos encontrados. A busca mantém os totais dos filtros acima.</p>
      <div className="ex-list">{visiveis.map(r=><div key={r.vinculo}><div><b>{r.nome}</b><br/>{r.cargo} · {unidades.find(u=>u.slug===r.lotacao)?.title}</div><strong>{reais(r.bruto)} bruto</strong></div>)}</div>
    </>}
  </section>;
}

export function Diretorio({vice,chefe,referencia}:{vice:string;chefe:string;referencia:string}){
  const [q,setQ] = useState("");
  const filtradas = pastas.filter(p=>normal([p.title,p.name,p.adjunto].join(" ")).includes(normal(q)));
  return <section id="pastas">
    <h2>Quem responde por cada secretaria?</h2>
    <p>{pastas.length} pastas · {pastas.filter(p=>p.adjunto).length} adjuntos identificados. Referência mensal de {referencia} por titular. Os adjuntos ficam fora da simulação.</p>
    <label>Buscar secretaria, titular ou adjunto<input type="search" placeholder="Ex. Educação" value={q} onChange={e=>setQ(e.target.value)}/></label>
    <p role="status">{filtradas.length ? filtradas.length+" de "+pastas.length+" secretarias" : "Nenhum resultado. Tente outro nome."}</p>
    <div className="exec-grid">{filtradas.map(p=><article key={p.slug}>
      <a href={"https://mogiguacu.sp.gov.br/orgao/"+p.slug+"/"}>{p.title} ↗</a>
      <h3>{p.name}</h3>
      {p.name===vice||p.name===chefe?<b>Já contado no gabinete</b>:<b>{referencia}</b>}
      {p.adjunto && <p>Adjunto(a) · {p.adjunto}</p>}
    </article>)}</div>
  </section>;
}
