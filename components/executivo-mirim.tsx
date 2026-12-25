"use client";
import {useState} from "react";
import {fontesMirim as f} from "@/lib/mogi-mirim";
const pastas:readonly (readonly [string,string|null])[]=[
 [
  "Administração",
  "Antônio Claudio da Rocha Salgado"
 ],
 [
  "Desenvolvimento Rural",
  "Valdir Luiz Biazotto"
 ],
 [
  "Assistência Social",
  "Cristina Puls"
 ],
 [
  "Cultura",
  "Luiz Henrique Dalbo"
 ],
 [
  "Educação",
  "Josélia Longatto Fuidio"
 ],
 [
  "Esporte e Lazer",
  "Geraldo Vicente Bertanha"
 ],
 [
  "Finanças",
  "Mauro Zeuri"
 ],
 [
  "Meio Ambiente",
  "Luiz Fernando Saviano"
 ],
 [
  "Governo e Desenvolvimento Econômico",
  "Dirceu da Silva Paulino"
 ],
 [
  "Mobilidade Urbana",
  null
 ],
 [
  "Negócios Jurídicos",
  "Adriana Tavares de Oliveira Penha"
 ],
 [
  "Obras",
  "Paulo Roberto Tristão"
 ],
 [
  "Planejamento e Urbanismo",
  "Luis Henrique Bueno Cardoso"
 ],
 [
  "Saúde",
  "Mauro Nunes Junior"
 ],
 [
  "Segurança Pública e Defesa Civil",
  "Antonio Roberto Catossi Junior"
 ],
 [
  "Serviços Municipais",
  "Oberdan Quaglio Alves"
 ],
 [
  "Tecnologia, Inovação e Inteligência de Dados",
  "Mauro Zeuri"
 ],
 [
  "Suprimentos e Logística",
  "Larissa Rodrigues Vicente"
 ]
];
const diretorio="https://www.mogimirim.sp.gov.br/secretaria/index";
const format=(n:number)=>n.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
const nome=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const responsaveis=new Set(pastas.flatMap(([,p])=>p?[p]:[]));
const referencia=12560;
export default function ExecutivoMirim(){
 const [q,Q]=useState("");
 const lista=pastas.filter(([p,r])=>nome(p+" "+(r||"")).includes(nome(q)));
 return <section id="executivo" className="container mirim-section"><p className="citizen-section-kicker">Executivo municipal · Mogi Mirim</p><h2>Quanto custa a equipe do prefeito?</h2><p>Subsídios de referência fixados para 2025–2028. A folha e eventuais reajustes devem ser conferidos antes de atribuir pagamentos reais.</p>
 <div className="mirim-grid">{[["Prefeito","Paulo de Oliveira e Silva",17120],["Vice-prefeita","Maria Helena Scudeler de Barros",8560],["Secretários","Por titular",referencia]].map(([cargo,pessoa,valor])=><article key={cargo} className="mg-card"><p className="citizen-section-kicker">{cargo}</p><h3>{pessoa}</h3><strong className="mirim-kpi">{format(Number(valor))}</strong><small> / mês · referência legal</small></article>)}</div>
 <p className="mg-note">A remuneração da vice é devida quando em exercício da função. Lei 6.786/2024 e Lei 6.679/2023. A remuneração de cada pessoa, ocupação efetiva, encargos e assessorias ainda dependem de conferência na folha.</p>
 <div className="mirim-recorte"><h3>Quem comanda as secretarias?</h3><p>Pastas identificadas no diretório oficial da Prefeitura em 25/12/2026. A lista institucional não comprova vínculo ou remuneração.</p>
 <div className="mirim-grid"><article className="mg-card"><p>Pastas no recorte</p><strong className="mirim-kpi">{pastas.length}</strong></article><article className="mg-card"><p>Pessoas identificadas</p><strong className="mirim-kpi">{responsaveis.size}</strong><small>Uma pessoa aparece em duas pastas</small></article><article className="mg-card"><p>Simulação mensal dos secretários identificados</p><strong className="mirim-kpi">{format(responsaveis.size*referencia)}</strong><small>{responsaveis.size} pessoas × {format(referencia)}. Hipótese de um subsídio por pessoa; não é folha paga.</small></article></div>
 <div className="mg-controls"><input type="search" aria-label="Buscar secretaria ou responsável" placeholder="Buscar secretaria ou responsável" value={q} onChange={e=>Q(e.target.value)}/></div>
 <div className="mirim-roster">{lista.map(([p,r])=><article className="mg-card" key={p}><h4>{p}</h4><p>{r||"Responsável não informado na listagem consultada"}</p>{r&&pastas.filter(x=>x[1]===r).length>1&&<small>Também aparece em outra pasta no diretório.</small>}</article>)}</div>{!lista.length&&<p>Nenhuma pasta corresponde à busca.</p>}
 <a className="mirim-source" href={diretorio}>Consultar diretório oficial das secretarias ↗</a></div>
 <div className="mirim-grid"><article className="mg-card"><h3>Assessores e cargos comissionados</h3><p>Quantidade, nomes, cargos, lotação e remunerações ainda não foram consolidados em base verificável.</p><a className="mirim-source" href={f.folha}>Consultar a folha oficial ↗</a></article><article className="mg-card"><h3>Gabinete e estrutura administrativa</h3><p>O total pago ao gabinete, assessores e secretários permanece em apuração. Nenhum valor desconhecido foi contabilizado como zero.</p><a className="mirim-source" href={f.gabinete}>Gabinete oficial ↗</a></article></div>
 <div className="mirim-card-actions"><a href={f.executivo}>Lei 6.786/2024 ↗</a><a href={f.secretario}>Lei 6.679/2023 ↗</a></div>
 </section>
}
