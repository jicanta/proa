# Cumplimiento: qué puede decir Proa y qué no

> Investigación del 12/12/2026 sobre fuentes primarias (Infoleg, Boletín Oficial, sitio de IOL). **No es un dictamen legal.** Antes de salir a producción lo tiene que revisar el área de cumplimiento de IOL.
> No encontramos ningún criterio de la CNV ni jurisprudencia que aplique estas reglas a mensajes automatizados: la aplicación a Proa es lectura nuestra.

## 1. Dónde está la línea

La CNV define el **asesoramiento** como "la prestación de recomendaciones personalizadas a un cliente, sea a petición de este o por iniciativa del agente, teniendo en cuenta sus circunstancias personales, con respecto a una o más operaciones relativas a valores negociables" (RG 1002/2024, considerandos).

Y dice qué **no** es asesoramiento (Normas CNV, Título XII, Cap. III, art. 3° inc. 4):

> "a) las opiniones de carácter genérico sobre inversiones o la mera divulgación de información o explicación de las características y riesgos de una operación o valor negociable; y b) la elaboración de reportes, informes o análisis de carácter general, aun cuando incluyan una recomendación de compra o venta."

Ofrecer asesoramiento sin registro está prohibido (mismo artículo; Ley 26.831 arts. 47 y 117 c; sanciones en el art. 132).

| Lo que hace el mensaje | Lectura | Proa |
|---|---|---|
| Contar hechos de la propia cuenta | Información | Sí |
| Explicar un concepto, sus características y riesgos | Información | Sí |
| Listar opciones generales, iguales para cualquiera | Zona gris, riesgo bajo | Sí, con las mismas opciones para todos |
| Nombrar activos elegidos según el perfil del cliente | Muy probablemente asesoramiento | **No** |
| "Te conviene", "comprá X", "encaja con tu perfil" | Asesoramiento | **No** (bloqueado en código) |

La etiqueta "no es asesoramiento" no alcanza por sí sola: el criterio de la norma es el contenido del mensaje.

## 2. Qué cambiamos en Proa por esto

| Antes | Ahora | Por qué |
|---|---|---|
| Al rotar, ofrecía activos "según tu cartera y tu perfil" | Lista **general**, en orden fijo e igual para todos, con activos "solo como ejemplo" y una característica o riesgo de cada categoría | Elegir activos según las circunstancias del cliente es la definición de asesoramiento |
| Las opciones ante una caída cambiaban según el perfil (al nervioso, vender; al holder, comprar más) | **Las mismas opciones para todos**, en el mismo orden | Ajustar la oferta al cliente la acerca a una recomendación personalizada |
| "No hace falta hacer nada", "Conviene dejar un colchón" | Hechos y opciones, sin indicar qué hacer | "Consejo o sugerencia personalizada" |
| "Perdés plata de verdad solo si vendés" | "Mientras no vendas, la pérdida no está realizada: el precio puede recuperarse o seguir bajando" | Era inexacto y empujaba a no vender (Ley 26.831 art. 117 b: declaraciones inexactas) |
| "Es más que cualquiera de esas cuentas" | Las tasas una al lado de la otra, con la fuente y la aclaración de que no son productos iguales | Publicidad comparativa: Dec. 274/2019 art. 15 |
| "Hoy ese saldo acá rinde 0%" | Eliminado | No lo verificamos (IOL tiene una cuenta remunerada) y lo que se afirma obliga (Ley 24.240 art. 8) |
| Historia de caídas sin aclaración | "Lo que pasó antes no anticipa lo que va a pasar" | No inducir a error sobre rentabilidad (Ley 26.831 art. 112) |
| "Paga 20% anual" | "Tasas de referencia de hoy… cambian todos los días" y "si la tasa no cambiara" | Información cierta, clara y detallada (Ley 24.240 art. 4) |
| Sin aviso inicial | Al empezar: aviso legal y **aceptación expresa**, que queda registrada | Ver punto 4 |
| Cierre "Info educativa, no es asesoramiento" | "Info educativa: no es asesoramiento ni una recomendación. La decisión es tuya." | Alineado con el aviso del MCP de IOL |

Además, el código rechaza cualquier texto de Claude que contenga lenguaje de recomendación ("te conviene", "deberías", "te recomiendo", "lo mejor es", "encaja con tu perfil") y siempre lista "no hacer nada" como opción.

**Qué sigue personalizando Proa:** cuándo avisa (los umbrales), el tono, el nivel de la explicación y qué hechos de la propia historia del usuario muestra. **Qué ya no personaliza:** qué activos nombra ni qué opciones ofrece.

## 3. Lo que ya cumplía

- **Nada se ejecuta solo.** Cada operación es una instrucción específica del cliente (especie, cantidad y precio; Normas CNV Tít. VII, Cap. VII, art. 19), confirmada después de ver los costos. Es lo mismo que exige IOL en su MCP: "El Usuario debe revisar y confirmar manualmente cada instrucción".
- **Trazabilidad.** Queda registro de cada aviso, cada toque y cada operación, con fecha y hora. En producción hay que conservarlo 5 años (art. 21).
- **No promete rendimientos** (Normas CNV Tít. V, Cap. I, art. 31).
- **Lenguaje comprensible, sin términos técnicos** (Tít. VII, Cap. II, art. 16 c).
- **Proa nunca acepta una declaración jurada** en nombre del usuario.

## 4. Datos personales

- Proa procesa datos de la cuenta con dos servicios de terceros: Claude (Anthropic, en EE.UU.) y Telegram.
- La Ley 25.326 exige consentimiento "libre, expreso e informado" (art. 5) e informar los destinatarios (art. 6). EE.UU. no figura entre los países con protección adecuada (Disp. DNPDP 60-E/2016), así que la transferencia necesita **consentimiento expreso** o cláusulas contractuales modelo (art. 12; Dec. 1558/2001).
- Los agentes deben guardar secreto de las operaciones y de los nombres de sus clientes (Ley 26.831 art. 53).
- **Lo que hace Proa:** pide el consentimiento al empezar, nombrando a los dos destinatarios, y no envía nombre, documento ni número de cuenta a Claude ni al MCP.
- **Lo que falta para producción:** contrato de encargo con cada proveedor y definir si el art. 53 admite ese envío. No lo resolvimos.

## 5. Depende de quién opera Proa

- **Si lo opera IOL** (ALyC Integral N° 273 de la CNV): una ALyC puede "brindar asesoramiento respecto de inversiones" (Tít. VII, Cap. II, art. 2 a). Para recomendar tendría que usar el perfil de riesgo oficial del cliente (siete aspectos, revisión anual, art. 16 j), verificar la congruencia entre perfil y producto en cada sugerencia (art. 16 k) y declarar el canal ante la CNV (Cap. VII, art. 27 bis). El perfil conductual de Proa no reemplaza al test del inversor. Tampoco está resuelto cómo se cumple el requisito de "idóneo", que la norma define como persona humana, cuando quien escribe es un bot.
- **Si lo opera un tercero no registrado:** además de no asesorar, no puede promocionar valores negociables ni captar clientes para un agente (Tít. XII, Cap. III, art. 3° inc. 5).

Por eso la versión de la hackathon se queda en información y opciones generales.

## 6. Términos de IOL

- **Aviso del MCP:** la IA "puede brindar información y explorar escenarios de mercado, pero NO constituye asesoramiento financiero por parte de IOL". El aviso largo agrega que no son "recomendaciones de inversión ni ofertas de compra/venta bajo la Ley 26.831" y que ante discrepancias prevalecen el Portfolio y el Estado de Cuenta.
- **IOL sí nombra activos** en su Research y en sus "Portafolios Sugeridos", siempre con esta fórmula: "no constituye una oferta o recomendación de compra o venta… no tiene en cuenta los objetivos de inversión y/o la situación financiera de ninguna persona en particular… Los rendimientos pasados no son garantía o indicativo de resultados futuros." Es el mismo encuadre que usa ahora Proa: contenido general, no personalizado.
- **Credenciales:** el contrato de IOL hace al cliente "único responsable por la confidencialidad y el uso de su contraseña", y la API se ofrece para uso propio. Proa hoy entra a la API con usuario y contraseña de la cuenta del equipo. **Con clientes reales no se pueden guardar contraseñas:** cada usuario tendría que autorizar por el login del MCP (OAuth).
- **Modo de acceso del MCP:** el deploy usa el modo Automático para poder crear el stop loss después de la confirmación en el chat. En producción correspondería "Confirmar operaciones", donde la confirmación se hace en un enlace de IOL.
- **No hay términos públicos de la API ni del MCP para productos de terceros.** Hace falta una confirmación escrita de IOL.

## 7. Lo que no pudimos verificar

- Que no exista ninguna norma de la CNV sobre inteligencia artificial, asesoramiento automatizado o influencers financieros: no aparece en el texto ordenado de las Normas ni en las búsquedas, pero no revisamos cnv.gov.ar a fondo.
- El registro de IOL en el buscador de la CNV (el dato sale del pie de su sitio).
- Cómo redactan sus avisos Bull Market, Balanz y Cocos para sus asistentes.
- El contenido de la RG 708/2017, que teníamos citada de antes.

## Para el pitch

"Proa informa y muestra opciones; no recomienda. La CNV define el asesoramiento como una recomendación personalizada, así que lo que personalizamos es cuándo y cómo te hablamos, no qué activo te nombramos. Las listas son generales, las opciones son las mismas para todos, el código bloquea frases como 'te conviene', y cada operación la confirmás vos. Con IOL como agente registrado y su test del inversor, el paso siguiente es la sugerencia personalizada, cumpliendo la verificación de adecuación que pide la norma."

## Fuentes

- Ley 26.831: https://servicios.infoleg.gob.ar/infolegInternet/anexos/205000-209999/206592/texact.htm
- Normas CNV (N.T. 2013, texto actualizado): https://servicios.infoleg.gob.ar/infolegInternet/anexos/215000-219999/219405/ (Título VII, Cap. II y VII; Título XII, Cap. III y V; Título V, Cap. I)
- RG CNV 1002/2024: https://www.argentina.gob.ar/normativa/nacional/norma-399372/texto
- Ley 25.326: https://servicios.infoleg.gob.ar/infolegInternet/anexos/60000-64999/64790/texact.htm
- Decreto 1558/2001: https://servicios.infoleg.gob.ar/infolegInternet/anexos/70000-74999/70368/texact.htm
- Disposición DNPDP 60-E/2016: https://servicios.infoleg.gob.ar/infolegInternet/anexos/265000-269999/267922/norma.htm
- Decreto 274/2019: https://servicios.infoleg.gob.ar/infolegInternet/anexos/320000-324999/322236/norma.htm
- Ley 24.240: https://servicios.infoleg.gob.ar/infolegInternet/anexos/0-4999/638/texact.htm
- MCP de IOL: https://mcp.invertironline.com · https://mcp.invertironline.com/documentacion-tecnica · https://www.invertironline.com/mcp
- Términos de IOL: https://www.invertironline.com/terminos-y-condiciones-iol
- Research de IOL: https://www.invertironline.com/research/reportes · https://www.invertironline.com/portafolio-simple
