"use client";
import {useEffect,useMemo,useState} from "react";
import {fontesMirim as f} from "@/lib/mogi-mirim";
const raiz="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/mogi-mirim/2026/";
const dinheiro=(n:number)=>n.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
const fmt=(n:number)=>dinheiro(n/100);
const inteiro=(n:number)=>n.toLocaleString("pt-BR");
const normal=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const centavos=(s:string)=>Math.round(Number(s)*100);
const meses=["Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"];
const data=(s:string)=>s.split("-").reverse().join("/");
const fases=["Valor Pago","Valor Liquidado","Empenhado"] as const;
const faseNome={"Valor Pago":"Pago","Valor Liquidado":"Liquidado","Empenhado":"Empenhado bruto"};
type Fase=typeof fases[number];
type Linha={mes:number;orgao:string;tipo_original:string;quantidade_linhas:number;valor_somado_reais:string};
type Tce={municipio:string;exercicio:number;quantidade_registros:number;agregados:Linha[];fonte:string};
type Compra={municipio_ibge_unidade:number;id:string;cnpj_orgao:string;orgao:string;unidade:string;objeto:string;publicado_em:string;modalidade:string;situacao_informada:string;valor_estimado:string|null;valor_homologado:string|null;url_documental:string};
type Janela={inicio:string;fim:string};
type Pncp={municipio_ibge:number;ano_publicacao:number;janela_ultima_consulta:Janela;janelas_concluidas?:Janela[];total_registros_historico:number;registros:Compra[]};
const orgTce:Record<string,string>={"CÂMARA MUNICIPAL DE MOGI MIRIM":"Câmara Municipal","PREFEITURA MUNICIPAL DE MOGI MIRIM":"Prefeitura","SERVIÇO AUTÔNOMO DE ÁGUA E ESGOTOS DE MOGI MIRIM":"SAAE"};
const orgPncp:Record<string,string>={"45332095000189":"Prefeitura","46711362000191":"SAAE","49626864000102":"Câmara Municipal"};
const nomeTce=(x:string)=>orgTce[x]||x;
const nomePncp=(x:Compra)=>orgPncp[x.cnpj_orgao]||x.orgao;
const mesNome=(m:number)=>meses[m-1]||String(m);
function valorValido(x:unknown):x is string{return typeof x==="string"&&/^-?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(x)&&Number.isSafeInteger(centavos(x))}
function validaJanela(j:Janela){return /^2026-\d{2}-\d{2}$/.test(j.inicio)&&/^2026-\d{2}-\d{2}$/.test(j.fim)&&j.inicio<=j.fim}
function validarTce(v:Tce){return v.municipio==="Mogi Mirim"&&v.exercicio===2026&&v.fonte==="https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-mirim-2026.zip"&&Array.isArray(v.agregados)&&v.agregados.length>0&&v.agregados.every(x=>Number.isInteger(x.mes)&&x.mes>=1&&x.mes<=12&&typeof x.orgao==="string"&&typeof x.tipo_original==="string"&&valorValido(x.valor_somado_reais)&&Number.isSafeInteger(x.quantidade_linhas)&&x.quantidade_linhas>0)&&v.agregados.reduce((s,x)=>s+x.quantidade_linhas,0)===v.quantidade_registros&&new Set(v.agregados.map(x=>JSON.stringify([x.mes,x.orgao,x.tipo_original]))).size===v.agregados.length}
function validarPncp(v:Pncp){return v.municipio_ibge===3530805&&v.ano_publicacao===2026&&validaJanela(v.janela_ultima_consulta)&&(!v.janelas_concluidas||Array.isArray(v.janelas_concluidas)&&v.janelas_concluidas.every(validaJanela))&&Array.isArray(v.registros)&&v.registros.length===v.total_registros_historico&&new Set(v.registros.map(x=>x.id)).size===v.registros.length&&v.registros.every(x=>x.municipio_ibge_unidade===3530805&&/^\d{14}$/.test(x.cnpj_orgao)&&typeof x.objeto==="string"&&typeof x.orgao==="string"&&typeof x.modalidade==="string"&&typeof x.situacao_informada==="string"&&/^2026-\d{2}-\d{2}$/.test(x.publicado_em)&&x.url_documental.startsWith("https://pncp.gov.br/app/editais/"+x.cnpj_orgao+"/")&&(x.valor_estimado===null||valorValido(x.valor_estimado))&&(x.valor_homologado===null||valorValido(x.valor_homologado)))}
function useFonte<T>(nome:string,validar:(x:T)=>boolean){
 const [valor,V]=useState<T|null>(null),[erro,E]=useState(false);
 useEffect(()=>{let vivo=true;fetch(raiz+nome+".json").then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(!validar(v))throw Error();if(vivo)V(v)}).catch(()=>{if(vivo)E(true)});return()=>{vivo=false}},[nome,validar]);
 return {valor,erro};
}
const soma=(l:Linha[])=>l.reduce((s,x)=>s+centavos(x.valor_somado_reais),0);
const quant=(l:Linha[])=>l.reduce((s,x)=>s+x.quantidade_linhas,0);
function Fases({linhas}:{linhas:Linha[]}){return <dl className="mirim-fases">{fases.map(fase=>{const l=linhas.filter(x=>x.tipo_original===fase);return <div key={fase}><dt>{faseNome[fase]}</dt><dd>{l.length?fmt(soma(l)):"—"}</dd></div>})}</dl>}
export function DespesasMirim(){
 const {valor:tce,erro}=useFonte("tce",validarTce);
 const [org,O]=useState(""),[mes,M]=useState(""),[fase,F]=useState<Fase>("Valor Pago");
 const grupos=[...new Set(tce?.agregados.map(x=>x.orgao)||[])].sort((a,b)=>nomeTce(a).localeCompare(nomeTce(b),"pt-BR"));
 const disponiveis=[...new Set(tce?.agregados.map(x=>x.mes)||[])].sort((a,b)=>a-b);
 const recorte=tce?.agregados.filter(x=>(!org||x.orgao===org)&&(!mes||x.mes===Number(mes)))||[];
 const linhas=recorte.filter(x=>x.tipo_original===fase);
 const competencias=[...new Set(linhas.map(x=>x.mes))].sort((a,b)=>a-b);
 const valores=competencias.map(m=>({m,l:linhas.filter(x=>x.mes===m)})).map(o=>({...o,valor:soma(o.l)}));
 const maior=Math.max(1,...valores.map(x=>Math.abs(x.valor)));
 return <section id="despesas" className="container mirim-section"><p className="citizen-section-kicker">Dinheiro público · TCE-SP · 2026</p><h2>Quanto a cidade gasta?</h2>
 {tce?<><p>{inteiro(tce.quantidade_registros)} lançamentos contábeis no arquivo. Competências disponíveis: {disponiveis.map(mesNome).join(", ")}.</p>
 <div className="mirim-grid">{grupos.map(g=>{const l=tce.agregados.filter(x=>x.orgao===g);return <article className="mg-card" key={g}><h3>{nomeTce(g)}</h3><Fases linhas={l}/><p className="mg-note">{inteiro(quant(l))} lançamentos de todos os eventos contábeis</p><button className="mg-btn" type="button" aria-pressed={org===g} onClick={()=>{O(g);M("");document.getElementById("recorte-despesas")?.scrollIntoView({behavior:"smooth",block:"start"})}}>Consultar órgão ↘</button></article>})}</div>
 <div id="recorte-despesas" className="mirim-recorte"><h3>Explore os gastos</h3><div className="mg-controls"><select aria-label="Órgão da despesa" value={org} onChange={e=>O(e.target.value)}><option value="">Todos os órgãos do arquivo</option>{grupos.map(x=><option value={x} key={x}>{nomeTce(x)}</option>)}</select><select aria-label="Mês da despesa" value={mes} onChange={e=>M(e.target.value)}><option value="">Todas as competências</option>{disponiveis.map(m=><option key={m} value={m}>{mesNome(m)}</option>)}</select><select aria-label="Fase da despesa" value={fase} onChange={e=>F(e.target.value as Fase)}>{fases.map(x=><option key={x} value={x}>{faseNome[x]}</option>)}</select></div>
 <div className="mg-card"><p>{org?nomeTce(org):"Soma bruta dos órgãos"} · {faseNome[fase]} · {mes?mesNome(Number(mes)):"2026"}</p><strong className="mirim-kpi">{linhas.length?fmt(soma(linhas)):"Sem registros nesta fase"}</strong><p className="mg-note">{linhas.length?inteiro(quant(linhas))+" lançamentos nesta fase.":"Ausência de dado não é valor zero."} {org?"":"A soma entre órgãos não é consolidada e pode incluir transferências internas."}</p></div>
 <div className="mirim-table">{valores.map(({m,l,valor})=><details key={m}><summary><span>{mesNome(m)} · {fmt(valor)}</span><span className="mirim-bar" aria-hidden="true"><span style={{width:Math.abs(valor)/maior*100+"%"}}/></span></summary>{l.map(x=><p key={x.orgao}>{nomeTce(x.orgao)} · {fmt(centavos(x.valor_somado_reais))}</p>)}</details>)}</div></div>
 <p className="mg-note">Empenhado bruto, liquidação e pagamento são eventos diferentes; não somamos fases. Anulações e reforços têm registros próprios e não estão abatidos do empenho bruto. O TCE separa Prefeitura, Câmara e SAAE; este arquivo não permite atribuir despesas a cada secretaria.</p></>:<p role="status">{erro?"Dados indisponíveis nesta consulta. Consulte a fonte oficial.":"Carregando despesas de Mogi Mirim…"}</p>}
 <a className="mirim-source" href={f.tce}>Despesas no TCE-SP ↗</a></section>
}
function totalCompras(l:Compra[],campo:"valor_estimado"|"valor_homologado"){const a=l.filter(x=>x[campo]!==null);return {n:a.length,s:a.reduce((s,x)=>s+centavos(x[campo]!),0)}}
export function ComprasMirim(){
 const {valor:pncp,erro}=useFonte("pncp",validarPncp);
 const [org,O]=useState(""),[mes,M]=useState(""),[modal,D]=useState(""),[termo,B]=useState(""),[ordem,R]=useState("recentes"),[limite,L]=useState(12);
 const registros=pncp?.registros||[];
 const grupos=[...new Map(registros.map(x=>[x.cnpj_orgao,nomePncp(x)])).entries()].sort((a,b)=>a[1].localeCompare(b[1],"pt-BR"));
 const modalidades=[...new Set(registros.map(x=>x.modalidade))].sort();
 const mesesCompras=[...new Set(registros.map(x=>x.publicado_em.slice(5,7)))].sort();
 const compras=useMemo(()=>{let l=registros.filter(x=>(!org||x.cnpj_orgao===org)&&(!mes||x.publicado_em.slice(5,7)===mes)&&(!modal||x.modalidade===modal)&&normal(x.objeto+" "+x.id).includes(normal(termo)));return l.sort((a,b)=>ordem==="estimado"?((b.valor_estimado===null?-Infinity:centavos(b.valor_estimado))-(a.valor_estimado===null?-Infinity:centavos(a.valor_estimado))||b.publicado_em.localeCompare(a.publicado_em)):ordem==="homologado"?((b.valor_homologado===null?-Infinity:centavos(b.valor_homologado))-(a.valor_homologado===null?-Infinity:centavos(a.valor_homologado))||b.publicado_em.localeCompare(a.publicado_em)):b.publicado_em.localeCompare(a.publicado_em))},[registros,org,mes,modal,termo,ordem]);
 const estimado=totalCompras(compras,"valor_estimado"),homologado=totalCompras(compras,"valor_homologado");
 const janelas=pncp?.janelas_concluidas|| (pncp?[pncp.janela_ultima_consulta]:[]);
 return <section id="licitacoes" className="container mirim-section"><p className="citizen-section-kicker">Compras públicas · PNCP · 2026</p><h2>Licitações e contratações</h2>
 {pncp?<><p>{inteiro(pncp.total_registros_historico)} registros no catálogo consultado. Datas verificadas na API: {janelas.map(j=>data(j.inicio)+" a "+data(j.fim)).join("; ")}. A cobertura depende das publicações na fonte.</p>
 <div className="mirim-grid">{grupos.map(([cnpj,nome])=><article key={cnpj} className="mg-card"><h3>{nome}</h3><strong className="mirim-kpi">{inteiro(registros.filter(x=>x.cnpj_orgao===cnpj).length)}</strong><p>contratações no catálogo</p><button className="mg-btn" aria-pressed={org===cnpj} onClick={()=>{O(cnpj);M("");D("");B("");L(12);document.getElementById("recorte-compras")?.scrollIntoView({behavior:"smooth",block:"start"})}}>Consultar compras ↘</button></article>)}</div>
 <div id="recorte-compras" className="mirim-recorte"><h3>Explore as contratações</h3><div className="mg-controls"><select aria-label="Órgão da compra" value={org} onChange={e=>{O(e.target.value);L(12)}}><option value="">Todos os órgãos</option>{grupos.map(([id,n])=><option value={id} key={id}>{n}</option>)}</select><select aria-label="Mês da compra" value={mes} onChange={e=>{M(e.target.value);L(12)}}><option value="">Todos os meses com registros</option>{mesesCompras.map(x=><option key={x} value={x}>{mesNome(Number(x))}</option>)}</select><select aria-label="Modalidade da compra" value={modal} onChange={e=>{D(e.target.value);L(12)}}><option value="">Todas as modalidades</option>{modalidades.map(x=><option key={x}>{x}</option>)}</select><select aria-label="Ordenar contratações" value={ordem} onChange={e=>{R(e.target.value);L(12)}}><option value="recentes">Mais recentes</option><option value="estimado">Maior valor estimado</option><option value="homologado">Maior valor homologado</option></select><input type="search" aria-label="Buscar contratação" value={termo} onChange={e=>{B(e.target.value);L(12)}} placeholder="Buscar produto, serviço ou número"/></div>
 <div className="mirim-grid"><article className="mg-card"><p>Contratações no filtro</p><strong className="mirim-kpi">{inteiro(compras.length)}</strong></article><article className="mg-card"><p>Estimativas informadas</p><strong className="mirim-kpi">{estimado.n?fmt(estimado.s):"—"}</strong><small>{estimado.n} de {compras.length} registros</small></article><article className="mg-card"><p>Valores homologados informados</p><strong className="mirim-kpi">{homologado.n?fmt(homologado.s):"—"}</strong><small>{homologado.n} de {compras.length} registros</small></article></div>
 <p className="mg-note">Os totais são apenas somas dos valores publicados no catálogo filtrado, não despesas pagas. Valores nulos não entram nas somas.</p>
 <div className="mirim-table">{compras.slice(0,limite).map(x=><details key={x.id}><summary><small>{nomePncp(x)} · {data(x.publicado_em)} · {x.modalidade}</small><p>{x.objeto}</p><span>{x.valor_estimado===null?"Estimativa não informada":fmt(centavos(x.valor_estimado))+" estimados"}</span></summary><dl className="mirim-fases"><div><dt>Estimado</dt><dd>{x.valor_estimado===null?"—":fmt(centavos(x.valor_estimado))}</dd></div><div><dt>Homologado</dt><dd>{x.valor_homologado===null?"—":fmt(centavos(x.valor_homologado))}</dd></div></dl><p>Situação no PNCP: {x.situacao_informada||"Não informada"}</p><p>Órgão: {x.orgao}</p><p>Controle PNCP: {x.id}</p><a className="mirim-source" href={x.url_documental}>Abrir documento PNCP ↗</a></details>)}</div>
 {!compras.length&&<p>Não há registros para este filtro no catálogo consultado.</p>}
 {compras.length>limite&&<button className="mg-btn" onClick={()=>L(limite+12)}>Ver mais</button>}</div></>:<p role="status">{erro?"Catálogo indisponível nesta consulta. Consulte a fonte oficial.":"Carregando contratações de Mogi Mirim…"}</p>}
 <p className="mg-note">Estimativa, homologação e pagamento são valores diferentes. Uma diferença de valores não demonstra irregularidade.</p><a className="mirim-source" href={f.pncp}>Portal Nacional de Contratações Públicas ↗</a></section>
}
