"use client";

import { useState } from "react";
import { type Destaque, caminho, legenda, site } from "@/lib/vitrine";

export default function Compartilhar({item}:{item:Destaque}){
 const [aviso,retorno]=useState("");
 const url=site+caminho(item);
 const texto=legenda(item);
 async function compartilhar(){
   try{
     if(navigator.share) await navigator.share({title:item.titulo,text:texto,url});
     else { await navigator.clipboard.writeText(texto+" "+url);retorno("Texto e link copiados."); }
   }catch(e){
     if((e as Error).name!=="AbortError")retorno("Copie o endereço desta página para compartilhar.");
   }
 }
 return <div className="vt-share">
   <button onClick={compartilhar}>Compartilhar ↗</button>
   <a href={"https://wa.me/?text="+encodeURIComponent(texto+" "+url)} target="_blank" rel="noreferrer">WhatsApp</a>
   <a download={item.slug+"-feed.png"} href={caminho(item)+"/imagem/feed"}>Baixar feed ↓</a>
   <a download={item.slug+"-story.png"} href={caminho(item)+"/imagem/story"}>Baixar story ↓</a>
   <span role="status">{aviso}</span>
 </div>
}
