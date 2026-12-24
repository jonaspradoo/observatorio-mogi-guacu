"use client";

import { useEffect, useState } from "react";
import {
  estimarSubsidosCentavos,
  formatarCentavos,
  REMUNERACAO_VEREADORES,
} from "@/lib/subsidios";

const mirimDados={ano:2026,quantidade:17,valorMensalCentavos:891100,meses:12,inicioMs:Date.UTC(2026,0,1),fimMs:Date.UTC(2027,0,1),fonteUrl:"https://www.mogimirim.sp.gov.br/uploads/jornal/51414/2OKSlqQqXf2JImDXdFwD6SuNap2EXTKI.pdf#page=3",fonteNormativaUrl:"https://www.mogimirim.sp.gov.br/legislacao/view/14198/lei-n-66782023"};
export default function ContadorSubsidios({cidade="guacu"}:{cidade?:"guacu"|"mirim"}) {
  const mirim=cidade==="mirim", dados=mirim?mirimDados:REMUNERACAO_VEREADORES;
  const nome=mirim?"Mogi Mirim":"Mogi Guaçu";
  const [centavos, setCentavos] = useState<number | null>(null);
  const [compartilhado, setCompartilhado] = useState(false);

  useEffect(() => {
    const atualizar = () => setCentavos(mirim?Math.floor((16*891100+1158430)*12*Math.max(0,Math.min(1,(Date.now()-mirimDados.inicioMs)/(mirimDados.fimMs-mirimDados.inicioMs)))):estimarSubsidosCentavos(Date.now()));
    atualizar();
    const reduzMovimento = window.matchMedia("(prefers-reduced-motion: reduce)");
    const intervalo = window.setInterval(atualizar, reduzMovimento.matches ? 5000 : 150);
    return () => window.clearInterval(intervalo);
  }, [mirim]);

  async function compartilhar() {
    const url = window.location.origin + (mirim?"/mogi-mirim#subsidios":"/#subsidios");
    const text = "Quanto representam os subsídios dos vereadores de "+nome+" em 2026? Veja a estimativa e as fontes oficiais.";
    try {
      if (navigator.share) {
        await navigator.share({ title: "Observatório "+nome+" — subsídios", text, url });
      } else if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(url);
        setCompartilhado(true);
      } else {
        window.prompt("Copie o endereço desta página:", url);
      }
    } catch (error) {
      if (error instanceof Error && error.name === "AbortError") return;
      setCompartilhado(false);
    }
  }

  return (
    <section className="container salary-section" id="subsidios" aria-labelledby="titulo-subsidios">
      <div className="salary-topline">
        <p className="eyebrow">O contador da cidade</p>
        <span className="salary-year">Exercício {dados.ano}</span>
      </div>
      <h2 id="titulo-subsidios">Quanto somam os subsídios dos vereadores?</h2>
      <p className="salary-description">
        Uma estimativa dos subsídios brutos dos {dados.quantidade} vereadores, acumulada desde 1º de janeiro de 2026.
      </p>
      <div className="salary-value" aria-label="Valor estimado acumulado de subsídios">
        {centavos === null ? "Calculando…" : formatarCentavos(centavos)}
      </div>
      <div className="salary-bottomline">
        <span className="salary-disclaimer">
          <span className="salary-dot" aria-hidden="true" />
          Estimativa linear, atualizada na tela — <strong>não é dinheiro pago em tempo real.</strong>
        </span>
        <button type="button" onClick={compartilhar} className="salary-share">
          {compartilhado ? "Link copiado" : "Compartilhar"} <span aria-hidden="true">↗</span>
        </button>
      </div>
      <details className="salary-explanation">
        <summary>De onde vem esse número?</summary>
        <div className="salary-explanation-content">
          <p>
            {mirim?<>A publicação oficial de abril de 2026 informa 16 vereadores com subsídio de {formatarCentavos(891100)} e a Presidência com {formatarCentavos(1158430)}, referentes a dezembro de 2025. A projeção de 2026 usa essa referência sem pressupor reajustes ou pagamentos efetivos.</>:<>A Câmara informa {dados.quantidade} vereadores e subsídio mensal bruto de
            {" "}{formatarCentavos(dados.valorMensalCentavos)} por vereador em 2026. Multiplicamos
            esses valores por 12 meses e distribuímos o resultado proporcionalmente pelos
            segundos do ano. O contador cresce na tela para ilustrar essa projeção,
            não para representar a data de pagamento das folhas.</>}
          </p>
          <p>
            Não inclui possíveis descontos por faltas, afastamentos, alterações
            remuneratórias, 13º salário, férias, encargos ou custos de gabinetes.
            Portanto, não é uma conciliação com a folha efetivamente paga.
          </p>
          <div className="salary-sources">
            <a href={dados.fonteUrl} target="_blank" rel="noopener noreferrer">{mirim?"Tabela oficial publicada em abril de 2026":"Panorama oficial da Câmara"} ↗</a>
            <a href={dados.fonteNormativaUrl} target="_blank" rel="noopener noreferrer">{mirim?"Lei 6.678/2023":"Resolução nº 325/2023"} ↗</a>
          </div>
        </div>
      </details>
    </section>
  );
}
