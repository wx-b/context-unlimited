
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
