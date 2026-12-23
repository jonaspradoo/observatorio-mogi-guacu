"use client";

import { useEffect, useState } from "react";
import {
  estimarSubsidosCentavos,
  formatarCentavos,
  REMUNERACAO_VEREADORES as dados,
} from "@/lib/subsidios";

export default function ContadorSubsidios() {
  const [centavos, setCentavos] = useState<number | null>(null);
  const [compartilhado, setCompartilhado] = useState(false);

  useEffect(() => {
    const atualizar = () => setCentavos(estimarSubsidosCentavos(Date.now()));
    atualizar();
    const reduzMovimento = window.matchMedia("(prefers-reduced-motion: reduce)");
    const intervalo = window.setInterval(atualizar, reduzMovimento.matches ? 5000 : 150);
    return () => window.clearInterval(intervalo);
  }, []);

  async function compartilhar() {
    const url = window.location.origin + "/#subsidios";
    const text = "Quanto representam os subsídios dos vereadores de Mogi Guaçu em 2026? Veja a estimativa e as fontes oficiais.";
    try {
      if (navigator.share) {
        await navigator.share({ title: "Observatório Mogi Guaçu — subsídios", text, url });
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
        <p className="eyebrow">De olho nos recursos públicos</p>
        <span className="salary-year">Exercício {dados.ano}</span>
      </div>
      <h2 id="titulo-subsidios">Quanto representam os subsídios dos vereadores?</h2>
      <p className="salary-description">
        Projeção acumulada dos subsídios brutos dos {dados.quantidade} vereadores de Mogi Guaçu desde 1º de janeiro de 2026.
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
            A Câmara informa {dados.quantidade} vereadores e subsídio mensal bruto de
            {" "}{formatarCentavos(dados.valorMensalCentavos)} por vereador em 2026. Multiplicamos
            esses valores por 12 meses e distribuímos o resultado proporcionalmente pelos
            segundos do ano. O contador cresce na tela para ilustrar essa projeção,
            não para representar a data de pagamento das folhas.
          </p>
          <p>
            Não inclui possíveis descontos por faltas, afastamentos, alterações
            remuneratórias, 13º salário, férias, encargos ou custos de gabinetes.
            Portanto, não é uma conciliação com a folha efetivamente paga.
          </p>
          <div className="salary-sources">
            <a href={dados.fonteUrl} target="_blank" rel="noopener noreferrer">Panorama oficial da Câmara ↗</a>
            <a href={dados.fonteNormativaUrl} target="_blank" rel="noopener noreferrer">Resolução nº 325/2023 ↗</a>
          </div>
        </div>
      </details>
    </section>
  );
}
