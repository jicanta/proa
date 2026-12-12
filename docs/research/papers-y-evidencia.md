# Papers y evidencia: agente proactivo para inversores principiantes

Investigación hecha el 12/12/2026, durante la HackaIOL. Solo se incluyen datos que encontramos en una fuente con URL.
Cuando un número viene de un resumen secundario (prensa o reseña) y no del paper original, lo marcamos **[verificar]**.
Esos números no conviene ponerlos en un slide sin abrir antes la fuente primaria.

---

## Datos para el pitch

- **Argentina: puesto 37 de 39** en educación financiera (puntaje 11,5) y **último entre 6 países de la región** (BCRA-CAF 2017).
- **Solo el 8% de los argentinos** respondió bien las preguntas de interés simple y compuesto; apenas **1 de cada 5** pudo calcular un porcentaje (BCRA-CAF 2017).
- Paradoja argentina: el **91% entiende qué es la inflación**, pero solo el **69%** sabe aplicarla a la pérdida de poder adquisitivo y solo el **59%** entiende la diversificación (BCRA-CAF 2017).
- Solo el **31%** podría cubrir un gasto imprevisto equivalente a un mes de ingreso sin pedir prestado (BCRA-CAF 2017).
- En el mundo, **1 de cada 3 adultos** tiene alfabetización financiera básica (S&P Global FinLit Survey, 150.000 personas en más de 140 países; Klapper y Lusardi 2020).
- Inflación de **117,8% en 2024 y 211,4% en 2023** (INDEC): la plata quieta pierde valor muy rápido.
- Los hogares que más operan ganaron **11,4% anual, contra 17,9% del mercado** (Barber y Odean 2000, 66.465 hogares).
- Los recordatorios por SMS aumentaron el ahorro un **6%**, y un **16%** cuando mencionaban la meta concreta (Karlan et al., Management Science 2016).
- Save More Tomorrow: la tasa de ahorro pasó de **3,5% a 13,6%** en unos 4 años con un empujón bien diseñado (Thaler y Benartzi, JPE 2004).
- Con un robo-advisor, el efecto disposición, la persecución de tendencias y el *rank effect* **bajan**, y los inversores poco diversificados **reducen volatilidad y mejoran retornos** (D'Acunto, Prabhala y Rossi, RFS 2019).
- Con asesoramiento, la tenencia de cash y money market bajó **de 22% a 1%** del portafolio. Los que más ganan son los **menos experimentados y los que tenían mucho cash** (Rossi y Utkus, NBER).
- Entre **80% y 90%** de los usuarios prefirió un asistente proactivo antes que un chat reactivo, y se completaron **12–18% más tareas** (Chen et al., CHI 2025) **[verificar]**.
- Riesgo que cubrimos con guardrails: los LLM de uso general **aumentan el riesgo de cartera en las 5 dimensiones medidas** y el debiasing lo corrige solo en parte (Winder et al., PLOS ONE 2025).

---

## 1. La brecha de educación financiera

**BCRA y CAF (2017). *Encuesta de Medición de Capacidades Financieras en Argentina*.** 1.224 entrevistas cara a cara, margen de error ±2,8%.
- URL: https://www.bcra.gob.ar/archivos/Pdfs/BCRAyVos/Encuesta%20de%20Medici%C3%B3n%20de%20Capacidades%20Financieras%20en%20Argentina%20-%20BCRA-CAF%20(2017).pdf (página de la encuesta: https://www.bcra.gob.ar/encuesta-de-medicion-de-capacidades-financieras/)
- Puntaje de conocimiento: 4,0, por debajo de la referencia de 5 (puesto 31 de 39). Comportamiento: 4,5, con solo 27% por encima del umbral (puesto 36 de 39). Educación financiera total: 11,5 (puesto 37 de 39).
- Respuestas correctas: inflación 91%, inflación aplicada al poder adquisitivo 69%, riesgo y rentabilidad 68%, diversificación 59%, interés compuesto 37%, interés simple y compuesto a la vez 8%, división 60%.
- Solo el 29% ahorró en los últimos 12 meses y el 70% tuvo problemas para cubrir sus gastos en el último año. Es la única edición que publica el BCRA; no encontramos una medición nacional más nueva.
- **Cómo lo usamos:** el usuario argentino entiende la inflación pero no sabe defenderse de ella (interés compuesto, diversificación). El agente explica justo ese tramo.

**Klapper, L. y Lusardi, A. (2020). "Financial literacy and financial resilience: Evidence from around the world". *Financial Management*.** Se basa en el S&P Global FinLit Survey (2014), hecho con Gallup y el Banco Mundial.
- URL: https://gflec.org/wp-content/uploads/2015/11/ALPrez.pdf ; https://www.weforum.org/stories/2015/11/how-financially-literate-is-your-country/
- El 33% de los adultos del mundo es financieramente alfabetizado, es decir, responde bien al menos 3 de 4 preguntas (inflación, interés, riesgo, diversificación).
- Según Infobae (2016), Argentina queda por debajo de ese promedio mundial. No pudimos verificar el porcentaje exacto: https://www.infobae.com/2016/01/19/1784039-el-70-los-argentinos-respondio-mal-este-test-finanzas-basicas/ **[verificar]**
- **Cómo lo usamos:** el problema es global y estructural, así que el mercado posible es enorme.

**Lusardi, A. y Mitchell, O. S. (2014). "The Economic Importance of Financial Literacy: Theory and Evidence". *Journal of Economic Literature* 52(1): 5–44.**
- URL: https://www.nber.org/papers/w18952
- Origen de las "Big Three" (interés, inflación, diversificación), creadas para la Health and Retirement Study 2004. En varios países, alrededor del 30% responde bien las tres (dato vía reseña en Springer: https://link.springer.com/doi/10.1186/s41937-019-0027-5).
- **Cómo lo usamos:** es el marco académico estándar. Las tres preguntas pueden servir como mini diagnóstico durante el onboarding.

**OECD/INFE (2023). *International Survey of Adult Financial Literacy*.** 39 países y economías, publicado el 14/12/2023.
- URL: https://www.oecd.org/en/publications/oecd-infe-2023-international-survey-of-adult-financial-literacy_56003a32-en.html
- Un resumen secundario da un puntaje promedio de 60/100 contra un objetivo mínimo de 70/100. No pudimos abrir el PDF (403). **[verificar]**
- **Cómo lo usamos:** es la referencia internacional. Si citamos el 60 vs 70, antes hay que confirmarlo en el PDF.

**INDEC, inflación 2024: 117,8% anual (2023: 211,4%).**
- URL: https://chequeado.com/el-explicador/la-inflacion-de-2024-fue-del-1178-casi-la-mitad-que-en-2023/
- **Cómo lo usamos:** justifica la alerta proactiva "tenés pesos parados perdiendo poder adquisitivo" (cash drag).

---

## 2. Sesgos del inversor minorista que el agente puede contrarrestar

**Odean, T. (1998). "Are Investors Reluctant to Realize Their Losses?". *Journal of Finance* 53(5): 1775–1798.**
- URL: https://faculty.haas.berkeley.edu/odean/papers/disposition/disposition.html
- Con datos de 10.000 cuentas de un broker de descuento, encuentra una fuerte preferencia por vender las ganadoras y quedarse con las perdedoras (efecto disposición). No verificamos los ratios PGR/PLR.
- **Cómo lo usamos:** el agente detecta cuando el usuario vende una ganadora y retiene una perdedora, y le explica el sesgo antes de que confirme.

**Barber, B. y Odean, T. (2000). "Trading Is Hazardous to Your Wealth". *Journal of Finance* 55(2): 773–806.**
- URL: https://faculty.haas.berkeley.edu/odean/papers/returns/returns.html ; https://ideas.repec.org/a/bla/jfinan/v55y2000i2p773-806.html
- 66.465 hogares entre 1991 y 1996. Los que más operan ganaron 11,4% anual, el hogar promedio 16,4% y el mercado 17,9%. Los autores lo atribuyen al exceso de confianza.
- **Cómo lo usamos:** guardrail contra el overtrading. Si el usuario opera mucho, el agente le muestra cuánto le cuestan las comisiones y la rotación.

**Madrian, B. y Shea, D. (2001). "The Power of Suggestion: Inertia in 401(k) Participation and Savings Behavior". *QJE* 116(4).**
- URL: https://www.nber.org/papers/w7682
- La adhesión automática subió mucho la participación, y la gente se quedó en la tasa y el fondo por defecto. Es la evidencia clásica de inercia y defaults.
- **Cómo lo usamos:** la inercia existe y es poderosa. Un agente proactivo la usa a favor del usuario en vez de esperar a que pregunte.

---

## 3. Los nudges y recordatorios cambian conductas

**Karlan, D., McConnell, M., Mullainathan, S. y Zinman, J. (2016). "Getting to the Top of Mind: How Reminders Increase Saving". *Management Science*.** También es NBER WP 16205.
- URL: https://www.nber.org/papers/w16205 ; https://www.nber.org/bah/2010no3/do-reminders-increase-saving
- Tres experimentos de campo (Filipinas, Bolivia y Perú), con SMS o cartas. Quienes recibieron recordatorios ahorraron un 6% más y tuvieron 3 puntos porcentuales más de probabilidad de llegar a su meta.
- Los recordatorios que mencionaban la meta concreta subieron el ahorro un 16%; los genéricos no tuvieron efecto.
- **Cómo lo usamos:** clave para el diseño. Los mensajes proactivos tienen que ser específicos y contextuales ("tu objetivo X", "tu posición Y"), no genéricos.

**Thaler, R. y Benartzi, S. (2004). "Save More Tomorrow". *Journal of Political Economy* 112(S1): S164–S187.**
- URL: https://www.chicagobooth.edu/research/rustandy/social-impact-research/research-papers/2004/save-more-tomorrow-using-behavioral-economics-to-increase-employee-saving
- La tasa de ahorro de los adherentes subió de 3,5% a 13,6% en cuatro aumentos de sueldo. Advertencia: el Departamento de Trabajo de EE.UU. (CLEAR) señala sesgo de autoselección (https://clear.dol.gov/study/save-more-tomorrow%E2%84%A2-using-behavioral-economics-increase-employee-saving-thaler-benartzi-2004).
- **Cómo lo usamos:** proponer compromisos a futuro ("cuando cobres, ¿invertimos el X%?") en vez de decisiones grandes ahora.

**Contraevidencia: las notificaciones push de los brokers pueden empeorar la conducta.**
- FCA (Reino Unido, 2024), experimento con apps de trading: las push y los sorteos aumentaron la proporción de operaciones riesgosas un 8% y un 6%. https://www.fca.org.uk/publication/research-notes/research-note-digital-engagement-practices-trading-apps-experiment.pdf
- Arnold, Pelster y Subrahmanyam: las push de un broker de CFD aumentan la toma de riesgo, sobre todo en inversores jóvenes y con menos experiencia. https://www.jbs.cam.ac.uk/wp-content/uploads/2020/08/2020-06-conference-paper-arnold-pelster-subrahmanyam.pdf
- **Cómo lo usamos:** es nuestro diferencial. La proactividad apunta al bienestar del usuario, no al engagement ni al volumen operado. Por diseño, el agente nunca empuja a operar más.

---

## 4. Robo-advisors e inversores novatos

**D'Acunto, F., Prabhala, N. y Rossi, A. (2019). "The Promises and Pitfalls of Robo-Advising". *Review of Financial Studies* 32(5): 1983–2020.**
- URL: https://ideas.repec.org/a/oup/rfinst/v32y2019i5p1983-2020..html (PDF: https://www.cesifo.org/DocDL/cesifo1_wp6907.pdf)
- Optimizador automático de un broker en India. Los inversores poco diversificados pasaron a tener más acciones, menos volatilidad y mejores retornos.
- Bajan el efecto disposición, la persecución de tendencias y el rank effect, aunque no desaparecen. En quienes ya tenían más de 10 acciones casi no hay beneficio y aumenta la operatoria.
- **Cómo lo usamos:** la automatización ayuda justo al perfil novato o poco diversificado, que es nuestro usuario objetivo.

**Rossi, A. y Utkus, S. "Who Benefits from Robo-advising? Evidence from Machine Learning".** Working paper presentado en NBER y ABFER.
- URL: https://conference.nber.org/conf_papers/f145218.pdf
- En un robo-advisor híbrido de EE.UU., los bonos pasaron de 24% a 40% y el cash más money market bajó de 22% a 1%.
- Los más beneficiados son los que tenían poca experiencia, mucho cash o alta operatoria previa.
- **Cómo lo usamos:** respalda la alerta de cash parado y confirma que el principiante es quien más gana con el asesoramiento.

---

## 5. LLMs para asesoramiento financiero: riesgos y regulación

**Winder, P., Hildebrand, C. y Hartmann, J. (2025). "Biased echoes: Large language models reinforce investment biases and increase portfolio risks of private investors". *PLOS ONE* 20(6).**
- URL: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0325459 ; nota de prensa: https://www.unisg.ch/en/newsroom/be-careful-financial-advice-from-ai-comes-with-risks/
- ChatGPT, Gemini y Copilot aumentaron el riesgo en 5 dimensiones: concentración geográfica, concentración sectorial, persecución de tendencias, gestión activa y costos. El debiasing lo mitiga solo en parte.
- **Cómo lo usamos:** por esto no usamos un LLM "suelto". Ponemos reglas determinísticas (diversificación, costos, perfil de riesgo) por encima del modelo.

**Hean, O., Saha, U. y Saha, B. (2024). "Can AI Help with Your Personal Finances?". arXiv:2412.19784.**
- URL: https://arxiv.org/abs/2412.19784
- ChatGPT, Gemini, Claude y Llama aciertan alrededor del 70% en promedio en preguntas de finanzas personales y fallan más en las consultas complejas.
- **Cómo lo usamos:** el LLM explica y conversa, pero los números (precios, tenencias, cálculos) salen del MCP de IOL, no del modelo.

**ESMA (30/05/2024). *Public Statement on AI and investment services*.** Guía dirigida a firmas bajo MiFID II.
- URL: https://www.esma.europa.eu/sites/default/files/2024-05/ESMA35-335435667-5924__Public_Statement_on_AI_and_investment_services.pdf
- Advierte que las alucinaciones pueden producir resultados erróneos en asesoramiento y gestión de carteras, y que la firma sigue siendo responsable.

**ESMA (25/03/2025). *Warning on the use of AI for investing*.** Advertencia dirigida a inversores.
- URL: https://www.esma.europa.eu/sites/default/files/2025-03/ESMA_Warning_on_the_use_of_AI_-_EN.pdf
- Las herramientas públicas de IA pueden dar consejos inexactos o engañosos, causar pérdidas significativas, y no están obligadas a actuar en tu interés.
- **Cómo lo usamos:** guardrails que mostramos en la demo: el agente explica y propone pero no ejecuta sin confirmación, cita la fuente de cada dato y deriva lo complejo a un asesor de IOL.

**SEC: propuesta sobre *Predictive Data Analytics* (2023), retirada el 12/06/2025.**
- URL: https://www.sec.gov/rules/2023/07/s7-12-23 ; retiro: https://www.proskauer.com/alert/sec-withdraws-fourteen-rule-proposals
- Proponía obligar a brokers y asesores a eliminar los conflictos de interés generados por la IA y otras tecnologías predictivas. Fue retirada, pero muestra hacia dónde mira el regulador.
- **Cómo lo usamos:** diseño "sin conflicto": el agente no optimiza comisiones ni volumen operado.

**CNV (Argentina):** no encontramos una resolución específica sobre IA en asesoramiento. El riesgo regulatorio local está abierto y los guardrails nos dejan bien parados.

---

## 6. Agentes proactivos vs. reactivos

**Deng, Y., Lei, W., Lam, W. y Chua, T.-S. (2023). "A Survey on Proactive Dialogue Systems: Problems, Methods, and Prospects". IJCAI 2023 (Survey Track).**
- URL: https://www.ijcai.org/proceedings/2023/738 ; https://arxiv.org/abs/2305.02750
- Es el primer survey sobre diálogo proactivo, donde el agente toma la iniciativa, planifica temas y hace preguntas aclaratorias. Señala la ética como desafío abierto.
- **Cómo lo usamos:** respaldo académico de que "proactivo" es una línea de investigación con nombre propio.

**Deng, Y., Liao, L., Zheng, Z., Yang, G. H. y Chua, T.-S. (2024). "Towards Human-centered Proactive Conversational Agents". SIGIR 2024.**
- URL: https://arxiv.org/abs/2404.12670
- Propone una taxonomía de inteligencia, adaptatividad y civilidad para agentes proactivos centrados en las personas.
- **Cómo lo usamos:** marco para el diseño: proactivo pero respetuoso (frecuencia, tono, opt-out).

**Chen, V., Zhu, A., Zhao, S., Mozannar, H., Sontag, D. y Talwalkar, A. (2025). "Need Help? Designing Proactive AI Assistants for Programming". CHI 2025.**
- URL: https://arxiv.org/abs/2410.04596
- Experimento aleatorizado en el que un asistente proactivo da beneficios significativos frente a un chat reactivo. Según resúmenes secundarios, entre 80% y 90% lo prefirió y se completaron 12–18% más tareas, pero solo la mitad quería sugerencias más frecuentes. **[verificar]**
- **Cómo lo usamos:** la proactividad mejora resultados, pero la frecuencia tiene que estar calibrada.

**Harari, D. y Amir, O. (2025). "Proactive AI Adoption can be Threatening: When Help Backfires". arXiv:2509.09309.**
- URL: https://arxiv.org/abs/2509.09309
- En dos estudios, la ayuda anticipatoria aumentó la "amenaza a la autoestima" del usuario y redujo la adopción.
- **Cómo lo usamos:** el tono importa. El agente informa y pregunta, no corrige al usuario ni lo hace sentir ignorante.

---

## 7. Cómo medir la inactividad (bache)

> Verificado el 12/12/2026. Cada entrada indica qué se leyó. Lo marcado **[verificar]** no va a una slide.

**Artinger, F. M., Kozodoi, N., Wangenheim, F. y Gigerenzer, G. (2018). "Recency: Prediction with Smart Data". 2018 AMA Winter Proceedings, L2-L6.**
- URL: https://kozodoi.com/papers/pdf/2018-recency-smart-data.pdf
- Verificación: paper completo leído.
- La *hiatus heuristic* ("si no compró en X meses, está inactivo") se usa desde los años 1910 (regla de los 12 meses). En 60 conjuntos de datos (24 de retail) tuvo la mayor precisión promedio frente a random forest, regresión logística, Pareto/NBD y BG/NBD, aunque fue la mejor solo en el 60% de los casos.
- **Cómo lo usamos:** respalda el plazo fijo (30 días) para usuarios con poco historial. El número no sale del paper: los plazos citados son de retail.

**Holtrop, N. y Wieringa, J. E. (2023). "Timing customer reactivation initiatives". International Journal of Research in Marketing, 40(3), 570-589.**
- URL: https://ideas.repec.org/a/eee/ijrema/v40y2023i3p570-589.html ; DOI 10.1016/j.ijresmar.2023.05.001
- Verificación: cita y resumen (RePEc). El texto completo es pago y no se leyó.
- Proponen un gráfico de control gamma-gamma: modelan el tiempo promedio entre compras del cliente y su variación para fijar límites de actividad; cruzarlos dispara la reactivación. Experimento de campo en tarjetas y regalos. Rinde mejor que los modelos alternativos, sobre todo cuando los clientes son muy distintos entre sí.
- Cifras del experimento (+1,9 a 3,5 puntos de actividad, +38% de ingresos incrementales): salen de la versión preliminar (SSRN 3443422), no de la publicada. **[verificar]**
- **Cómo lo usamos:** respalda medir el bache contra el ritmo de cada usuario. Nuestra regla (promedio + k × desvío) es una adaptación simplificada, no el método del paper.

**Wübben, M. y von Wangenheim, F. (2008). "Instant Customer Base Analysis: Managerial Heuristics Often 'Get It Right'". Journal of Marketing, 72(3), 82-93.**
- URL: DOI 10.1509/jmkg.72.3.82 ; diapositivas del autor: https://servsig.org/pdf/wangenheim2007.pdf
- Verificación: cita y hallazgo por fuentes secundarias (Artinger et al. y las diapositivas). El artículo no se leyó.
- En tres empresas, la regla fija de los gerentes clasificó clientes activos e inactivos igual o mejor que Pareto/NBD. Un retailer citado usa nueve meses.
- **Cómo lo usamos:** una regla simple y auditable es defendible frente a un modelo complejo.

**Fader, P. S., Hardie, B. G. S. y Lee, K. L. (2005). "'Counting Your Customers' the Easy Way: An Alternative to the Pareto/NBD Model". Marketing Science, 24(2), 275-284.**
- URL: https://brucehardie.com/abstracts/abstract-fhl_2004-04.html
- Verificación: solo la cita.
- Modelo BG/NBD: estima con frecuencia y recencia la probabilidad de que un cliente siga activo.
- **Cómo lo usamos:** es el camino a escala si IOL quiere reemplazar la regla por un modelo estadístico.

**Sicherman, N., Loewenstein, G., Seppi, D. y Utkus, S. "Financial Attention" (efecto avestruz).**
- URL: https://www.cmu.edu/news/stories/archives/2015/december/ostrich-effect.html
- Verificación: solo el comunicado de prensa de Carnegie Mellon. **[verificar]**
- Con datos de 1,1 M de inversores, los ingresos a la cuenta bajaron 9,5% después de una caída del mercado.
- **Cómo lo usamos:** si se confirma, respalda el antipánico y el caso del inactivo "asustado".

**No se encontró:** ningún estudio sobre reactivación de cuentas inactivas en brokers, ni una comparación directa posterior a 2023.

---

### Pendientes de verificar antes de poner en un slide
- Holtrop y Wieringa 2023: las cifras del experimento de campo (leer la versión publicada).
- Sicherman et al.: el 9,5% y la cita completa del paper (leer el paper, no el comunicado).
- Wübben y Wangenheim 2008: los plazos y porcentajes por empresa (leer el artículo).
- OECD/INFE 2023: el 60/100 vs 70/100 (abrir el PDF de la OECD).
- Chen et al. CHI 2025: el 80–90% y el 12–18% (abrir el PDF de arXiv).
- Madrian y Shea: el salto de 37% a 86% de participación (no verificado, por eso no lo usamos arriba).
- Odean 1998: los ratios PGR/PLR (no verificados, por eso no los usamos).
