#include "llama.h"

#include <cstdlib>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

static long long monotonic_ns() {
    timespec now{};
    clock_gettime(CLOCK_MONOTONIC, &now);
    return now.tv_sec * 1000000000LL + now.tv_nsec;
}

int main(int argc, char ** argv) try {
    if (argc != 6) throw std::runtime_error("usage: workload MODEL PHASE THREADS UNITS PROMPT_OFFSET");
    const std::string phase = argv[2];
    const int threads = std::stoi(argv[3]);
    const int units = std::stoi(argv[4]);
    const int prompt_offset = std::stoi(argv[5]);
    if ((phase != "prefill" && phase != "decode") || threads < 1 || units < 1 ||
        (phase == "decode" && units > 2048) || prompt_offset < 0 || prompt_offset > 1024) {
        throw std::runtime_error("invalid workload parameters");
    }

    llama_backend_init();
    auto model_params = llama_model_default_params();
    model_params.n_gpu_layers = 0;
    model_params.load_mode = LLAMA_LOAD_MODE_MMAP;
    model_params.use_extra_bufts = false;
    auto * model = llama_model_load_from_file(argv[1], model_params);
    if (!model) throw std::runtime_error("model load failed");

    auto ctx_params = llama_context_default_params();
    ctx_params.n_ctx = 4096;
    ctx_params.n_batch = 512;
    ctx_params.n_ubatch = 256;
    ctx_params.n_threads = ctx_params.n_threads_batch = threads;
    ctx_params.offload_kqv = ctx_params.op_offload = false;
    auto * ctx = llama_init_from_model(model, ctx_params);
    if (!ctx) throw std::runtime_error("context initialization failed");

    const std::string paragraph =
        "A university lab is studying how operating systems manage memory. "
        "The report compares page tables, file caches, and hardware counters. "
        "Design a controlled experiment with repeatable measurements and describe uncertainty.\n"
        "Across the coast, a botanist records flowering dates, wind direction, and rainfall. "
        "The observations are grouped by season and summarized in a field notebook.\n"
        "Example code: def moving_average(values, width): return [sum(values[i:i+width])/width "
        "for i in range(len(values)-width+1)]\n";
    std::string prompt;
    for (int i = 0; i < 32; ++i) prompt += paragraph;
    std::vector<llama_token> tokens(prompt.size());
    const int n = llama_tokenize(llama_model_get_vocab(model), prompt.data(), prompt.size(),
                                 tokens.data(), tokens.size(), true, false);
    constexpr int prompt_tokens = 512;
    if (n < prompt_offset + prompt_tokens) throw std::runtime_error("prompt too short");

    auto * sampler = llama_sampler_init_greedy();
    auto process = [&](llama_token * data, int count) {
        llama_batch batch{};
        batch.n_tokens = count;
        batch.token = data;
        if (llama_decode(ctx, batch) != 0) throw std::runtime_error("llama_decode failed");
    };
    auto prefill = [&] {
        llama_memory_clear(llama_get_memory(ctx), false);
        process(tokens.data() + prompt_offset, prompt_tokens);
    };
    auto generate = [&](int count) {
        for (int i = 0; i < count; ++i) {
            auto token = llama_sampler_sample(sampler, ctx, -1);
            // Keep the number of decode steps identical across measurement arms.
            process(&token, 1);
        }
    };
    prefill();
    if (phase == "decode") generate(32);
    llama_synchronize(ctx);

    std::cout << "READY" << std::endl;
    std::string command;
    if (!std::getline(std::cin, command) || command != "GO") return 2;
    const auto start = monotonic_ns();
    if (phase == "decode") {
        generate(units);
    } else {
        for (int i = 0; i < units; ++i) prefill();
    }
    llama_synchronize(ctx);
    const auto end = monotonic_ns();
    std::cout << "DONE " << start << ' ' << end << ' '
              << (phase == "decode" ? units : units * prompt_tokens) << std::endl;
    std::getline(std::cin, command);

    llama_sampler_free(sampler);
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
    return 0;
} catch (const std::exception & error) {
    std::cerr << error.what() << '\n';
    return 1;
}
