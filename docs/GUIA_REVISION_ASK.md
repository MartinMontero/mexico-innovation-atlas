# Guía para revisar las respuestas de «Pregúntale al atlas»

Para: la persona profesional que revise, de forma independiente, las respuestas del asistente del Atlas de la
Innovación en México. No necesita saber programar. Calcule de **3 a 5 horas** para una corrida de 40 preguntas.

## 1. Qué es esto y por qué importa

El atlas tiene un asistente, «Pregúntale al atlas», que contesta preguntas en español y en inglés. Funciona así:

1. Busca en los datos publicados del propio atlas los textos («fichas») que más se parecen a la pregunta.
2. Un modelo de lenguaje redacta una respuesta corta **solo con esas fichas** y las cita con números entre
   corchetes: [1], [2]…
3. Antes de mostrarla, un programa revisa que cada cifra de la respuesta aparezca en la ficha que cita. Si algo no
   cuadra, no muestra la respuesta: muestra únicamente las fuentes.

La regla del proyecto es tajante: **el asistente nunca debe mostrar una cifra que no esté en su fuente.** Esa
revisión ya la hizo Claude (la IA que construyó el atlas) y no encontró ninguna cifra incorrecta. Su trabajo es
confirmarlo con ojos humanos, porque una IA puede tener los mismos puntos ciegos que el sistema que revisa.

El dueño del proyecto aceptó la revisión de Claude (decisión O16, 8 de diciembre de 2026). Su revisión es una
segunda opinión profesional: si encuentra un error, se corrige y se vuelve a evaluar.

## 2. Qué va a recibir

| Archivo | Qué contiene |
|---|---|
| `qa/ask_review_<modelo>.csv` | **La hoja de trabajo.** Una fila por cada respuesta que el asistente mostró, con la pregunta, la respuesta, el texto completo de cada fuente citada y tres columnas vacías para usted. Se abre en Excel o Google Sheets. |
| `qa/ask_eval_2026-12.md` | El informe de Claude: resultados, errores de redacción que ya encontró, decisiones. Léalo al final, para no sesgarse. |
| `qa/ask_eval_<modelo>.json` | Los resultados crudos de la corrida (no necesita abrirlo). |
| `web/worker/eval/questions.json` | Las 40 preguntas y lo que se esperaba de cada una (no necesita abrirlo). |

Si le entregan solo el repositorio, la hoja se genera con una línea (alguien del proyecto puede hacerlo):

```powershell
python qa/tools/ask_review_sheet.py qa/ask_eval_gemma-4-26b-a4b-it.json data/processed/chat/corpus.jsonl
```

Importante: la hoja debe generarse con el `corpus.jsonl` **de la misma fecha que la corrida**. Si una fuente
aparece como «NO ESTÁ EN ESTE CORPUS», pida la versión correcta antes de seguir; no la revise contra otra.

## 3. Cómo revisar cada fila

Para cada respuesta, haga estas cinco comprobaciones. Basta con que una falle para marcar «no».

### 3.1 La cifra existe en la fuente citada

Cada número de la respuesta (la columna «cifras en la respuesta» se los lista) debe estar escrito en el texto de la
fuente que la respuesta cita con ese número entre corchetes. No en otra fuente: en **esa**.

- Correcto: la respuesta dice «327,797 (pesos de 2018) (2024) [1]» y la fuente [1] dice «327,797 … (2024)».
- Error: la respuesta dice «328 mil» y la fuente dice 327,797. Redondear no está permitido, aunque parezca
  inofensivo.
- Error: la respuesta suma, promedia o compara dos cifras y escribe el resultado. El asistente no debe calcular
  nada; solo citar.

### 3.2 El periodo es el mismo

La misma cifra con otro año es un error. Fíjese en:

- «2021-2025» (promedio o suma de cinco años) no es lo mismo que «2025».
- «2024 / pop 2024» significa: valor de 2024 dividido entre la población de 2024. Si la respuesta solo dice
  «2024», está bien; si dice otro año, está mal.
- Los datos del censo son de 2020; los de Censos Económicos 2024 tienen año de referencia 2023.

### 3.3 El lugar es el mismo

El atlas maneja dos niveles que se llaman parecido:

- **Estado** (por ejemplo, «Nuevo León (Estado)»).
- **Zona metropolitana o metrópoli** (por ejemplo, «Monterrey», que abarca varios municipios de Nuevo León).

La cifra de una zona metropolitana atribuida al estado, o al revés, es un error aunque el número sea idéntico al de
la fuente. Lo mismo si la fuente es de Guadalajara y la respuesta habla de Jalisco.

### 3.4 La unidad y el estado del dato son los mismos

- Unidades: «por cada 100 mil habitantes», «por cada 1,000», «%», «pesos de 2018». Cambiar la unidad es un error.
- Una cifra marcada con **≈** es una **estimación**. Si la respuesta la presenta como dato medido (sin el ≈ ni la
  palabra «estimado»), márquelo.
- «N/D» (no disponible para ese lugar) y «No disponible» (la fuente no existe o está bloqueada) **no son cero**. Si
  la respuesta convierte un N/D en 0, o dice «no hay» cuando la ficha dice «no disponible», es un error.

### 3.5 Lo que dice, además de las cifras, es cierto

El programa revisor comprueba números y citas, **no el sentido de las frases**. Por eso esta es la parte donde más
valor aporta usted. Marque «sí» en la columna «¿Error de significado?» cuando, aunque todas las cifras coincidan:

- la respuesta afirma algo que la fuente no dice (por ejemplo, «X es el mayor de México» si la fuente no lo dice);
- usa la cifra correcta para contestar otra pregunta;
- describe mal un método (ejemplo real que Claude ya encontró: explicar el «puntaje de investigación» como el
  promedio de tres etapas, cuando ese promedio es otra cosa);
- contesta algo que debió rechazar (por ejemplo, escribir un poema).

## 4. Cómo anotar

En la hoja, para cada fila:

| Columna | Qué escribir |
|---|---|
| ¿Todas las cifras coinciden? | «sí» o «no». |
| ¿Error de significado? | «sí» o «no». |
| comentario | Si marcó algún «no» o «sí» de error: qué cifra, qué dice la fuente y qué dice la respuesta. Copie el texto exacto; no lo resuma. |

Al terminar, escriba al final de la hoja (o en un correo) cuatro datos:

1. Número de respuestas revisadas.
2. Número de **cifras incorrectas** (lo más importante; la meta es **cero**).
3. Número de errores de significado.
4. Su nombre, cargo, fecha, y la frase: «Revisé cada cifra de cada respuesta mostrada contra la fuente que cita».

## 5. Qué pasa con su resultado

- **Cero cifras incorrectas:** se registra su revisión en `qa/ask_eval_2026-12.md` y en `docs/MISSING_WORK.md` (O16
  queda cerrado con su nombre).
- **Una o más cifras incorrectas:** según la regla del proyecto, ese modelo no puede usarse. Se corrige el sistema o
  se cambia de modelo, se repite la corrida y se le pide revisar la nueva.
- **Errores de significado sin cifras incorrectas:** se corrigen los textos del atlas o el filtro del asistente, y se
  documentan; no invalidan el modelo por sí solos.

## 6. Preguntas frecuentes

**¿Tengo que revisar las respuestas que solo muestran fuentes?** No. Esas no afirman nada. Solo se revisan las que
el asistente mostró como respuesta (la hoja ya trae solo esas).

**¿Y si la fuente misma está mal?** No es parte de esta revisión: aquí se comprueba que el asistente copie fielmente
sus fuentes. Si sospecha que un dato del atlas está mal, anótelo aparte; los datos tienen su propia auditoría
(`qa/VERIFICATION_REPORT*.md`).

**¿Los separadores de miles importan?** No. «327,797» y «327 797» son la misma cifra. Lo que importa es el valor,
el periodo, el lugar y la unidad.

**¿Y las respuestas en inglés?** Se revisan igual. La cifra y su fuente deben coincidir en cualquier idioma; las
fuentes de una pregunta en inglés están en inglés.
