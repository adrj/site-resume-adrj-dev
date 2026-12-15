# Developer Icons (curated subset)

This folder holds a curated, local copy of 34 SVG technology icons taken from the **xandemon/developer-icons** project, which is MIT-licensed. The site references these local files, so it does not load icons from the network at runtime.

## Source and provenance

- **Upstream:** https://xandemon.github.io/developer-icons/icons/All/ (repository `xandemon/developer-icons`, `icons/` directory)
- **Pinned commit:** `94559559231f54780bc6f1fbd0306ef595cdeff1`
- **License:** MIT. The full upstream notice is in [`LICENSE`](./LICENSE) (Copyright (c) 2024 Sandesh Katwal aka xandemon).
- **Verification:** Each file's git blob SHA was checked against the upstream tree at the pinned commit.

Pinning to a commit keeps the icons stable. Upstream changes do not reach this folder until someone updates the pin and re-verifies the SHAs.

The MIT notice applies to the catalog repository and its packaged assets. Brand names and logos remain trademarks of their respective owners; individual terms may differ. Verify brand-specific terms before reusing these marks beyond this portfolio.

## Catalog columns

| Column | Meaning |
|---|---|
| File | SVG filename in this folder. |
| Display name | Label for the technology as shown in the portfolio. |
| Catalog category | Upstream grouping: Languages, Backend, Frontend, Database, DevOps, Build Tools, or Quality/Observability. |
| Status | How the portfolio uses the icon (see below). |

### Status values

- **Used:** The catalog SVG appears in the portfolio. Some rows add a note, such as "Used for Spring Boot", to show which technology the icon represents.
- **Listed:** The technology appears in the portfolio, but with a different local icon or as plain text. This SVG is kept for reference.
- **Optional candidate:** The icon is included for future selection only. It is not currently displayed.

**Optional assets are not proficiency claims.** Including an icon, whether used or optional, does not state your skill level with that technology. Only the portfolio content decides what you claim to know.

## Catalog

| File | Display name | Catalog category | Status |
|---|---|---|---|
| `java.svg` | Java | Languages | Used |
| `php.svg` | PHP | Languages | Used |
| `python.svg` | Python | Languages | Used |
| `javascript.svg` | JavaScript | Languages | Used |
| `typescript.svg` | TypeScript | Languages | Optional candidate |
| `go.svg` | Go | Languages | Optional candidate |
| `spring.svg` | Spring | Backend | Used for Spring Boot |
| `nodejs.svg` | Node.js | Backend | Optional candidate |
| `graphql.svg` | GraphQL | Backend | Optional candidate |
| `laravel.svg` | Laravel | Backend | Optional candidate |
| `django.svg` | Django | Backend | Optional candidate |
| `reactjs.svg` | React | Frontend | Used |
| `vuejs.svg` | Vue.js | Frontend | Used |
| `nextjs.svg` | Next.js | Frontend | Optional candidate |
| `angular.svg` | Angular | Frontend | Optional candidate |
| `html5.svg` | HTML5 | Frontend | Used for HTML |
| `tailwindcss.svg` | Tailwind CSS | Frontend | Used |
| `bootstrap5.svg` | Bootstrap 5 | Frontend | Used for Bootstrap |
| `wordpress.svg` | WordPress | Frontend | Used |
| `postgresql.svg` | PostgreSQL | Database | Used |
| `mariadb.svg` | MariaDB | Database | Used |
| `mysql.svg` | MySQL | Database | Optional candidate |
| `mongodb.svg` | MongoDB | Database | Optional candidate |
| `redis.svg` | Redis | Database | Optional candidate |
| `linux.svg` | Linux | DevOps | Listed |
| `docker.svg` | Docker | DevOps | Listed |
| `kubernetes.svg` | Kubernetes | DevOps | Used |
| `git.svg` | Git | DevOps | Listed |
| `terraform.svg` | Terraform | DevOps | Optional candidate |
| `jenkins.svg` | Jenkins | Build Tools | Optional candidate |
| `aws.svg` | AWS | DevOps | Used for AWS S3 / SQS |
| `postman.svg` | Postman | Quality/Observability | Optional candidate |
| `jest.svg` | Jest | Quality/Observability | Optional candidate |
| `grafana.svg` | Grafana | Quality/Observability | Optional candidate |

## Referencing the SVGs locally

Use a path relative to the page or stylesheet that loads the icon. From the `site-resume-adrj-dev/` root, the folder is `assets/icons/technologies/developer-icons/`.

```html
<img src="assets/icons/technologies/developer-icons/java.svg" alt="Java" width="24" height="24">
```

Set `alt` to the display name, or use `alt=""` when the label appears next to the icon as text. Check the path after moving a page into a subfolder, because relative paths change with the page location.

## Not downloaded

Requested but absent from the upstream catalog at the pinned commit: Gradle, Maven, and Prometheus (`gradle.svg`, `maven.svg`, `prometheus.svg` do not exist). These were skipped rather than guessed.

Skipped to keep the set at 34:

- CSS3: `css.svg` is already available locally.
- FastAPI: not included.
- Elastic: `elasticstack.svg` is already available locally.
