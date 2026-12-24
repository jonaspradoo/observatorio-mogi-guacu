import { notFound } from "next/navigation";
import Link from "next/link";
import { SiteHeader, SiteFooter } from "@/components/site-shell";
import Compartilhar from "@/components/compartilhar-destaque";
import { Valores } from "@/components/vitrine";
import { destaques, caminho, legenda, site } from "@/lib/vitrine";

type Props={params:Promise<{slug:string}>};
export function generateStaticParams(){return destaques.length ? destaques.map(({slug})=>({slug})) : [{slug:"sem-publicacoes"}]}
async function ler({params}:Props){
 const {slug}=await params;
 const item=destaques.find(x=>x.slug===slug);
 if(!item)notFound();
 return item;
}
export async function generateMetadata(props:Props){
 const x=await ler(props);
 const url=site+caminho(x);
 return {title:x.titulo+" | Observatório Mogi Guaçu",description:legenda(x),
  openGraph:{type:"article",url,title:x.titulo,description:legenda(x),images:[{url:url+"/imagem/link",width:1200,height:630,alt:legenda(x)}]}};
}
export default async function Noticia(props:Props){
 const x=await ler(props);
 return <><SiteHeader/><main className="container vt vt-detail" id="conteudo">
   <Link href="/#destaques">← Outros destaques</Link>
   <article>
    <p>{x.orgao} · Publicação no PNCP em {x.data}</p>
    <h1>{x.titulo}</h1>
    <Valores item={x}/>
    <p>{x.leitura}</p>
    <h2>O que falta conferir?</h2>
    <p>{x.verificar}</p>
    <p>O valor homologado registra o resultado da contratação. A diferença em relação à estimativa, por si só, não comprova economia, pagamento ou irregularidade.</p>
    <a href={x.fonte} target="_blank" rel="noreferrer">{x.modalidade} · Processo {x.processo} · Abrir no PNCP ↗</a>
   </article>
   <Compartilhar item={x}/>
 </main><SiteFooter/></>
}
