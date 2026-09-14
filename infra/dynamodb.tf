# Table à la demande (on-demand) : pas de capacité à provisionner à l'avance,
# facturation au nombre réel de requêtes - parfait pour un trafic imprévisible
# comme celui d'un CV personnel.

resource "aws_dynamodb_table" "visitor_counter" {
  name         = "${var.project_name}-visitor-counter"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }
}
