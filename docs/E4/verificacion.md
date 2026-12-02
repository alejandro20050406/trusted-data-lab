# Verificación de E4

Corte de evidencia del 2 de diciembre de 2026, Ciudad de México. Referencia base `58616b3560716bc960bd51c03be7f7a23b93681d`. Los controles remotos corresponden a los SHA indicados en cada corrida. El plazo E4 del 4 de diciembre a las 23:59 sigue abierto en este corte.

## Captura programada y Sello TDL

| Corte | Ventana de días completos | Éxitos / esperadas | Estado |
| --- | --- | --- | --- |
| Vencimiento E3, 30 de noviembre | 16–29 de noviembre | 12/14, 85,7 % | Incumple |
| Corte conservado del 1 de diciembre | 17–30 de noviembre | 12/14, 85,7 % | Incumple |
| E4, 2 de diciembre | 18 de noviembre–1 de diciembre | 13/14, 92,9 %, con la convención del cron | Incumple |

Fuente del primer corte en la [medición histórica](../E3/sello-tdl.md). Para el último corte se consultó la API de GitHub Actions del workflow `captura-bronce.yml` con el rango de creación del 18 de noviembre al 2 de diciembre. La [evidencia guardada](evidencia/ejecuciones-captura-2026-12-02.json) tiene 14 ejecuciones, todas en `main` y con `event=schedule` y `run_attempt=1`. SHA-256 del JSON `e694bb8b621fe90aa03c8c1db70eec7b974ea0560a3e2c0a536e7d2e4481fd87`.

Se eligieron los 14 días completos anteriores al corte en Ciudad de México. La asignación a un día usa UTC y resta 12 h 23 min de `created_at`, como hace `scripts.medir_sello_tdl.disponibilidad`. El cron es diario a las 12:23 UTC. Se excluyen las ejecuciones manuales. Un día programado sin éxito no satisface la puerta. La ventana evalúa captura por lote y deja pendiente la medición temporal de la vista pública.

| Día programado | ID de Actions | Resultado |
| --- | ---: | --- |
| 2026-11-18 | 44394102021 | Éxito |
| 2026-11-19 | 44612703335 | Fallo |
| 2026-11-20 | 44812506962 | Éxito |
| 2026-11-21 | 44941412965 | Éxito |
| 2026-11-22 | 45063139887 | Éxito |
| 2026-11-23 | 45294362024 | Éxito |
| 2026-11-24 | 45502608230 | Éxito |
| 2026-11-25 | 45708054032 | Éxito |
| 2026-11-26 | 45900228629 | Éxito |
| 2026-11-27 | 46070547680 | Éxito |
| 2026-11-28 | 46186054583 | Éxito |
| 2026-11-29 | 46308069258 | Éxito |
| 2026-11-30 | 46563180795 | Éxito |
| 2026-12-01 | 46866796384 | Éxito asignado por convención |

La API registra la creación de la ejecución `46866796384` a las 11:00:01 UTC del 2 de diciembre. La convención la asigna al 1 de diciembre, pero el evento carece de hora nominal y la demora implícita es de 22 h 37 min. Si correspondiera al 2 de diciembre, el 1 quedaría sin ejecución acreditada y el resultado sería 12/14. El fallo del 19 impide alcanzar el 95 % en ambos casos. El 4 de diciembre corresponde recalcular sobre el 20 de noviembre–3 de diciembre con los días ya completos.

```sh
gh api 'repos/alejandro20050406/trusted-data-lab/actions/workflows/captura-bronce.yml/runs?per_page=100&created=2026-11-18..2026-12-02'
python -c "import json; from pathlib import Path; from scripts.medir_sello_tdl import disponibilidad; print(disponibilidad(json.loads(Path('docs/E4/evidencia/ejecuciones-captura-2026-12-02.json').read_text(encoding='utf-8'))))"
```

## GitHub Actions, protección y despliegue

| Control | Evidencia al 2 de diciembre | Estado |
| --- | --- | --- |
| Puerta E1 en `main` | La [corrida 46817963209](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/46817963209) reportó un problema del workflow. La API de jobs devolvió 0. En el SHA base, `COVERAGE_FILE` usa `runner.temp` en `jobs.pipeline.env`, contexto que GitHub admite en variables de paso. Se retiró el contexto inválido del candidato local. | Fallo previo a lint, pruebas, cobertura, secretos y datos. Falta validar el próximo SHA en Actions. |
| Integración de `main` | `gh api repos/alejandro20050406/trusted-data-lab/branches/main/protection` devolvió HTTP 404 `Branch not protected`. `gh api repos/alejandro20050406/trusted-data-lab/rules/branches/main` devolvió `[]`. | Incumple. El administrador del repositorio debe acreditar reglas requeridas sobre una puerta válida. |
| Consultorio | La [corrida 46817965153](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/46817965153), SHA base, pasó `npm ci`, lint, `next typegen`, `tsc --noEmit` y Vitest en Ubuntu 24.04 y Node 24. | Cumple el alcance de esa corrida. Build y Playwright tienen verificación local por separado. |
| Captura programada | La [corrida 46866796384](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/46866796384) pasó en el SHA base. La API de artefactos confirmó Bronce `15596551950`, capas `15596771616` e intentos `15596199465`, vigentes hasta el 2 de marzo de 2027 a las 11:00:01 UTC. | Captura y persistencia de estas capas verificadas por metadatos. |
| Generación del tablero | La [corrida 46867574204](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/46867574204), SHA `21de12b36ad5eb583bbdc1b6d9959eae72ae175b`, descargó capas de captura, regeneró JSON y comprobó su consumo. La API de artefactos devolvió `[]`. | Generación en runner acreditada. Persistencia de candidato de esa corrida y promoción pública quedan pendientes. |
| Acceso público | El repositorio es público según `GET /repos/{owner}/{repo}`, con `homepage=null`. Una petición `HEAD` sin autenticación a [la URL del repositorio](https://github.com/alejandro20050406/trusted-data-lab) devolvió HTTP 200. Deployments devolvió `[]` y Pages HTTP 404. | Hace falta la URL del despliegue, el SHA promovido y la comprobación anónima de las rutas. |

Reglas de contexto consultadas en [GitHub Docs](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#context-availability). Los endpoints de ejecuciones, jobs y artefactos se consultaron con `gh api` en lectura. El artefacto de Bronce declara `sha256:301366326f78a52762021fde2d1b58993378f29cd3e3716151d4d87ab96af28c` y el de capas declara `sha256:82f9fc199913b3571678df751f4cc429583964c99892dadee28b61ab429b2768`. Se preservaron metadatos de Actions. La comprobación de descarga y restauración de cada fuente requiere un entorno controlado con acceso.

`actionlint -color=false .github/workflows/e1.yml` con actionlint 1.7.12 devolvió 1 en el clon base y reprodujo el diagnóstico en la línea 14, columna 26. La misma versión de actionlint sobre los seis YAML candidatos, incluido `frescura-captura.yml`, devolvió 0. [Publicación oficial de actionlint](https://github.com/rhysd/actionlint/releases/tag/v1.7.12).

## Consultorio desde un clon limpio

Windows 11 `10.0.26200.8457`, Node `24.13.0` y npm `11.12.1`. Se clonó con `git clone --no-hardlinks --no-local --single-branch . <clon>`. SHA-256 de `consultorio/package-lock.json` `0b7d3b9cd8afa9aedd0fe28d6974ff75f3f21cbb79fcb9c34599d5da9065830f` en el árbol original. La primera instalación con caché vacía mostró `ETIMEDOUT` en el registro dentro del sandbox y la alternativa sin red mostró `ENOTCACHED` para una dependencia. El reintento con red autorizada usó el mismo lockfile en el clon.

| Comando desde `consultorio/` | Resultado local |
| --- | --- |
| `npm ci --cache ../npm-cache --fetch-retries 1` | Salida 0. Instaló 767 paquetes. |
| `npm ls uqr --depth=0` y `node -p "require.resolve('uqr')"` | `uqr@0.1.3`, resuelto en `node_modules/uqr/dist/index.cjs`. |
| `npm run lint` | Salida 0. |
| `npx --no-install next typegen` y `npm run typecheck` | Tipos de rutas generados y `tsc --noEmit` con salida 0. |
| `npm test` | Primera corrida local con otras verificaciones concurrentes, 238 pruebas de 244. Se observaron seis fallos en tres archivos de autenticación, incluidos tres límites de 20 s. El workflow de consultorio pasó en el mismo SHA. |
| `npm test -- --maxWorkers=1` | Salida 0, 244/244 pruebas en 24 archivos. Duración 210,95 s. |
| `npm run build` | El primer intento del sandbox falló al descargar Geist. Con acceso a Google Fonts, Next.js 16.4.6 compiló y completó 30/30 tareas de generación estática, con las rutas `/observatorio`, `/observatorio/pronostico` y `/observatorio/mapa-colima` en el manifiesto. |
| `npm run test:e2e` | 102/108 en 11,7 min, 54/54 en escritorio y 48/54 en móvil con Chromium 159.0.8154.6. Las ocho pruebas públicas de mapa multivariado, pronóstico y mapa OSM pasaron en los dos tamaños. |
| `npm audit --omit=dev --cache ../npm-cache --json` | 4 entradas moderadas agrupadas por npm en la cadena de `drizzle-kit` y `esbuild`. `npm ls esbuild --omit=dev` confirmó que `better-auth@1.7.28` incluye esta cadena. Cero entradas altas o críticas. |

La instalación de Chromium para Playwright se hizo con `npx --no-install playwright install chromium` y `PLAYWRIGHT_BROWSERS_PATH` separado. Con la app base en el puerto 3100 y PGlite en memoria configurado por Playwright, una petición anónima a `/pacientes` devolvió 307 con `Location: /login`; `/api/archivos/00000000-0000-4000-8000-000000000001` devolvió 401. Ambas rutas devolvieron 500 en el servidor independiente de la demo del puerto 3002, que se levantó para las vistas públicas. Para verificar el aislamiento en un despliegue final se requiere repetir la comprobación con su URL y entorno clínico configurado.

Los seis fallos de Playwright se dieron en móvil. Cinco agotaron 5 s al esperar navegación al detalle de inventario, inicio de sesión para el panel, navegación después de alta de paciente, confirmación de guardado de un archivo y botones FDI en registro de bracket. El recorrido completo de 2FA agotó 30 s. La misma batería pasó en escritorio. El reintento `npm run test:e2e -- --last-failed --project=celular-360` pasó 6/6 en 1,4 min con el código clínico intacto y el candidato del observatorio. La configuración de la suite estándar excluye `e2e/rendimiento/`.

Se verificó una segunda copia con las cuatro entradas modificadas del consultorio. Se reutilizó la instalación limpia porque el lockfile tenía la misma huella. `npm run lint`, `next typegen` y `npm run typecheck` terminaron con salida 0. `npm test -- tests/e3-mapa-observatorio.test.ts` pasó 6/6. Con esas cuatro entradas sobre el clon y la instalación física, `npm run test:e2e -- --output test-results-candidato e3-mapa-observatorio observatorio-e1-e2` pasó 8/8 en 39,5 s. Las pruebas comprobaron acceso sin sesión, contenido de los mapas y concordancia del pronóstico mostrado con su JSON.

| Entrada modificada | SHA-256 en la copia candidata |
| --- | --- |
| `consultorio/app/observatorio/page.tsx` | `090b694384b2ca7e0feb19044abe327f00fa43828f047a42f7d40826c4ff2ddc` |
| `consultorio/app/observatorio/pronostico/page.tsx` | `2dc18c552e2a558107e396f7058576abeeb0553e678532bc91d1c799b333b006` |
| `consultorio/lib/observatorio/mapa-pca.json` | `6fbfe7bf19813b805529573132d4aab4f68e308888b41aafa110a3168dcc9104` |
| `consultorio/lib/observatorio/mapa.ts` | `c846887b534f9d78a976bd8c8bdc9e8211d3d13a327c3d547728216d2c04ef98` |

## Escaneo defensivo

Gitleaks 8.30.1 se obtuvo de la publicación oficial. El SHA-256 del ZIP para Windows x64 coincidió con la lista del autor `d29144deff3a68aa93ced33dddf84b7fdc26070add4aa0f4513094c8332afc4e`. Se usó `--redact=100` con salida JSON y se retuvieron aquí únicamente recuentos. [Publicación oficial](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1).

El escáner propio `python -m scripts.escanear_secretos --salida <ruta-temporal>` recorrió 1 594 blobs Git alcanzables desde las referencias locales. Clasificó 15 valores de prueba declarados, una fecha de escaneo y cero secretos expuestos según sus reglas.

El escaneo histórico `gitleaks git --log-opts=--all --redact=100 --report-format json --report-path <ruta-temporal> .` declaró 106 commits examinados y 11 coincidencias `generic-api-key`. El escaneo de árbol `gitleaks dir --redact=100 --report-format json --report-path <ruta-temporal> <árbol>` usó una extracción de `git archive` en el SHA base. Gitleaks revisó aproximadamente 148,62 MB y reportó 10 coincidencias. En ambos alcances las coincidencias proceden de archivos de pruebas o configuración Playwright y se clasificaron como credenciales sintéticas. Ambos comandos devolvieron 1 por las coincidencias y la revisión confirmó 0 secretos en ese alcance.

El mismo comando `gitleaks dir` sobre la copia del árbol candidato congelada a las 09:55 examinó 1 313 archivos listados en el manifiesto, unos 243,26 MB. Devolvió 1 por 12 coincidencias. Once fueron credenciales sintéticas en las pruebas y su configuración. La coincidencia `sumologic-access-token` en `salida-e1-prueba-e2/plata_issste.csv`, línea 1081, incluyó el campo `sha256`, comprobado por hash directo del archivo de origen indicado. Hubo 0 secretos confirmados. Los archivos de código y workflows de esa copia coincidieron con el árbol de trabajo al cierre técnico. SHA-256 del [manifiesto de archivos escaneados](evidencia/arbol-candidato.sha256.json) `7da46322d5fbaaef9028f04693ece514d27aea240f5d9fa057e6e04bbc42b3b3`.

`python -m pip_audit -r requirements-e3.txt --strict --format json --output <ruta>`, con Python 3.14.0 y pip-audit 2.10.0 aislado, resolvió 72 dependencias y devolvió 0 vulnerabilidades conocidas, 0 omisiones y salida 0. [Resultado](evidencia/pip-audit-e3.json), SHA-256 `8940b2778ce1e74b7dc1f2b43e2bcc06bcf513f398eb16364af96f1b183ec5e5`.

## Issues y observaciones docentes

`gh api 'repos/alejandro20050406/trusted-data-lab/issues?state=all&per_page=100'` filtrado a issues sin pull request devolvió `[]`. `gh api 'repos/alejandro20050406/trusted-data-lab/issues/comments?per_page=100'` también devolvió `[]`. Queda pendiente obtener las observaciones docentes o referencias de entrega que se hayan registrado por otra vía.
