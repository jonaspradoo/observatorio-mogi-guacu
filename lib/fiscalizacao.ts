import {classificar} from "./assuntos";
import perfis from "./perfis.json";
import {vereadoresMirim} from "./mogi-mirim";
import {validarMandatos,materiasUnicas,chaveNome,type MandatosMirim} from "./mandatos-mirim";
export type Cidade="guacu"|"mirim";
export type Proposta={id:string;url:string;tipo:string;texto:string;autores:string[];data?:string;tema:string};
export type Acervo={propostas:Proposta[];cobertura:string;nomes:{id:string;nome:string}[]};
const base="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/";
export const cidadeNome=(c:Cidade)=>c==="mirim"?"Mogi Mirim":"Mogi Guaçu";
export const normal=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/\s+/g," ").trim();
export const propostaLink=(cidade:Cidade,autor?:string,tipo?:string)=>"/propostas?"+new URLSearchParams({cidade,...(autor?{vereador:autor}:{}),...(tipo?{tipo}:{})}).toString();
export const fiscalLink=(cidade:Cidade)=>"/fiscalizacao?cidade="+cidade;
export const inteiro=(n:number)=>n.toLocaleString("pt-BR");
export const reais=(n:number)=>n.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
export async function jsonFonte(path:string){const r=await fetch(base+path);if(!r.ok)throw Error("Fonte indisponível");return r.json()}
const tiposMirim=(titulo:string)=>titulo.replace(/\s*(?:N[º°o.]?\s*)?\d+\/\d{4}.*$/i,"").trim()||"Outra matéria";
export async function carregarAcervo(c:Cidade):Promise<Acervo>{
 if(c==="mirim"){
   const d:MandatosMirim=await jsonFonte("mogi-mirim/2026/mandatos.json");
   if(!validarMandatos(d))throw Error("Fonte inválida");
   return {nomes:vereadoresMirim.map(v=>({id:chaveNome(v[0]),nome:v[0]})),cobertura:d.sessoes.length+" de "+d.total_catalogo+" sessões consultadas em 2026; matérias registradas nas sessões, não todas as protocoladas.",propostas:materiasUnicas(d.sessoes).map(m=>({id:m.titulo,url:m.url,tipo:tiposMirim(m.titulo),texto:m.texto,autores:[...new Set([...m.autores,...m.coautores].map(chaveNome))],data:m.data,tema:classificar(m.texto).tema}))};
 }
 const d=await jsonFonte("mandatos/2026.json") as {ano:number;data:string;materias:{id:string;tipo:string;texto:string;url:string;autores:number[]}[]};
 if(d.ano!==2026||typeof d.data!=="string"||!Array.isArray(d.materias)||!d.materias.every(m=>typeof m.id==="string"&&typeof m.tipo==="string"&&typeof m.texto==="string"&&m.url.startsWith("https://sistema.camaramogiguacu.sp.gov.br/")&&Array.isArray(m.autores)&&m.autores.every(Number.isSafeInteger))||new Set(d.materias.map(x=>x.url)).size!==d.materias.length)throw Error("Fonte inválida");
 return {nomes:perfis.map(v=>({id:String(v.id),nome:v.apelido})),cobertura:"Matérias com participação dos 13 vereadores acompanhados, até "+d.data+".",propostas:d.materias.map(m=>({...m,autores:m.autores.map(String),tema:classificar(m.texto).tema}))};
}
const servicos:[string,RegExp][]=[
 ["Tapa-buracos",/\b(?:tapa[- ]?buracos?|buracos?)\b/],
 ["Recapeamento",/\b(?:recapeamento|recapear)\b/],
 ["Roçagem e capina",/\b(?:rocagem|rocar|capina|capinacao|mato alto)\b/],
 ["Iluminação",/\b(?:iluminacao publica|lampadas?|poste[s]? de luz)\b/],
 ["Drenagem e bueiros",/\b(?:bueiros?|bocas? de lobo|drenagem|galerias? de agua|alagamentos?)\b/],
 ["Sinalização viária",/\b(?:sinalizacao|faixas? de pedestres?|lombadas?)\b/],
 ["Limpeza",/\b(?:limpeza|entulho|descarte irregular)\b/]
];
export function repeticoes(propostas:Proposta[]){
 const grupos=new Map<string,{logradouro:string;servico:string;bairro:string;itens:Proposta[]}>();
 for(const p of propostas){
  if(!/^(indicacao|requerimento)\b/.test(normal(p.tipo)))continue;
  const t=normal(p.texto).replace(/\b(ver|cons|dr|dra|prof|profa|eng|cel|dep|pres|gov|gen|cap|maj|sarg|st|sta|jd)\.(?=\s+[a-z])/g,"$1"),servico=servicos.find(([,re])=>re.test(t))?.[0];
  if(!servico)continue;
  // Só agrupamos menções estruturadas; não deduzimos endereços ou resolução do problema.
  const rua=t.match(/\b(rua|avenida|travessa|praca|estrada)\s+([a-z0-9][a-z0-9 .'-]{2,100}?)(?=\s+(?:no|na|nos|nas)\s+(?:jardim|jd\.?|vila|bairro|parque|residencial|loteamento|centro)\b|\s+(?:numero|nº|n°|defronte|em frente|esquina|proximo|entre|tendo como|situad[oa]|localizad[oa]|com inicio|em toda|nas proximidades|trecho|em direcao|sentido|altura|ao lado|junto ao|bem como)\b|[,;.!?]|$)/i);
  if(!rua)continue;
  const nome=rua[2].trim().replace(/\s+/g," ");
  if(nome.split(" ").length>9||nome.length<3||/\b(?:e (?:rua|avenida)|com a (?:rua|avenida)|localizada|localizado|municipio|realizacao|sem denominacao)\b/.test(nome)||/^(?:ver|cons|dr|dra|prof|profa|eng|cel|dep|pres|gov|gen|cap|maj|sarg|st|sta)$/.test(nome))continue;
  const bairro=t.match(/\b(?:no |na |nos |nas )?((?:jardim|jd\.?|vila|bairro|parque|residencial|loteamento)\s+[a-z0-9][a-z0-9 -]{2,60}?)(?=[,;.!?]|$)/)?.[1].replace(/^jd\.? /,"jardim ")||"";
  const logradouro=rua[1]+" "+nome;
  const key=logradouro+"|"+servico+"|"+bairro;
  const g=grupos.get(key)||{logradouro,servico,bairro,itens:[]};
  if(!g.itens.some(x=>x.url===p.url))g.itens.push(p);
  grupos.set(key,g);
 }
 return [...grupos.values()].filter(g=>g.itens.length>=2).sort((a,b)=>b.itens.length-a.itens.length||a.logradouro.localeCompare(b.logradouro));
}
export type Compra={id:string;municipio_ibge_unidade:number;cnpj_orgao:string;orgao:string;objeto:string;publicado_em:string;valor_estimado:string|null;valor_homologado:string|null;url_documental:string;modalidade:string};
const ibge=(c:Cidade)=>c==="mirim"?3530805:3530706;
const quantidade=(s:unknown)=>typeof s==="string"&&/^\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(s)&&Number.isSafeInteger(Math.round(Number(s)*100))?Math.round(Number(s)*100):null;
export async function carregarCompras(c:Cidade){
 const d=await jsonFonte(c==="mirim"?"mogi-mirim/2026/pncp.json":"pncp/contratacoes_municipais.json") as {municipio_ibge:number;ano_publicacao:number;registros:Compra[];total_registros_historico:number;janelas_concluidas?:{inicio:string;fim:string}[];janela_ultima_consulta:{inicio:string;fim:string}};
 if(d.municipio_ibge!==ibge(c)||d.ano_publicacao!==2026||!Array.isArray(d.registros)||d.total_registros_historico!==d.registros.length||new Set(d.registros.map(x=>x.id)).size!==d.registros.length||!d.registros.every(x=>{const m=/^(\d{14})-\d-(\d+)\/(\d{4})$/.exec(x.id);return m&&x.municipio_ibge_unidade===ibge(c)&&m[1]===x.cnpj_orgao&&x.url_documental==="https://pncp.gov.br/app/editais/"+m[1]+"/"+m[3]+"/"+Number(m[2])&&typeof x.objeto==="string"&&typeof x.orgao==="string"&&typeof x.modalidade==="string"&&/^2026-\d{2}-\d{2}$/.test(x.publicado_em)&&(x.valor_estimado===null||quantidade(x.valor_estimado)!==null)&&(x.valor_homologado===null||quantidade(x.valor_homologado)!==null)}))throw Error("Catálogo inválido");
 return d;
}
export function compararCompras(registros:Compra[]){
 return registros.flatMap(x=>{const e=quantidade(x.valor_estimado),h=quantidade(x.valor_homologado);if(e===null||h===null||e<=0||h<=0)return [];const diferenca=h-e;return [{...x,estimado:e/100,homologado:h/100,diferenca:diferenca/100,percentual:diferenca/e*100}]});
}
type Linha={mes:number;orgao:string;tipo_original:string;quantidade_linhas:number;valor_somado_reais:string};
type Tce={municipio:string;exercicio:number;fonte:string;sha256_zip:string;quantidade_registros:number;agregados:Linha[]};
const cents=(s:string)=>Math.round(Number(s)*100);
export async function carregarPagamentos(c:Cidade){
 const d:Tce=await jsonFonte(c==="mirim"?"mogi-mirim/2026/tce.json":"financeiro/2026/resumo_zip.json");
 const fonte="https://transparencia.tce.sp.gov.br/sites/default/files/csv/despesas-mogi-"+c+"-2026.zip";
 if(d.municipio!==cidadeNome(c)||d.exercicio!==2026||d.fonte!==fonte||!Array.isArray(d.agregados)||d.agregados.length===0||!d.agregados.every(x=>Number.isInteger(x.mes)&&x.mes>=1&&x.mes<=12&&typeof x.orgao==="string"&&typeof x.tipo_original==="string"&&/^-?\d+\.\d{2}$/.test(x.valor_somado_reais)&&Number.isSafeInteger(cents(x.valor_somado_reais))&&Number.isSafeInteger(x.quantidade_linhas)&&x.quantidade_linhas>0)||new Set(d.agregados.map(x=>JSON.stringify([x.mes,x.orgao,x.tipo_original]))).size!==d.agregados.length||d.agregados.reduce((s,x)=>s+x.quantidade_linhas,0)!==d.quantidade_registros)throw Error("Arquivo inválido");
 let linhas=d.agregados.filter(x=>x.tipo_original==="Valor Pago");
 if(c==="guacu"){
  const validado=await jsonFonte("financeiro/2026/painel_validado.json");
  if(validado.municipio!==d.municipio||validado.ano!==2026||validado.sha256_zip!==d.sha256_zip||validado.registros_fonte!==d.quantidade_registros||validado.status!=="validado_automaticamente_com_ressalvas")throw Error("Resumos não reconciliados");
  const nomes=["PREFEITURA MUNICIPAL DE MOGI GUAÇU","HOSPITAL MUNICIPAL DR. TABAJARA RAMOS"];
  linhas=linhas.filter(x=>nomes.includes(x.orgao));
  for(const slug of ["prefeitura","hospital-municipal"]){const o=validado.orgaos[slug];const l=linhas.filter(x=>x.orgao===o.orgao);if(l.reduce((s,x)=>s+cents(x.valor_somado_reais),0)!==cents(o.eventos["Valor Pago"].valor_reais)||l.reduce((s,x)=>s+x.quantidade_linhas,0)!==o.eventos["Valor Pago"].quantidade_linhas)throw Error("Valores não reconciliados")}
 }
 return {linhas,fonte};
}
export function variacoes(linhas:Linha[]){
 const out:{orgao:string;mes:number;valor:number;mediana:number;percentual:number;anteriores:{mes:number;valor:number}[]}[]=[];
 for(const orgao of [...new Set(linhas.map(x=>x.orgao))]){
  const mapa=new Map(linhas.filter(x=>x.orgao===orgao).map(x=>[x.mes,cents(x.valor_somado_reais)/100]));
  for(const [mes,valor] of mapa){
   if(mes<4)continue;const anteriores=[mes-3,mes-2,mes-1].map(m=>({mes:m,valor:mapa.get(m)??NaN}));
   if(!anteriores.every(x=>Number.isFinite(x.valor)&&x.valor>0)||valor<0)continue;
   const mediana=anteriores.map(x=>x.valor).sort((a,b)=>a-b)[1];const percentual=(valor-mediana)/mediana*100;
   if(Math.abs(percentual)>=50&&Math.abs(valor-mediana)>=100000)out.push({orgao,mes,valor,mediana,percentual,anteriores});
  }
 }
 return out.sort((a,b)=>Math.abs(b.valor-b.mediana)-Math.abs(a.valor-a.mediana));
}
