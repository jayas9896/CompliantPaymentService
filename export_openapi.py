import json
from src.app.main import app

# This script generates the openapi.json file which can be fed into 
# "openapi-generator-cli" to build client libraries for Java, Go, etc.

def export_openapi():
    print("Exporting OpenAPI Spec...")
    openapi_data = app.openapi()
    
    with open("openapi.json", "w") as f:
        json.dump(openapi_data, f, indent=4)
    
    print("✅ openapi.json generated.")
    print("\nTo generate a Java Client:")
    print("  npx @openapitools/openapi-generator-cli generate -i openapi.json -g java -o ./clients/java")
    print("\nTo generate a Python Client:")
    print("  npx @openapitools/openapi-generator-cli generate -i openapi.json -g python -o ./clients/python")

if __name__ == "__main__":
    export_openapi()
