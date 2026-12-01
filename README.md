# AetherSolver OSS

[![CI](https://github.com/zSnowww/AetherSolver-OSS/actions/workflows/ci.yml/badge.svg)](https://github.com/zSnowww/AetherSolver-OSS/actions/workflows/ci.yml)
[![License: AGPL v3](https://img.shields.io/badge/license-AGPL--3.0--only-663399.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)

Una biblioteca pequeña de solvers reutilizables, extraída de AetherSolver para
aportar herramientas útiles a la comunidad de código abierto.

> [!IMPORTANT]
> Este repositorio **no es la versión completa de AetherSolver**. Es una edición
> comunitaria deliberadamente sanitizada: no contiene la API privada, bypasses
> de WAF, generación de tokens o cookies de sesión, fingerprints, proxies,
> infraestructura de producción ni módulos de pagos.

La plataforma completa continúa siendo un proyecto privado. Esta edición publica
solo componentes que pueden mantenerse como una biblioteca independiente y
auditable sin exponer operaciones, clientes ni técnicas sensibles.

## Qué incluye

- **ALTCHA PoW:** resolución y verificación local de desafíos SHA-256, SHA-384
  y SHA-512, con tokens compatibles en Base64.
- **Image CAPTCHA OCR:** decodificación Base64, limpieza por umbral e inferencia
  OCR local mediante `ddddocr`.
- **Cero red:** la biblioteca no descarga desafíos, no usa proxies y no envía
  imágenes ni telemetría a servicios externos.
- **API enfocada:** funciones síncronas y dataclasses pequeñas, sin servidor web
  ni dependencias de la plataforma privada.

## Instalación

Mientras no exista una publicación en PyPI:

```bash
git clone https://github.com/zSnowww/AetherSolver-OSS.git
cd AetherSolver-OSS
python -m pip install .
```

Para contribuir:

```bash
python -m pip install -e '.[dev]'
pytest
ruff check .
```

## Uso rápido

### ALTCHA Proof of Work

```python
import hashlib

from aethersolver import solve_pow, verify_pow

salt = "demo-salt"
expected_number = 42
challenge = hashlib.sha256(f"{salt}{expected_number}".encode()).hexdigest()

result = solve_pow(challenge, salt, max_number=1_000)

print(result.number)  # 42
print(result.token)   # payload ALTCHA en Base64
assert verify_pow(challenge, salt, result.number)
```

### Image CAPTCHA OCR

```python
from pathlib import Path

from aethersolver import solve_image

result = solve_image(Path("captcha.png").read_bytes())
print(result.text)
print(result.elapsed_seconds)
```

También puedes usar `solve_base64(...)` con Base64 puro o un data URI
`data:image/png;base64,...`.

## Qué no incluye

La separación es intencional. Este repositorio no incluye:

- Solvers de Cloudflare, DataDome, PerimeterX, Akamai, Kasada o servicios
  equivalentes.
- Automatización stealth, síntesis biométrica o spoofing de identidad.
- Obtención o replay de cookies, clearances o tokens de autorización.
- Cifrado o procesamiento de tarjetas y pasarelas de pago.
- Autenticación comercial, telemetría, Redis, Supabase, despliegues o secretos.

No se aceptarán contribuciones que intenten reintroducir esas capacidades en la
edición comunitaria.

## Para qué existe esta edición

AetherSolver OSS busca compartir piezas técnicas concretas, recibir mejoras
auditables y ofrecer una base educativa a desarrolladores interesados en OCR y
pruebas de trabajo. Publicar una parte responsable del proyecto permite ayudar a
la comunidad sin convertir el repositorio privado completo en una herramienta de
abuso lista para desplegar.

Si encuentras un bug, una incompatibilidad con ALTCHA o una mejora del pipeline
de imágenes, abre un issue o envía un pull request. Lee [CONTRIBUTING.md](CONTRIBUTING.md)
y [SECURITY.md](SECURITY.md) antes de colaborar.

## Licencia y crédito

El proyecto se distribuye bajo **GNU AGPL v3.0 únicamente** (`AGPL-3.0-only`).
Puedes usarlo, estudiarlo y modificarlo, pero debes conservar los avisos de
copyright y cumplir las obligaciones de código fuente de la AGPL. Si ejecutas
una versión modificada para usuarios a través de una red, debes ofrecerles el
código fuente correspondiente; una forma habitual es añadir un enlace visible
`Source` apuntando a ese código.

Consulta [LICENSE](LICENSE) para los términos legales y [NOTICE](NOTICE) para la
atribución del proyecto.

## Uso responsable

Utiliza esta biblioteca únicamente en sistemas propios o donde tengas
autorización. Tú eres responsable de cumplir las leyes, contratos y términos de
servicio aplicables. Reporta problemas de seguridad de manera privada siguiendo
[SECURITY.md](SECURITY.md).

---

Creado y mantenido por **zSnow** como la edición comunitaria sanitizada de
AetherSolver.
