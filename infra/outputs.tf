# Valeurs affichées après `terraform apply`, réutilisées pour configurer le
# frontend (URL de l'API) et pour vérifier/déployer le site (bucket, domaine).

output "cloudfront_domain_name" {
  description = "Domaine CloudFront à ouvrir dans un navigateur pour voir le site"
  value       = aws_cloudfront_distribution.site.domain_name
}

output "cloudfront_distribution_id" {
  description = "ID de la distribution CloudFront, utilisé pour invalider le cache après un déploiement"
  value       = aws_cloudfront_distribution.site.id
}

output "api_endpoint" {
  description = "URL de base de l'API HTTP (à mettre dans frontend/script.js)"
  value       = aws_apigatewayv2_stage.default.invoke_url
}

output "frontend_bucket" {
  description = "Nom du bucket S3 qui contient les fichiers du frontend"
  value       = aws_s3_bucket.frontend.bucket
}

output "dynamodb_table_name" {
  description = "Nom de la table DynamoDB du compteur de visites"
  value       = aws_dynamodb_table.visitor_counter.name
}
