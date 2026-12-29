"use client";
import {propostaLink} from "@/lib/fiscalizacao";
import {chaveNome} from "@/lib/mandatos-mirim";
import {useEffect,useState} from "react";
import {MandatosMirim,validarMandatos,estatisticas,materiasUnicas,normalNome,VotoMirim} from "@/lib/mandatos-mirim";
const url="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/mogi-mirim/2026/mandatos.json";
export function useMandatosMirim(){
 const [dados,D]=useState<MandatosMirim|null>(null);
 useEffect(()=>{let vivo=true;fetch(url).then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{if(vivo&&validarMandatos(d))D(d)}).catch(()=>{});return()=>{vivo=false}},[]);
 return dados;
}
export function CoberturaMirim({dados}:{dados:MandatosMirim}){
 return <p className="mg-note">{dados.sessoes.length} de {dados.total_catalogo} sessões do catálogo · {dados.sessoes.filter(s=>s.presenca!==null).length} com frequência publicada · {dados.pendentes.length} pendências na última consulta. Contagens do recorte de 2026, não medem a qualidade do mandato.</p>
}
export function IndicadoresMirim({dados,nome,aberto=false}:{dados:MandatosMirim;nome:string;aberto?:boolean}){
 const e=estatisticas(dados,nome);
 const [limite,L]=useState(5);
 return <><dl className="mg-stats">{[["Propostas",e.materias.length],["Indicações",e.indicacoes],["Projetos",e.projetos],["Requerimentos",e.requerimentos],["Presenças",e.presencas.length?e.presentes+"/"+e.presencas.length:"—"],["Votos nominais identificados",e.votos.length?e.votos.length:"—"]].map(([label,n])=><div key={label}><dt>{label}</dt><dd>{["Propostas","Indicações","Projetos","Requerimentos"].includes(String(label))?<a className="audit-stat-link" href={propostaLink("mirim",chaveNome(nome),({"Indicações":"Indicação","Projetos":"Projetos","Requerimentos":"Requerimento"} as Record<string,string>)[String(label)])} aria-label={n+" "+label+" de "+nome}>{n} ↗</a>:n}</dd></div>)}</dl>
 {aberto&&<><p className="mg-note">Autoria e coautoria, sem contar subscrições. Cada documento conta uma vez, mesmo em várias sessões. Frequência considera o primeiro registro de frequência publicado por sessão. {e.presencas.length?e.ausentes+" ausências registradas.":"Sem frequência individual identificada."} Votação simbólica não identifica cada voto.</p>
 <h4>Matérias do vereador</h4>{e.materias.length?<div className="mirim-table">{e.materias.slice(0,limite).map(m=><details key={m.url}><summary>{m.titulo}</summary><p>{m.texto}</p><small>Primeira sessão encontrada: {m.data}</small><a className="mirim-source" href={m.url}>Documento oficial ↗</a></details>)}</div>:<p className="mg-note">Nenhuma matéria com autoria identificada no recorte.</p>}
 {e.materias.length>limite&&<button type="button" className="mg-btn" onClick={()=>L(limite+5)}>Mais matérias</button>}
 {e.votos.length>0&&<><h4>Votos nominais identificados</h4>{e.votos.slice(0,10).map((v,i)=><p key={v.sessao+v.url+i}>{v.titulo} · {v.voto} · <a href={v.sessao}>Sessão oficial ↗</a></p>)}</>}
 </>}</>
}
function Votacao({v,sessao}:{v:VotoMirim;sessao:string}){
 return <details><summary>{v.titulo} · {v.resultado||"Resultado não informado"}</summary><p>{v.texto}</p><p>{v.modalidade} · {v.fase}</p><dl className="mg-stats">{Object.entries(v.totais).map(([k,n])=><div key={k}><dt>{k}</dt><dd>{n}</dd></div>)}</dl>{Object.keys(v.votos).length?<ul>{Object.entries(v.votos).map(([nome,voto])=><li key={nome}>{nome} · {voto}</li>)}</ul>:<p className="mg-note">A fonte não identifica votos individuais neste registro.</p>}<a className="mirim-source" href={sessao}>Sessão e votação ↗</a><a className="mirim-source" href={v.url}>Documento ↗</a></details>
}
export function HistoricoMirim({dados}:{dados:MandatosMirim}){
 const [tipo,T]=useState("materias"),[busca,B]=useState(""),[sessao,S]=useState(""),[limite,L]=useState(12);
 const m=materiasUnicas(dados.sessoes).filter(x=>normalNome(x.titulo+" "+x.texto+" "+x.autores.join(" ")+" "+x.coautores.join(" ")).includes(normalNome(busca)));
 const vs=dados.sessoes.filter(s=>!sessao||s.url===sessao).flatMap(s=>s.votacoes.map(v=>({v,s}))).filter(({v})=>normalNome(v.titulo+" "+v.texto+" "+v.resultado).includes(normalNome(busca)));
 return <><CoberturaMirim dados={dados}/><div className="mg-controls">
 <select aria-label="Tipo de atividade" value={tipo} onChange={e=>{T(e.target.value);L(12)}}><option value="materias">Propostas e matérias</option><option value="votacoes">Votações por sessão</option><option value="presenca">Frequência por sessão</option></select>
 {tipo!=="presenca"&&<input type="search" aria-label="Buscar atividade" value={busca} placeholder="Buscar assunto ou número" onChange={e=>{B(e.target.value);L(12)}}/>}
 {tipo!=="materias"&&<select aria-label="Sessão" value={sessao} onChange={e=>{S(e.target.value);L(12)}}><option value="">Todas as sessões</option>{dados.sessoes.map(s=><option key={s.url} value={s.url}>{s.titulo} · {s.data}</option>)}</select>}</div>
 {tipo==="materias"?<><p>{m.length} matérias distintas nas sessões coletadas</p><div className="mirim-table">{m.slice(0,limite).map(x=><details key={x.url}><summary>{x.titulo} · {x.data}</summary><p>{x.texto}</p><p>Autoria: {x.autores.join(", ")||"Não informada"}</p>{x.coautores.length>0&&<p>Coautoria: {x.coautores.join(", ")}</p>}<a className="mirim-source" href={x.url}>Conferir documento ↗</a></details>)}</div></>:tipo==="votacoes"?<><p>{vs.length} registros de votação no filtro</p><div className="mirim-table">{vs.slice(0,limite).map(({v,s},i)=><Votacao key={s.url+v.url+i} v={v} sessao={s.url}/>)}</div></>:<div className="mirim-table">{dados.sessoes.filter(s=>!sessao||s.url===sessao).slice(0,limite).map(s=><details key={s.url}><summary>{s.titulo} · {s.data}</summary>{s.presenca?<ul>{Object.entries(s.presenca).map(([nome,status])=><li key={nome}>{nome} · {status}</li>)}</ul>:<p>Sem frequência explícita.</p>}<a className="mirim-source" href={s.url}>Conferir sessão ↗</a></details>)}</div>}
 {(tipo==="materias"?m.length:tipo==="votacoes"?vs.length:dados.sessoes.filter(s=>!sessao||s.url===sessao).length)>limite&&<button className="mg-btn" onClick={()=>L(limite+12)}>Ver mais</button>}</>
}
