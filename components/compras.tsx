"use client";

import { useEffect, useState } from "react";

type Compra = {
 id:string; orgao:string; cnpj_orgao:string; objeto:string; numero_compra:string;
 processo:string; modalidade:string; modalidade_id:number; publicado_em:string;
 valor_estimado:string|null; valor_homologado:string|null; situacao_informada:string;
 url_documental:string; inicio?:string; fim?:string; conferido?:string;
 mudancas?:{quando:string; campo:string; antes:string; depois:string}[];
};
type Aviso={titulo:string; texto:string; url:string; data:string};
type Monitor={registros:Compra[];avisos:Aviso[];municipal?:string;consulta?:string;falhas?:string[]};
const base="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/pncp/";
const nomes:Record<string,string>={"45301264000113":"Prefeitura","59015438000196":"Hospital Municipal","52742236000105":"Fundação Educacional Guaçuana","48198725000162":"Câmara Municipal","46255196000166":"SAMAE"};
const br=(s:string)=>s.slice(0,10).split("-").reverse().join("/")+(s.length>10?" às "+s.slice(11,16):"");
const dinheiro=(v:string|null)=>Number(v)>0?Number(v).toLocaleString("pt-BR",{style:"currency",currency:"BRL"}):"Sem valor positivo informado";
const limpar=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const grupo=(x:Compra)=>[8,9].includes(x.modalidade_id)?"Contratação direta":[1,2,3,4,5,6,7,13].includes(x.modalidade_id)?"Licitação":"Outros procedimentos";
function validar(x:Compra){
 const m=/^(\d{14})-\d-(\d+)\/(\d{4})$/.exec(x.id);
 return m&&m[1]===x.cnpj_orgao&&x.url_documental==="https://pncp.gov.br/app/editais/"+m[1]+"/"+m[3]+"/"+Number(m[2]);
}

const campos:Record<string,string>={inicio:"Abertura",fim:"Prazo",valor_estimado:"Estimativa",valor_homologado:"Homologação",situacao_informada:"Situação",objeto:"Objeto"};
function exibir(k:string,v:string){
 if(!v)return "Não informado";
 if(k.startsWith("valor"))return dinheiro(v);
 return k==="inicio"||k==="fim"?br(v):v;
}
function aberto(x:Compra,agora:number){
 return x.situacao_informada==="Divulgada no PNCP" && !Number(x.valor_homologado) &&
 !!x.inicio && !!x.fim && Date.parse(x.inicio)<=agora && Date.parse(x.fim)>agora;
}
async function baixar(nome:string){
 const r=await fetch(base+nome);
 if(!r.ok)throw Error();
 const dados:Monitor=await r.json();
 if(!dados.registros.length||!dados.registros.every(validar))throw Error();
 return dados;
}
export default function Compras(){
 const [dados,setDados]=useState<Monitor>();
 const [erro,setErro]=useState(false);
 const [q,buscar]=useState("");
 const [org,selecionar]=useState("");
 const [mod,modalidade]=useState("");
 const [filtro,filtrar]=useState("Todos");
 const [ordem,ordenar]=useState("Recentes");
 const [limite,mais]=useState(8);
 const [agora,relogio]=useState(0);
 useEffect(()=>{
  relogio(Date.now());
  const t=setInterval(()=>relogio(Date.now()),60000);
  baixar("monitor.json").catch(async()=>({...await baixar("contratacoes_municipais.json"),avisos:[],falhas:["PNCP"]})).then(setDados).catch(()=>setErro(true));
  return ()=>clearInterval(t);
 },[]);

 const todos=dados?.registros||[];
 const baseLista=todos.filter(x=>(!org||org===x.cnpj_orgao)&&(!mod||mod===x.modalidade)&&limpar([x.objeto,x.id,x.numero_compra,x.processo,x.orgao,x.situacao_informada].join(" ")).includes(limpar(q)));
 const abas:Record<string,Compra[]>={
  "Todos":baseLista,
  "Licitações":baseLista.filter(x=>grupo(x)==="Licitação"),
  "Dispensas":baseLista.filter(x=>x.modalidade_id===8),
  "Inexigibilidades":baseLista.filter(x=>x.modalidade_id===9),
  "Prazo em curso":baseLista.filter(x=>aberto(x,agora)),
  "Com alterações":baseLista.filter(x=>x.mudancas?.length)
 };
 const lista=abas[filtro].slice().sort((a,b)=>ordem==="Estimativa"?Number(b.valor_estimado)-Number(a.valor_estimado):ordem==="Homologação"?Number(b.valor_homologado)-Number(a.valor_homologado):ordem==="Prazo"?(a.fim&&aberto(a,agora)?a.fim:"z").localeCompare(b.fim&&aberto(b,agora)?b.fim:"z"):b.publicado_em.localeCompare(a.publicado_em));

 return <section id="licitacoes" className="container">
 <p className="citizen-section-kicker">Mogi Guaçu · Compras públicas</p>
 <h2>Licitações e contratações diretas</h2>
 <p>Veja o que os órgãos querem comprar e confira prazos e valores nos documentos oficiais.</p>
 <p><a href="https://mogiguacu.sp.gov.br/editais/" target="_blank" rel="noreferrer">Avisos, adiamentos e republicações da Prefeitura ↗</a></p>
 {!dados?<p role="status">{erro?"Não foi possível carregar o catálogo. Consulte o PNCP.":"Consultando o catálogo municipal…"}</p>:<>
 <p className="mg-note">PNCP · Histórico parcial desde 2026. A Prefeitura entrou no monitor em 23/12/2026. Última publicação localizada em {br(todos.map(x=>x.publicado_em).sort().at(-1)!)}. {dados.consulta&&"Consulta completa da janela de 30 dias da Prefeitura em "+br(dados.consulta)+"."}</p>
 {!!dados.falhas?.length&&<p className="alerta">Atualização incompleta em {dados.falhas.join(" e ")}. Confira possíveis mudanças na fonte oficial.</p>}
 <div className="mg-controls" onChange={()=>mais(8)}>
 <input type="search" placeholder="Objeto, processo ou edital" aria-label="Buscar compra" value={q} onChange={e=>buscar(e.target.value)}/>
 <select aria-label="Órgão comprador" value={org} onChange={e=>selecionar(e.target.value)}><option value="">Todos os órgãos</option>{Array.from(new Set(todos.map(x=>x.cnpj_orgao))).map(k=><option value={k} key={k}>{nomes[k]||todos.find(x=>x.cnpj_orgao===k)?.orgao}</option>)}</select>
 <select aria-label="Modalidade" value={mod} onChange={e=>modalidade(e.target.value)}><option value="">Todas as modalidades</option>{Array.from(new Set(todos.map(x=>x.modalidade))).sort().map(k=><option key={k}>{k}</option>)}</select>
 </div>
 <div className="mg-tabs">{Object.entries(abas).map(([k,v])=><button key={k} className="mg-btn" aria-pressed={filtro===k} onClick={()=>{filtrar(k);mais(8)}}><b>{v.length}</b>{k}</button>)}</div>
 <p className="mg-note">{todos.filter(x=>x.fim).length} de {todos.length} registros têm prazo final na base. Os filtros de prazo e alterações podem se sobrepor às modalidades. Só entram em “Prazo em curso” as datas disponíveis para propostas, em horário de Brasília. Confirme o edital antes de participar.</p>
 <div className="mg-controls"><select value={ordem} aria-label="Ordenar compras" onChange={e=>{ordenar(e.target.value);mais(8)}}><option value="Recentes">Publicações recentes</option><option value="Prazo">Próximos prazos</option><option value="Estimativa">Maior valor estimado</option><option value="Homologação">Maior valor homologado</option></select>
 <button onClick={()=>{buscar("");selecionar("");modalidade("");filtrar("Todos");mais(8);ordenar("Recentes")}}>Limpar filtros</button></div>
 <p aria-live="polite">{lista.length} registros encontrados · {lista.filter(x=>Number(x.valor_homologado)>0).length} com valor homologado positivo</p>
 <p className="mg-note">Estimativa e homologação não comprovam pagamento. Um valor zero na fonte pode indicar orçamento não divulgado.</p>
 {lista.slice(0,limite).map(x=><article key={x.id}>
 <p className="mg-note">{nomes[x.cnpj_orgao]||x.orgao} · Publicado em {br(x.publicado_em)} · {grupo(x)}</p>
 <h3>{x.modalidade} · {x.numero_compra}</h3>
 <p>{x.objeto}</p>
 <div className="valores"><div>Estimado<strong>{dinheiro(x.valor_estimado)}</strong></div><div>Homologado<strong>{dinheiro(x.valor_homologado)}</strong></div></div>
 <p>{x.situacao_informada} · {x.fim?"Fim do prazo em "+br(x.fim):"Prazo ausente na coleta"}{aberto(x,agora)&&Date.parse(x.fim!)-agora<72*3600000&&<strong> · Menos de 72 horas</strong>}</p>
 <details><summary>Processo e histórico de alterações ({x.mudancas?.length||0})</summary>
 <p>Processo {x.processo||"sem número informado"} · {x.id}</p>
 {x.inicio&&<p>Início das propostas em {br(x.inicio)}</p>}
 {x.conferido&&<p>Consultado em {br(x.conferido)}</p>}
 {x.mudancas?.map((m,i)=><p key={i}>{br(m.quando)} · {campos[m.campo]} · {exibir(m.campo,m.antes)} → {exibir(m.campo,m.depois)}</p>)}
 <small>O histórico começa na primeira leitura do monitor. Só mostra diferenças entre coletas bem-sucedidas.</small>
 </details>
 <a href={x.url_documental} target="_blank" rel="noreferrer">Conferir no PNCP ↗</a>
 </article>)}
 {lista.length>limite&&<button className="mg-btn" onClick={()=>mais(limite+12)}>Ver mais registros</button>}
 </>}
 </section>
}
