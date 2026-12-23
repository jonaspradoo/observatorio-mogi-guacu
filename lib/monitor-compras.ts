export type Compra = {
 id:string; orgao:string; cnpj_orgao:string; objeto:string; numero_compra:string;
 processo:string; modalidade:string; modalidade_id:number; publicado_em:string;
 valor_estimado:string|null; valor_homologado:string|null; situacao_informada:string;
 url_documental:string; inicio?:string; fim?:string; conferido?:string;
 mudancas?:{quando:string; campo:string; antes:string; depois:string}[];
};
type Aviso={titulo:string; texto:string; url:string; data:string};
export type Monitor={registros:Compra[];avisos:Aviso[];municipal?:string;consulta?:string;falhas?:string[]};
const base="https://raw.githubusercontent.com/jonaspradoo/observatorio-mogi-guacu/dados-coletados/dados/pncp/";
export const nomes:Record<string,string>={"45301264000113":"Prefeitura","59015438000196":"Hospital Municipal","52742236000105":"Fundação Educacional Guaçuana","48198725000162":"Câmara Municipal","46255196000166":"SAMAE"};
export const br=(s:string)=>s.slice(0,10).split("-").reverse().join("/")+(s.length>10?" às "+s.slice(11,16):"");
export const dinheiro=(v:string|null)=>Number(v)>0?Number(v).toLocaleString("pt-BR",{style:"currency",currency:"BRL"}):"Sem valor positivo informado";
export const limpar=(s:string)=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
export const grupo=(x:Compra)=>[8,9].includes(x.modalidade_id)?"Contratação direta":[1,2,3,4,5,6,7,13].includes(x.modalidade_id)?"Licitação":"Outros procedimentos";
function validar(x:Compra){
 const m=/^(\d{14})-\d-(\d+)\/(\d{4})$/.exec(x.id);
 return m&&m[1]===x.cnpj_orgao&&x.url_documental==="https://pncp.gov.br/app/editais/"+m[1]+"/"+m[3]+"/"+Number(m[2]);
}

export const campos:Record<string,string>={inicio:"Abertura",fim:"Prazo",valor_estimado:"Estimativa",valor_homologado:"Homologação",situacao_informada:"Situação",objeto:"Objeto"};
export function exibir(k:string,v:string){
 if(!v)return "Não informado";
 if(k.startsWith("valor"))return dinheiro(v);
 return k==="inicio"||k==="fim"?br(v):v;
}
export function aberto(x:Compra,agora:number){
 return x.situacao_informada==="Divulgada no PNCP" && !Number(x.valor_homologado) &&
 !!x.inicio && !!x.fim && Date.parse(x.inicio)<=agora && Date.parse(x.fim)>agora;
}
export async function baixar(nome:string){
 const r=await fetch(base+nome);
 if(!r.ok)throw Error();
 const dados:Monitor=await r.json();
 if(!dados.registros.length||!dados.registros.every(validar))throw Error();
 return dados;
}

export function carregarMonitor(){
 return baixar("monitor.json").catch(async()=>({...await baixar("contratacoes_municipais.json"),avisos:[],falhas:["PNCP"]}));
}
