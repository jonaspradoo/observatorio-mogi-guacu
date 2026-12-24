import itens from "./destaques.json";

export type Destaque = {slug:string;titulo:string;leitura:string;verificar:string;orgao:string;data:string;fonte:string;processo:string;modalidade:string;estimado:number;homologado:number;aprovado:boolean};
export const destaques = (itens as Destaque[]).filter(x=>x.aprovado);
export const reais = (valor:number)=>valor.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
export const caminho = (x:Destaque)=>"/destaques/"+x.slug;
export const site = "https://observatorio-mogi-guacu.vercel.app";
export const legenda = (x:Destaque)=>x.orgao+" · "+x.titulo+". Estimado em "+reais(x.estimado)+" e homologado por "+reais(x.homologado)+". Esses valores não comprovam pagamento ou irregularidade.";
