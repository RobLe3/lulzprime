// Offline reference producer, not a binding or part of LULZprime.
#include <primesieve.hpp>
#include <array>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    const std::string profile(argv[1]);
    if (profile != "reach4" && profile != "reach100") return 2;
    const bool wide = profile == "reach100";
    const std::uint64_t stride = wide ? 33554 : 1024;
    const std::uint64_t end = wide ? 2760804562091ULL : 111077775527ULL;
    const std::uint64_t count = wide ? 2980352 : 4447744;
    primesieve::set_num_threads(1);
    primesieve::iterator source(2, end);
    std::uint64_t value = 0;
    for (std::uint64_t slot = 0; slot < count; ++slot) {
        const auto steps = slot == 0 ? 1 : stride;
        for (std::uint64_t j = 0; j < steps; ++j) value = source.next_prime();
        if (value > end || (slot == 0 && value != 2)) return 3;
        std::array<unsigned char, 8> bytes{};
        for (unsigned j = 0; j < bytes.size(); ++j)
            bytes[j] = static_cast<unsigned char>(value >> (8 * j));
        if (std::fwrite(bytes.data(), 1, bytes.size(), stdout) != bytes.size()) return 4;
    }
    return value == end && std::fflush(stdout) == 0 ? 0 : 5;
}
