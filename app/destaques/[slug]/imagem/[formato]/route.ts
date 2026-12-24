import { ImageResponse } from "next/og";
import { createElement as h } from "react";
import { destaques, reais } from "@/lib/vitrine";

export async function GET(_request:Request,{params}:{params:Promise<{slug:string;formato:string}>}){
 const {slug,formato}=await params;
 const x=destaques.find(d=>d.slug===slug);
 if(!x||!["link","story","feed"].includes(formato))return new Response(null,{status:404});
 const link=formato==="link", story=formato==="story";
 const width=link?1200:1080, height=link?630:story?1920:1350;
 const navy="#192840",lime="#e8f47b";
 const linha=(texto:string,size:number,color="white",peso=400)=>h("div",{style:{display:"flex",fontSize:size,color,fontWeight:peso,lineHeight:1.12}},texto);
 const valor=(nome:string,v:number)=>h("div",{style:{display:"flex",flexDirection:"column",gap:10}},linha(nome,link?28:36),linha(reais(v),link?52:82,lime,700));
 return new ImageResponse(h("div",{style:{background:navy,display:"flex",flexDirection:"column",width:"100%",height:"100%",padding:link?"46px 58px":story?"260px 76px":"92px 76px",justifyContent:"space-between"}},
  linha("Observatório Mogi Guaçu",link?30:42,lime,700),
  linha(x.orgao+" · PNCP · "+x.data,link?27:34),
  linha(x.titulo,link?54:76,"white",700),
  h("div",{style:{display:"flex",flexDirection:link?"row":"column",gap:link?82:44}},valor("Estimado",x.estimado),valor("Homologado",x.homologado)),
  linha("Os valores não comprovam pagamento ou irregularidade.",link?25:34),
  linha("Processo "+x.processo+" · observatorio-mogi-guacu.vercel.app",link?23:28)
 ),{width,height,headers:{"Cache-Control":"public, max-age=3600"}});
}
