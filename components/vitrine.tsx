import Link from "next/link";
import { destaques, reais, caminho, type Destaque } from "@/lib/vitrine";

export function Valores({item}:{item:Destaque}){
 return <dl className="vt-prices">
   <div><dt>Estimado</dt><dd>{reais(item.estimado)}</dd></div>
   <div><dt>Homologado</dt><dd>{reais(item.homologado)}</dd></div>
 </dl>;
}

export default function Vitrine(){
 if(!destaques.length)return null;
 return <section id="destaques" className="container vt">
  <h2>Em destaque</h2>
  <p>Compras de Mogi Guaçu · Valores do PNCP, sem confirmação de pagamento.</p>
  <div className="vt-grid">
   {destaques.map((x,i)=><Link href={caminho(x)} key={x.slug}>
     <small>{x.orgao} · {x.data}</small>
     <h3>{x.titulo}</h3>
     <Valores item={x}/>
     {i===0&&<p>{x.leitura}</p>}
     <strong>Entenda os valores ↗</strong>
   </Link>)}
  </div>
 </section>
}
