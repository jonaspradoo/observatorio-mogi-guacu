export type MateriaMirim={url:string;titulo:string;texto:string;autores:string[];coautores:string[]};
export type VotoMirim={url:string;titulo:string;texto:string;fase:string;modalidade:string;resultado:string;totais:Record<string,number>;votos:Record<string,string>};
export type SessaoMirim={url:string;titulo:string;data:string;presenca:Record<string,string>|null;materias:MateriaMirim[];votacoes:VotoMirim[]};
export type MandatosMirim={schema:number;municipio_ibge:number;ano:number;fonte:string;consultado_em:string;total_catalogo:number;pendentes:string[];sessoes:SessaoMirim[]};
export const normalNome=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim().replace(/\s+/g," ");
export function chaveNome(s:string){
  const n=normalNome(s);return n==="marcio dener coran"?"sargento coran":n;
}
const pessoa=(s:string,nome:string)=>chaveNome(s)===chaveNome(nome);
const urlSessao=(url:string)=>/^https:\/\/mogimirim\.siscam\.com\.br\/Sessoes\/Sessao\/\d+$/i.test(url);
const urlDoc=(url:string)=>/^https:\/\/mogimirim\.siscam\.com\.br\/Documentos\/Documento\/\d+$/i.test(url);
const texto=(a:unknown):a is string=>typeof a==="string";
const registro=(a:unknown):a is Record<string,string>=>!!a&&typeof a==="object"&&!Array.isArray(a)&&Object.values(a).every(texto);
const nomes=(a:unknown):a is string[]=>Array.isArray(a)&&a.every(texto);
export function validarMandatos(d:MandatosMirim):boolean{
  return d.schema===1&&d.municipio_ibge===3530805&&d.ano===2026&&d.fonte==="https://mogimirim.siscam.com.br/sessoes"&&Number.isSafeInteger(d.total_catalogo)&&Array.isArray(d.sessoes)&&d.sessoes.length>0&&d.sessoes.length<=d.total_catalogo&&new Set(d.sessoes.map(x=>x.url)).size===d.sessoes.length&&nomes(d.pendentes)&&d.sessoes.every(s=>urlSessao(s.url)&&texto(s.titulo)&&/^2026-\d{2}-\d{2}$/.test(s.data)&&(s.presenca===null||registro(s.presenca))&&Array.isArray(s.materias)&&s.materias.every(m=>urlDoc(m.url)&&texto(m.titulo)&&texto(m.texto)&&nomes(m.autores)&&nomes(m.coautores))&&Array.isArray(s.votacoes)&&s.votacoes.every(v=>urlDoc(v.url)&&texto(v.titulo)&&texto(v.texto)&&texto(v.modalidade)&&texto(v.resultado)&&texto(v.fase)&&v.totais&&Object.values(v.totais).every(n=>Number.isSafeInteger(n)&&n>=0)&&registro(v.votos)));
}
export function materiasUnicas(sessoes:SessaoMirim[]){
  const map=new Map<string,MateriaMirim & {data:string;sessao:string}>();
  for(const s of [...sessoes].sort((a,b)=>a.data.localeCompare(b.data)))for(const m of s.materias){
    const anterior=map.get(m.url);
    if(!anterior)map.set(m.url,{...m,data:s.data,sessao:s.url});
    else{anterior.autores=[...new Set([...anterior.autores,...m.autores])];anterior.coautores=[...new Set([...anterior.coautores,...m.coautores])];}
  }
  return [...map.values()].sort((a,b)=>b.data.localeCompare(a.data));
}
export function estatisticas(d:MandatosMirim,nome:string){
  const materias=materiasUnicas(d.sessoes).filter(m=>[...m.autores,...m.coautores].some(n=>pessoa(n,nome)));
  const presencas=d.sessoes.map(s=>Object.entries(s.presenca||{}).find(([n])=>pessoa(n,nome))?.[1]).filter(Boolean);
  const votos=d.sessoes.flatMap(s=>s.votacoes.filter(v=>normalNome(v.modalidade).includes("nominal")).map(v=>({...v,data:s.data,sessao:s.url,voto:Object.entries(v.votos).find(([n])=>pessoa(n,nome))?.[1]}))).filter(v=>v.voto);
  return {materias,presencas,votos,indicacoes:materias.filter(m=>normalNome(m.titulo).startsWith("indicacao")).length,projetos:materias.filter(m=>normalNome(m.titulo).startsWith("projeto")).length,requerimentos:materias.filter(m=>normalNome(m.titulo).startsWith("requerimento")).length,presentes:presencas.filter(p=>p==="Presentes").length,ausentes:presencas.filter(p=>p==="Ausentes").length};
}
