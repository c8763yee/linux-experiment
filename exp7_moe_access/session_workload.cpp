#include "ggml-backend.h"
#include "llama.h"

#include <dlfcn.h>
#include <execinfo.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

#include <algorithm>
#include <array>
#include <cstring>
#include <fstream>
#include <iterator>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

static long long monotonic_ns() {
    timespec now{};
    clock_gettime(CLOCK_MONOTONIC, &now);
    return now.tv_sec * 1000000000LL + now.tv_nsec;
}

static struct stat model_identity{};
static bool model_identity_valid = false;

extern "C" void * mmap(void * address, size_t length, int prot, int flags, int fd, off_t offset) {
    static const auto map = reinterpret_cast<decltype(&mmap)>(dlsym(RTLD_NEXT, "mmap"));
    if (!map) std::abort();
    auto * result = map(address, length, prot, flags, fd, offset);
    if (result != MAP_FAILED && fd >= 0 && model_identity_valid) {
        struct stat file{};
        if (fstat(fd, &file) == 0 && file.st_dev == model_identity.st_dev && file.st_ino == model_identity.st_ino) {
            std::cout << "FILE_MAP " << monotonic_ns() << ' ' << reinterpret_cast<uintptr_t>(result)
                      << ' ' << length << ' ' << offset << std::endl;
        }
    }
    return result;
}

static bool router_callback(ggml_tensor * tensor, bool ask, void *) {
    constexpr std::string_view stem = "ffn_moe_topk-";
    const std::string_view name(tensor->name);
    if (name.substr(0, stem.size()) != stem) return !ask;
    const auto layer = name.substr(stem.size());
    if (layer.empty() || layer.find_first_not_of("0123456789") != layer.npos) return !ask;
    // OLMoE skips the final FFN for tokens whose logits are not requested.
    if (tensor->ne[1] == 0) return !ask;
    if (ask) return true;

    if (tensor->type != GGML_TYPE_I32 || tensor->ne[0] != 8 || tensor->ne[1] < 1) {
        throw std::runtime_error("unexpected OLMoE router tensor " + std::string(name) +
                                 " type=" + std::to_string(tensor->type) + " shape=" +
                                 std::to_string(tensor->ne[0]) + "x" + std::to_string(tensor->ne[1]));
    }
    std::vector<char> raw(ggml_nbytes(tensor));
    ggml_backend_tensor_get(tensor, raw.data(), 0, raw.size());
    std::array<int, 64> counts{};
    for (int64_t token = 0; token < tensor->ne[1]; ++token) {
        uint64_t selected = 0;
        for (int64_t rank = 0; rank < tensor->ne[0]; ++rank) {
            int32_t expert;
            const size_t offset = token * tensor->nb[1] + rank * tensor->nb[0];
            if (offset + sizeof(expert) > raw.size()) throw std::runtime_error("router tensor stride out of range");
            std::memcpy(&expert, raw.data() + offset, sizeof(expert));
            if (expert < 0 || expert >= 64 || (selected & (1ULL << expert))) {
                throw std::runtime_error("invalid or duplicated router expert");
            }
            selected |= 1ULL << expert;
            ++counts[expert];
        }
    }
    std::cout << "ROUTE " << monotonic_ns() << ' ' << name.substr(stem.size()) << ' ' << tensor->ne[1];
    for (int count : counts) std::cout << ' ' << count;
    std::cout << std::endl;
    return true;
}

static void hash_token(uint64_t & hash, llama_token token) {
    for (unsigned int shift = 0; shift < 32; shift += 8) {
        hash ^= (static_cast<uint32_t>(token) >> shift) & 255;
        hash *= 1099511628211ULL;
    }
}

constexpr uint64_t hash_seed = 14695981039346656037ULL;

// The linked CPU backend allocates its storage through this exported routine.
extern "C" ggml_backend_buffer_t ggml_backend_buft_alloc_buffer(
        ggml_backend_buffer_type_t type, size_t size) {
    static const auto allocate = reinterpret_cast<decltype(&ggml_backend_buft_alloc_buffer)>(
        dlsym(RTLD_NEXT, "ggml_backend_buft_alloc_buffer"));
    if (!allocate) std::abort();
    auto buffer = allocate(type, size);
    if (!buffer || !size) return buffer;

    void * frames[32];
    const int count = backtrace(frames, 32);
    std::string_view role = "Backend_buffer";
    for (int i = 1; i < count; ++i) {
        Dl_info info{};
        if (!dladdr(frames[i], &info) || !info.dli_sname) continue;
        const std::string_view symbol(info.dli_sname);
        if (symbol.find("llama_kv_cache") != symbol.npos) {
            role = "KV_cache";
            break;
        }
        if (symbol.find("output_reserve") != symbol.npos) {
            role = "Logits_buffer";
            break;
        }
        if (symbol.find("ggml_gallocr") != symbol.npos || symbol.find("ggml_backend_sched_") != symbol.npos) {
            role = "Compute_buffer";
            break;
        }
    }
    auto * base = ggml_backend_buffer_get_base(buffer);
    if (base) {
        std::cout << "ALLOC " << monotonic_ns() << ' ' << role << ' '
                  << ggml_backend_buffer_name(buffer) << ' ' << reinterpret_cast<uintptr_t>(buffer)
                  << ' ' << reinterpret_cast<uintptr_t>(base) << ' '
                  << ggml_backend_buffer_get_size(buffer) << std::endl;
    }
    return buffer;
}

extern "C" void ggml_backend_buffer_free(ggml_backend_buffer_t buffer) {
    static const auto release = reinterpret_cast<decltype(&ggml_backend_buffer_free)>(
        dlsym(RTLD_NEXT, "ggml_backend_buffer_free"));
    if (!release) std::abort();
    if (buffer) std::cout << "FREE " << monotonic_ns() << ' ' << reinterpret_cast<uintptr_t>(buffer) << std::endl;
    release(buffer);
}

static void wait_for(std::string_view expected) {
    std::string command;
    if (!std::getline(std::cin, command) || command != expected) {
        throw std::runtime_error("missing controller command: " + std::string(expected));
    }
}

template<class Function>
static void phase(std::string_view name, size_t tokens, Function run) {
    struct rusage before{}, after{};
    if (getrusage(RUSAGE_SELF, &before) != 0) throw std::runtime_error("getrusage before phase failed");
    std::cout << "PHASE " << monotonic_ns() << " BEGIN " << name << ' ' << tokens << std::endl;
    run();
    std::cout << "PHASE " << monotonic_ns() << " END " << name << ' ' << tokens << std::endl;
    if (getrusage(RUSAGE_SELF, &after) != 0) throw std::runtime_error("getrusage after phase failed");
    std::cout << "FAULTS " << name << ' ' << (after.ru_minflt - before.ru_minflt)
              << ' ' << (after.ru_majflt - before.ru_majflt) << std::endl;
}

int main(int argc, char ** argv) try {
    if (argc < 3 || argc > 5 || (argc == 5 && std::string_view(argv[4]) != "--router")) {
        throw std::runtime_error("usage: session_workload MODEL THREADS [PASSAGE [--router]]");
    }
    const bool sourced = argc >= 4;
    const bool capture_router = argc == 5;
    model_identity_valid = stat(argv[1], &model_identity) == 0;
    if (!model_identity_valid) throw std::runtime_error("unable to stat model file");
    const int threads = std::stoi(argv[2]);
    llama_model * model = nullptr;
    llama_context * ctx = nullptr;
    std::cout << "READY" << std::endl;
    wait_for("LOAD");
    phase("Load", 0, [&] {
        llama_backend_init();
        auto params = llama_model_default_params();
        params.n_gpu_layers = 0;
        params.load_mode = LLAMA_LOAD_MODE_MMAP;
        params.use_extra_bufts = false;
        model = llama_model_load_from_file(argv[1], params);
        if (!model) throw std::runtime_error("model load failed");

        auto cp = llama_context_default_params();
        cp.n_ctx = 4096;
        cp.n_batch = 512;
        cp.n_ubatch = 256;
        cp.n_threads = cp.n_threads_batch = threads;
        cp.offload_kqv = cp.op_offload = false;
        if (capture_router) cp.cb_eval = router_callback;
        ctx = llama_init_from_model(model, cp);
        if (!ctx) throw std::runtime_error("context initialization failed");
        llama_synchronize(ctx);
    });
    const auto * vocab = llama_model_get_vocab(model);
    auto * sampler = llama_sampler_init_greedy();
    std::vector<llama_token> end_tokens;
    for (llama_token token = 0; token < llama_vocab_n_tokens(vocab); ++token) {
        if (llama_vocab_is_eog(vocab, token)) end_tokens.push_back(token);
    }
    auto tokenize = [&](const std::string & text, bool first = false) {
        std::vector<llama_token> result(text.size() + 8);
        const int size = llama_tokenize(vocab, text.data(), text.size(), result.data(), result.size(), first, true);
        if (size <= 0) throw std::runtime_error("tokenization failed");
        result.resize(size);
        return result;
    };
    auto prompt = [&](const std::string & passage, const std::string & question, size_t size, bool reset) {
        auto prefix = tokenize(reset ? "<|user|>\n" : "\n<|user|>\n", reset);
        auto suffix = tokenize("\nQuestion: " + question + "\n<|assistant|>\n");
        auto content = tokenize(passage);
        if (prefix.size() + suffix.size() >= size) throw std::runtime_error("prompt budget too short");
        const size_t body_budget = size - prefix.size() - suffix.size();
        if (sourced && size == 2816) {
            if (content.size() < body_budget) throw std::runtime_error("vmscan passage does not fill the token budget");
            std::cout << "SOURCE_TOKENS " << prefix.size() << ' ' << content.size() << ' '
                      << body_budget << ' ' << suffix.size() << std::endl;
        }
        for (size_t i = 0, target = size - suffix.size(); prefix.size() < target; ++i) {
            prefix.push_back(content[i % content.size()]);
        }
        prefix.insert(prefix.end(), suffix.begin(), suffix.end());
        return prefix;
    };
    auto ingest = [&](llama_token * data, size_t count) {
        constexpr size_t batch_size = 512;
        for (size_t i = 0; i < count; i += batch_size) {
            llama_batch batch{};
            batch.n_tokens = std::min(batch_size, count - i);
            batch.token = data + i;
            if (llama_decode(ctx, batch) != 0) throw std::runtime_error("llama_decode failed");
        }
        llama_synchronize(ctx);
    };
    auto generate = [&](size_t count) {
        uint64_t hash = hash_seed;
        for (size_t i = 0; i < count; ++i) {
            // Suppress EOG to keep phase token budgets fixed across the observer runs.
            auto * logits = llama_get_logits_ith(ctx, -1);
            if (!logits) throw std::runtime_error("unable to read logits");
            for (const auto token : end_tokens) logits[token] = -std::numeric_limits<float>::infinity();
            auto token = llama_sampler_sample(sampler, ctx, -1);
            hash_token(hash, token);
            ingest(&token, 1);
        }
        return hash;
    };
    auto query = [&](const std::string & name, const std::string & passage, const std::string & question,
                     size_t input, size_t output, bool reset) {
        auto tokens = prompt(passage, question, input, reset);
        uint64_t input_hash = hash_seed;
        for (const auto token : tokens) hash_token(input_hash, token);
        std::cout << "TOKENS " << name << "_prefill " << input_hash << std::endl;
        std::cout << "CHECKPOINT " << name << "_prefill" << std::endl;
        wait_for("GO");
        phase(name + "_prefill", input, [&] {
            if (reset) llama_memory_clear(llama_get_memory(ctx), false);
            ingest(tokens.data(), tokens.size());
        });
        std::cout << "CHECKPOINT " << name << "_decode" << std::endl;
        wait_for("GO");
        uint64_t output_hash = hash_seed;
        phase(name + "_decode", output, [&] { output_hash = generate(output); });
        std::cout << "TOKENS " << name << "_decode " << output_hash << std::endl;
    };

    query("QA_1", "A page fault traps into the kernel. A minor fault can install a present page without disk I/O. "
          "A major fault waits for backing storage.", "Explain the two types of page faults with an example.",
          384, 96, true);
    query("QA_2", "River stations record temperature and conductivity every hour. "
          "Wind and rainfall readings are stored in a separate log.", "How would you align these logs and validate missing readings?",
          384, 96, true);
    query("QA_3", "A moving average uses a fixed window of recent values. A prefix sum can answer range sums "
          "with two reads after linear preprocessing.", "Compare the two implementations and give pseudocode.",
          384, 96, true);

    if (sourced) {
        const std::ifstream input(argv[3]);
        if (!input) throw std::runtime_error("unable to read Long Context passage");
        const std::string source(std::istreambuf_iterator<char>(input.rdbuf()), {});
        if (source.empty()) throw std::runtime_error("empty Long Context passage");
        query("Long_Context", source, "Briefly explain what Linux 6.17 mm/vmscan.c does. "
              "Describe direct reclaim, background reclaim with kswapd, and what the folio scanner does.",
              2816, 160, true);
        query("Follow_up_1", "Refer to the vmscan.c excerpts and the preceding explanation.",
              "What makes direct reclaim different from reclaim performed by kswapd?", 192, 96, false);
        query("Follow_up_2", "Use the same vmscan.c context and the discussion above.",
              "Give two reasons why a folio might not be reclaimed on a scan.", 192, 96, false);
    } else {
        std::string context;
        const char * topics[] = {"page cache", "NUMA", "working set", "routing", "writeback", "translation lookaside buffers"};
        for (int i = 0; i < 100; ++i) {
            context += "Laboratory record " + std::to_string(i + 1) + " discusses " + topics[i % 6] +
                ". We record elapsed time, resource occupancy, and reproducibility in a separate notebook. "
                "Each record uses the same input and three measurements to estimate variability.\n";
        }
        query("Long_Context", context, "Summarize the experiment design and identify two confounding variables.",
              2816, 160, true);
        query("Follow_up_1", "Refer to the laboratory records and your previous answer. Keep the same workload.",
              "How would you separate paging from CPU cache effects?", 192, 96, false);
        query("Follow_up_2", "Continue working from the same experimental records and the prior discussion.",
              "Choose two measurements to show in a report and explain their denominators.", 192, 96, false);
    }
    std::cout << "COMPLETE" << std::endl;
    wait_for("EXIT");
    llama_sampler_free(sampler);
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
    return 0;
} catch (const std::exception & error) {
    std::cerr << error.what() << '\n';
    return 1;
}
