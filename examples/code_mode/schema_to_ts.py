import json
import os

def generate_ts():
    schema_path = "../../schemas/rlm.solve.request.v1.json"
    if not os.path.exists(schema_path):
        print("Schema not found")
        return

    with open(schema_path, "r") as f:
        schema = json.load(f)

    # Simple manual mapping for this specific schema
    ts_content = """
/**
 * Generated from rlm.solve.request.v1.json
 */
export interface RLMSolveRequest {
    query: string;
    text?: string;
    globs?: string[];
    provider_preset?: "openai" | "openrouter" | "ollama_local" | "vllm_local" | "litellm_proxy";
    environment?: "local" | "docker" | "modal" | "prime";
    rlm?: {
        model_name?: string;
        other_model_name?: string;
        max_iterations?: number;
        temperature?: number;
    };
}

export interface RLMSolveResult {
    status: "ok" | "partial" | "error";
    answer?: string;
    metrics?: {
        wall_time_sec: number;
        token_usage?: {
            input_tokens: number;
            output_tokens: number;
            total_tokens: number;
        };
    };
}
"""
    with open("rlm_types.ts", "w") as f:
        f.write(ts_content)
    print("Generated rlm_types.ts")

if __name__ == "__main__":
    generate_ts()
