#include <array>
#include <charconv>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

// SHA-256 is calculated by the standard system utility when available is not
// assumed; the generator leaves hashing to the validator for portable builds.
// The metadata hash is populated by the companion Python helper.

namespace fs = std::filesystem;

std::uint64_t parse_u64(const std::string& text, const std::string& name) {
    if (text.empty()) throw std::runtime_error(name + " must not be empty");
    std::size_t start = text[0] == '+' ? 1 : 0;
    if (start == text.size() || text[start] == '-')
        throw std::runtime_error(name + " must be an unsigned 64-bit integer");

    int base = 10;
    if (text.compare(start, 2, "0x") == 0 || text.compare(start, 2, "0X") == 0) {
        base = 16;
        start += 2;
    } else if (text.compare(start, 2, "0o") == 0 || text.compare(start, 2, "0O") == 0) {
        base = 8;
        start += 2;
    } else if (text.compare(start, 2, "0b") == 0 || text.compare(start, 2, "0B") == 0) {
        base = 2;
        start += 2;
    }
    if (start == text.size()) throw std::runtime_error("invalid value for " + name);

    std::uint64_t value = 0;
    const char* first = text.data() + start;
    const char* last = text.data() + text.size();
    const auto parsed = std::from_chars(first, last, value, base);
    if (parsed.ec != std::errc{} || parsed.ptr != last)
        throw std::runtime_error("invalid unsigned 64-bit value for " + name + ": " + text);
    return value;
}
constexpr std::uint64_t WIDTH = 1024;
constexpr std::uint64_t HEIGHT = 1024;
constexpr std::uint64_t BUCKET_COUNT = WIDTH * HEIGHT;
constexpr std::uint64_t BUCKET_MASK = BUCKET_COUNT - 1;

std::uint64_t splitmix64_next(std::uint64_t& state) {
    state += UINT64_C(0x9E3779B97F4A7C15);
    std::uint64_t z = state;
    z = (z ^ (z >> 30)) * UINT64_C(0xBF58476D1CE4E5B9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94D049BB133111EB);
    return z ^ (z >> 31);
}

void write_u64_le(std::ofstream& out, std::uint64_t value) {
    std::array<char, 8> bytes{};
    for (unsigned i = 0; i < 8; ++i)
        bytes[i] = static_cast<char>((value >> (i * 8)) & 0xFF);
    out.write(bytes.data(), static_cast<std::streamsize>(bytes.size()));
}

int main(int argc, char** argv) {
    fs::path out_dir = "results/cpp";
    std::uint64_t seed = 0;
    std::uint64_t samples = 16'777'216;

    try {
        for (int i = 1; i < argc; ++i) {
            const std::string arg = argv[i];
            if ((arg == "--out" || arg == "--seed" || arg == "--samples") && i + 1 >= argc)
                throw std::runtime_error("missing value for " + arg);
            if (arg == "--out") out_dir = argv[++i];
            else if (arg == "--seed") seed = parse_u64(argv[++i], "--seed");
            else if (arg == "--samples") samples = parse_u64(argv[++i], "--samples");
            else if (arg == "--help") {
                std::cout << "Usage: frequency-generator [--out DIR] [--seed N] [--samples N]\n";
                return 0;
            } else throw std::runtime_error("unknown argument: " + arg);
        }
        if (samples == 0) throw std::runtime_error("--samples must be greater than zero");

        std::vector<std::uint64_t> counts(static_cast<std::size_t>(BUCKET_COUNT), 0);
        std::uint64_t state = seed;
        for (std::uint64_t i = 0; i < samples; ++i)
            ++counts[static_cast<std::size_t>(splitmix64_next(state) & BUCKET_MASK)];

        fs::create_directories(out_dir);
        const fs::path binary_path = out_dir / "counts.bin";
        std::ofstream binary(binary_path, std::ios::binary);
        if (!binary) throw std::runtime_error("cannot open counts.bin for writing");
        for (const auto count : counts) write_u64_le(binary, count);
        binary.close();
        if (!binary) throw std::runtime_error("failed while writing counts.bin");

        std::ofstream metadata(out_dir / "metadata.json");
        if (!metadata) throw std::runtime_error("cannot write metadata.json");
        metadata << "{\n"
                 << "  \"format\": \"orb-frequency-map-v1\",\n"
                 << "  \"algorithm\": \"splitmix64-v1\",\n"
                 << "  \"seed\": " << seed << ",\n"
                 << "  \"samples\": " << samples << ",\n"
                 << "  \"width\": " << WIDTH << ",\n"
                 << "  \"height\": " << HEIGHT << ",\n"
                 << "  \"bucket_count\": " << BUCKET_COUNT << ",\n"
                 << "  \"bucket_mapping\": \"output & 0xFFFFF\",\n"
                 << "  \"counts_file\": \"counts.bin\",\n"
                 << "  \"generator\": \"cpp17\"\n"
                 << "}\n";
        std::cout << "Wrote " << binary_path.string() << "; samples=" << samples << "\n";
    } catch (const std::exception& error) {
        std::cerr << "error: " << error.what() << "\n";
        return 1;
    }
    return 0;
}
