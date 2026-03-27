from models import query_model
sample = "This agreement sets out services. Payment: $5000. No limitation of liability or indemnification is included."
print(query_model.analyze_and_predict_risks(sample))
