from mindee import ClientV2, InferenceParameters, PathInput

# ======================
# CONFIG
# ======================
API_KEY = "md_GCxZkwL4xJHB3JSdgxo5rb8yZlP_mrIRf7jQkDUOu-o"

MODEL_ID = "4c3c56a3-0188-40e0-96ba-0a49ee17ad79"

# ======================
# CORE FUNCTION
# ======================
def run_invoice_inference(input_path):

    client = ClientV2(API_KEY)

    params = InferenceParameters(
        model_id=MODEL_ID,
        raw_text=True,
        polygon=True,
        confidence=True
    )

    input_source = PathInput(input_path)

    response = client.enqueue_and_get_inference(
        input_source,
        params
    )

    return response