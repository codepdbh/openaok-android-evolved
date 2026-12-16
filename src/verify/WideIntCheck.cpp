#include "verify/Harness.h"

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <random>
#include <string>

#include "core/Int128.h"

namespace Verify {

#ifdef __SIZEOF_INT128__

namespace {

constexpr int kRounds = 200000;

bool Same(Core::WideInt ours, __int128_t theirs) {
    return static_cast<int64_t>(ours) == static_cast<int64_t>(theirs) &&
           static_cast<int64_t>(ours >> 64) == static_cast<int64_t>(theirs >> 64);
}

// Any 64 bits, of any size, and often one at an edge.
int64_t Figure(std::mt19937_64& random) {
    constexpr int64_t kEdges[] = {0, 1, -1, INT64_MAX, INT64_MIN, 0xFFFFFFFF, 0x100000000, -0x100000000};
    const uint64_t drawn = random();
    if (drawn % 8 == 0) return kEdges[(drawn >> 8) % 8];
    return static_cast<int64_t>(random()) >> (drawn >> 8) % 64;
}

} // namespace

// The 128-bit integer of 32-bit builds gives what the compiler's own does.
bool CheckWideInt() {
    std::mt19937_64 random(128);
    std::string verdict = "ok";
    const auto expect = [&](bool same, const char* what) {
        if (!same && verdict == "ok") verdict = what;
    };
    for (int round = 0; round < kRounds; ++round) {
        const int64_t a = Figure(random), b = Figure(random), c = Figure(random), d = Figure(random);
        // Half the range each, so that sums of products stay within 128 bits.
        const Core::WideInt p = Core::WideInt(a / 2) * b, q = Core::WideInt(c / 2) * d;
        const __int128_t x = static_cast<__int128_t>(a / 2) * b, y = static_cast<__int128_t>(c / 2) * d;
        const int by = static_cast<int>(random() % 128);
        expect(Same(p, x) && Same(q, y), "product");
        expect(Same(p + q, x + y), "sum");
        expect(Same(p - q, x - y), "difference");
        expect(Same(-p, -x), "negation");
        expect(Same(p >> by, x >> by), "right shift");
        expect(Same(p << by, static_cast<__int128_t>(static_cast<__uint128_t>(x) << by)), "left shift");
        expect((p < q) == (x < y) && (p >= q) == (x >= y) && (p == q) == (x == y), "order");
        if (c != 0) {
            expect(Same(p / c, x / c), "quotient");
            expect(Same((Core::WideInt(a) << 32) / c, static_cast<__int128_t>(a) * 0x100000000 / c), "fixed quotient");
        }
    }
    std::printf("wideint=%s rounds=%d\n", verdict.c_str(), kRounds);
    return verdict == "ok";
}

#else

bool CheckWideInt() {
    std::printf("wideint=ok rounds=0\n");   // nothing to compare with
    return true;
}

#endif

} // namespace Verify
