#include "gguf.h"

#include <iostream>
#include <string>

int main(int argc, char ** argv) {
    if (argc != 2) return 2;
    auto * gguf = gguf_init_from_file(argv[1], {true, nullptr});
    if (!gguf) return 1;
    std::cout << "tensor,start_byte,end_byte,experts\n";
    for (int64_t i = 0; i < gguf_get_n_tensors(gguf); ++i) {
        const std::string name = gguf_get_tensor_name(gguf, i);
        const auto start = gguf_get_data_offset(gguf) + gguf_get_tensor_offset(gguf, i);
        const auto end = start + gguf_get_tensor_size(gguf, i);
        const auto ne = gguf_get_tensor_ne(gguf, i);
        const auto experts = name.find("_exps.weight") != std::string::npos ? ne[2] : 0;
        std::cout << name << ',' << start << ',' << end << ',' << experts << '\n';
    }
    gguf_free(gguf);
}
