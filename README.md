# ☁️ Cloud Resume Challenge

Implémentation personnelle du [Cloud Resume Challenge](https://cloudresumechallenge.dev/), un projet public conçu pour démontrer des compétences concrètes en cloud AWS, infrastructure as code, développement back-end et CI/CD — au-delà d'un simple CV en ligne.

Mon CV est servi comme un site statique sur AWS, avec un compteur de visites qui s'incrémente à chaque chargement de page via une API serverless.

## Architecture

```
                        ┌─────────────┐
   Visiteur ───HTTPS───▶│ CloudFront  │
                        └──────┬──────┘
                               │ OAC (accès privé)
                               ▼
                        ┌─────────────┐
                        │  S3 (privé) │  HTML / CSS / JS
                        └─────────────┘

   script.js ───fetch───▶ API Gateway (HTTP API) ──▶ Lambda (Python) ──▶ DynamoDB
                                                                          (compteur)
```

**Frontend** : page HTML/CSS/JS statique hébergée dans un bucket S3 privé, distribuée en HTTPS par CloudFront (Origin Access Control, pas d'accès public direct au bucket).

**Backend** : API Gateway (HTTP API, moins cher que l'API REST classique) déclenche une fonction Lambda Python qui incrémente un compteur dans DynamoDB via une opération atomique (`UpdateExpression="ADD visits :inc"`), pour éviter toute race condition en cas de visites simultanées.

**Infrastructure** : entièrement définie en Terraform (`infra/`), aucune ressource créée à la main dans la console AWS.

**CI/CD** : deux pipelines GitHub Actions séparés — un pour le backend (tests Python + `terraform apply`), un pour le frontend (sync S3 + invalidation du cache CloudFront) — déclenchés uniquement quand les fichiers concernés changent.

## Stack technique

| Composant | Choix | Pourquoi |
|---|---|---|
| Hébergement statique | S3 + CloudFront (OAC) | Pas de bucket public ; HTTPS obligatoire pour le challenge |
| API | API Gateway HTTP API | Moins cher et plus simple qu'une API REST pour un seul endpoint |
| Calcul | AWS Lambda (Python 3.12) | Serverless, coût quasi nul pour ce trafic |
| Base de données | DynamoDB (PAY_PER_REQUEST) | Pas de capacité à provisionner, un seul item |
| IaC | Terraform | Reproductible, versionné, revu comme du code |
| Tests | pytest + moto | Mock complet d'AWS, aucun appel réel pendant les tests |
| CI/CD | GitHub Actions | Déploiement automatique séparé frontend/backend |

## Structure du dépôt

```
.
├── backend/
│   ├── lambda_function.py       # Logique de la Lambda
│   ├── requirements.txt
│   └── tests/
│       └── test_lambda_function.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── infra/                        # Terraform
│   ├── provider.tf
│   ├── variables.tf
│   ├── s3_frontend.tf
│   ├── cloudfront.tf
│   ├── dynamodb.tf
│   ├── lambda.tf
│   ├── api_gateway.tf
│   └── outputs.tf
└── .github/workflows/
    ├── backend.yml
    └── frontend.yml
```

## Déploiement

Le guide détaillé pas-à-pas (installation des prérequis, commandes exactes, configuration des secrets GitHub) est fourni séparément. Résumé des étapes :

1. `cd infra && terraform init && terraform apply`
2. Récupérer `api_endpoint` dans les outputs Terraform et le mettre dans `frontend/script.js`
3. `aws s3 sync frontend/ s3://<frontend_bucket>`
4. Créer une invalidation CloudFront pour voir les changements immédiatement
5. Configurer les secrets GitHub (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `FRONTEND_BUCKET`, `CLOUDFRONT_DISTRIBUTION_ID`) pour activer le déploiement automatique

## Tests

```bash
cd backend
python -m pytest tests -v
```

3 tests couvrent : l'incrémentation initiale du compteur, l'incrémentation sur plusieurs appels successifs, et la présence des en-têtes CORS.

## Coûts

Ce projet reste dans les limites du AWS Free Tier pour un usage personnel (faible trafic) : Lambda (1M requêtes gratuites/mois), DynamoDB à la demande (25 Go / 200M requêtes gratuites), CloudFront (1 To de sortie gratuit/mois), S3 (5 Go gratuits). Le seul coût quasi certain est marginal : quelques centimes par mois liés au stockage S3 au-delà du strict nécessaire.

## Ce que ce projet démontre

- Infrastructure as Code de bout en bout (aucun clic dans la console AWS)
- Architecture serverless sécurisée (bucket privé, accès via OAC uniquement, IAM à privilège minimal)
- Tests automatisés d'une fonction Lambda sans dépendance à un compte AWS réel
- Pipelines CI/CD séparés par domaine de responsabilité (frontend / backend)
