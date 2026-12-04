// Spanish for the README status tables of the two reharmonized packages (rh.json `status`), keyed by
// the English row as it stands. A row whose English changes falls back to English until it is translated.
export const STATUS_ES: Record<string, [string, string]> = {
  "**Seam gradient** Q1 − Q4 (B-2) | **passes:** −0.06, against +1.45 in the published series":
    ["**Gradiente de la costura** Q1 − Q4 (B-2)", "**pasa:** −0,06, frente a +1,45 en la serie publicada"],
  "**Agreement with census electrification change** | **unchanged:** 0.177 against 0.193":
    ["**Concordancia con el cambio censal de electrificación**", "**sin cambio:** 0,177 frente a 0,193"],
  "**2017 step, dimmest two fifths** (V-1) | **fails:** Q1 +0.42 against an ordinary range of −0.14 … +0.30; Q2 +0.25 against −0.13 … +0.24":
    ["**Salto de 2017, los dos quintos más tenues** (V-1)", "**falla:** Q1 +0,42 frente a un rango ordinario de −0,14 … +0,30; Q2 +0,25 frente a −0,13 … +0,24"],
  "**The emulator's own accuracy** (EM-1, EM-2, EM-4) | **fails:** median municipal error 0.17–0.20 log points, carried into the intervals":
    ["**La precisión del propio emulador** (EM-1, EM-2, EM-4)", "**falla:** error municipal mediano de 0,17–0,20 puntos log, que se traslada a los intervalos"],
  "**Pre-registered alternatives A and B** (forward operator) | **fail** the seam tests; built and reported, not published as products":
    ["**Alternativas prerregistradas A y B** (operador directo)", "**fallan** las pruebas de la costura; se construyeron y se informan, pero no se publican como productos"],
  "**v1.1: population-weighted mean,** seam (B-1pw, B-2pw) | **passes:** every fifth +0.04 or less, against +5.90 (Q1) in the published series. Weak by construction":
    ["**v1.1: media ponderada por población,** costura (B-1pw, B-2pw)", "**pasa:** cada quinto +0,04 o menos, frente a +5,90 (Q1) en la serie publicada. Débil por construcción"],
  "**v1.1: its link uncertainty** (LC-1pw, bar 85 %) | **fails:** 80 % coverage (64 % in Q1); widen its intervals":
    ["**v1.1: la incertidumbre de su enlace** (LC-1pw, umbral 85 %)", "**falla:** cobertura del 80 % (64 % en Q1); amplíe sus intervalos"],
  "**Switch by fifth,** total light (B-1) | **passes:** 2013→2014 changes +0.10 to +0.36, inside each fifth's range of one-year changes":
    ["**Cambio de sensor por quinto,** luz total (B-1)", "**pasa:** cambios 2013→2014 de +0,10 a +0,36, dentro del rango de cambios de un año de cada quinto"],
  "**Switch gradient** Q2 − Q5 (B-2) | **passes:** +0.23, against +0.97 in the published series":
    ["**Gradiente del cambio de sensor** Q2 − Q5 (B-2)", "**pasa:** +0,23, frente a +0,97 en la serie publicada"],
  "**National change at the switch** (B-3) | **passes:** +0.11, inside the national one-year range":
    ["**Cambio nacional en el cambio de sensor** (B-3)", "**pasa:** +0,11, dentro del rango nacional de cambios de un año"],
  "**Population-weighted mean:** B-1pw, B-2pw | **pass** (gradient −0.04 against +0.31 raw), but the raw series passes them too. B-1spw **fails** (Q3 +0.39 against +0.29); raw fails it in three fifths":
    ["**Media ponderada por población:** B-1pw, B-2pw", "**pasan** (gradiente −0,04 frente a +0,31 en la serie publicada), pero la serie publicada también las pasa. B-1spw **falla** (Q3 +0,39 frente a +0,29); la publicada la falla en tres quintos"],
  "**2017 change** (V-1d, reported) | **removed:** every fifth's 2016→2017 change is inside its other one-year changes; the step statistic is no longer identified":
    ["**Cambio de 2017** (V-1d, informada)", "**eliminado:** el cambio 2016→2017 de cada quinto está dentro de sus otros cambios de un año; el estadístico del salto ya no se identifica"],
  "**The emulator's accuracy** (EM-1 to EM-4) | **3 of 4 pass:** median municipal error 0.066–0.076. EM-2 fails on two of three tasks (Q2 +0.146, Q1 −0.126)":
    ["**La precisión del emulador** (EM-1 a EM-4)", "**3 de 4 pasan:** error municipal mediano de 0,066–0,076. EM-2 falla en dos de tres tareas (Q2 +0,146, Q1 −0,126)"],
  "**Agreement with census change** 2012→2024 | **no gain:** electricity −0.01 against +0.03; assets +0.09 against +0.09. Population-weighted, electricity falls from +0.13 to +0.03 (difference CI [−0.21, +0.01])":
    ["**Concordancia con el cambio censal** 2012→2024", "**sin mejora:** electricidad −0,01 frente a +0,03; bienes +0,09 frente a +0,09. Ponderada por población, la electricidad baja de +0,13 a +0,03 (IC de la diferencia [−0,21; +0,01])"],
  "**Seam by fifth** (pre-specified test B-1) | **passes:** 2011→2013 changes −0.04 … +0.10, all inside ordinary two-year ranges. Weak by construction: a link that sets every change to zero passes too (see below).":
    ["**Costura por quinto** (prueba preespecificada B-1)", "**pasa:** cambios 2011→2013 de −0,04 a +0,10, todos dentro de los rangos ordinarios de dos años. Débil por construcción: un enlace que pone en cero todos los cambios también la pasa (ver más abajo)."],
  "**Link uncertainty** (LC-1, bar 85 %) | **passes, narrowly, pooled:** 85.5 % coverage of nominal 95 % intervals on held-out tasks; 83 % at the link's two-year horizon and in a backtest of the published intervals. Too narrow: widen them (METHODS §11)":
    ["**Incertidumbre del enlace** (LC-1, umbral 85 %)", "**pasa, por poco, en conjunto:** cobertura del 85,5 % de los intervalos nominales del 95 % en tareas reservadas; 83 % en el horizonte de dos años del enlace y en una prueba retrospectiva de los intervalos publicados. Demasiado estrechos: amplíelos (METHODS §11)"],
  "**Agreement with census asset change**, 2001→2013 | **higher, not significant after correction:** partial r 0.247 against 0.146; 95 % CI of the difference [0.008, 0.200], Holm p 0.21; series that never cross the seam do as well":
    ["**Concordancia con el cambio censal de bienes del hogar**, 2001→2013", "**más alta, no significativa tras la corrección:** r parcial 0,247 frente a 0,146; IC del 95 % de la diferencia [0,008; 0,200], p de Holm 0,21; series que nunca cruzan la costura lo hacen igual de bien"],
  "**v1.1: check against Cheng et al.'s own Jan–Mar 2012** (CM-1) | **passes, within noise:** the emulator's median error 0.249 against persistence's 0.268 (95 % CI of the difference −0.059 … +0.007); r = 0.33":
    ["**v1.1: control con enero–marzo de 2012 de Cheng et al.** (CM-1)", "**pasa, dentro del ruido:** error mediano del emulador 0,249 frente a 0,268 de la persistencia (IC del 95 % de la diferencia −0,059 … +0,007); r = 0,33"],
  "**Switch by fifth, strict** (B-1s: derived-era range only) | **fails, narrowly:** Q3 +0.36 against a derived-era maximum of +0.35, because of the shrinkage step (the emulator alone gives +0.21). Q2, Q4 and Q5 pass":
    ["**Cambio por quinto, estricta** (B-1s: solo el rango de la era derivada)", "**falla, por poco:** Q3 +0,36 frente a un máximo de la era derivada de +0,35, por el paso de contracción (el emulador solo da +0,21). Q2, Q4 y Q5 pasan"],
  "**2009 repair** (TC-1) | **passes:** on three mimicked years, national error falls from −8 … −25 % to +0.2 … −5.6 %. Weak: no repair also passes in 2006":
    ["**Reparación de 2009** (TC-1)", "**pasa:** en tres años simulados, el error nacional baja de −8 … −25 % a +0,2 … −5,6 %. Débil: sin reparación también pasa en 2006"],
  "**Link uncertainty** (LC-1, NC-1, bar 85 %) | **pass, pooled:** 91 % (emulator) and 94 % (DMSP year noise) coverage of nominal 95 % intervals; too narrow in the dimmest fifths (79 %, 73 %) and heavy-tailed":
    ["**Incertidumbre del enlace** (LC-1, NC-1, umbral 85 %)", "**pasan, en conjunto:** cobertura del 91 % (emulador) y del 94 % (ruido anual de DMSP) de los intervalos nominales del 95 %; demasiado estrechos en los quintos más tenues (79 %, 73 %) y de colas pesadas"],
};
