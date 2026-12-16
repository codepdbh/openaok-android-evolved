#pragma once
#include <compare>
#include <cstdint>

namespace Core {

// A signed 128-bit integer for compilers without one, which on 32-bit
// processors is all of them: what the fixed point and its geometry need, with
// the same results as the compiler's own type.
class WideInt {
public:
    constexpr WideInt() = default;
    constexpr WideInt(int64_t v) : low(static_cast<uint64_t>(v)), high(v < 0 ? -1 : 0) {}

    constexpr explicit operator int64_t() const { return static_cast<int64_t>(low); }
    constexpr explicit operator int() const { return static_cast<int>(low); }

    friend constexpr WideInt operator+(WideInt a, WideInt b) {
        const uint64_t sum = a.low + b.low;
        return Of(sum, Bits(a) + Bits(b) + (sum < a.low ? 1 : 0));
    }

    friend constexpr WideInt operator-(WideInt a, WideInt b) {
        return Of(a.low - b.low, Bits(a) - Bits(b) - (a.low < b.low ? 1 : 0));
    }

    constexpr WideInt operator-() const { return WideInt() - *this; }

    friend constexpr WideInt operator*(WideInt a, WideInt b) {
        // The low halves' whole product, from four of 32 bits by 32; of the
        // high halves only what stays within 128 bits.
        const uint64_t a0 = a.low & kHalf, a1 = a.low >> 32;
        const uint64_t b0 = b.low & kHalf, b1 = b.low >> 32;
        const uint64_t p00 = a0 * b0, p01 = a0 * b1, p10 = a1 * b0, p11 = a1 * b1;
        const uint64_t middle = (p00 >> 32) + (p01 & kHalf) + (p10 & kHalf);
        return Of((p00 & kHalf) | (middle << 32),
                  p11 + (p01 >> 32) + (p10 >> 32) + (middle >> 32) + a.low * Bits(b) + Bits(a) * b.low);
    }

    // By 64 bits, towards zero.
    friend constexpr WideInt operator/(WideInt a, int64_t b) {
        const bool negative = (a.high < 0) != (b < 0);
        const WideInt whole = a.high < 0 ? -a : a;
        const uint64_t by = b < 0 ? 0 - static_cast<uint64_t>(b) : static_cast<uint64_t>(b);
        const uint64_t top = Bits(whole) / by;
        const WideInt quotient = Of(Divided(Bits(whole) % by, whole.low, by), top);
        return negative ? -quotient : quotient;
    }

    // By 0 to 127 places; right shifts keep the sign.
    friend constexpr WideInt operator<<(WideInt a, int by) {
        if (by == 0) return a;
        if (by >= 64) return Of(0, a.low << (by - 64));
        return Of(a.low << by, (Bits(a) << by) | (a.low >> (64 - by)));
    }

    friend constexpr WideInt operator>>(WideInt a, int by) {
        if (by == 0) return a;
        if (by >= 64) return Of(static_cast<uint64_t>(a.high >> (by - 64)), a.high < 0 ? ~uint64_t{0} : 0);
        return Of((a.low >> by) | (Bits(a) << (64 - by)), static_cast<uint64_t>(a.high >> by));
    }

    friend constexpr bool operator==(WideInt a, WideInt b) = default;

    friend constexpr std::strong_ordering operator<=>(WideInt a, WideInt b) {
        return a.high != b.high ? a.high <=> b.high : a.low <=> b.low;
    }

private:
    static constexpr uint64_t kHalf = 0xFFFFFFFF;

    uint64_t low = 0;
    int64_t high = 0;

    static constexpr uint64_t Bits(WideInt a) { return static_cast<uint64_t>(a.high); }

    static constexpr WideInt Of(uint64_t low, uint64_t high) {
        WideInt made;
        made.low = low;
        made.high = static_cast<int64_t>(high);
        return made;
    }

    // high:low over `by`, high being less than it: long division in two
    // 32-bit digits (Knuth's algorithm D).
    static constexpr uint64_t Divided(uint64_t high, uint64_t low, uint64_t by) {
        if (high == 0) return low / by;
        int up = 0;
        while ((by >> 63) == 0) {
            by <<= 1;
            ++up;
        }
        if (up > 0) {
            high = (high << up) | (low >> (64 - up));
            low <<= up;
        }
        const uint64_t first = Digit(high, low >> 32, by);
        const uint64_t rest = ((high << 32) | (low >> 32)) - first * by;
        return (first << 32) | Digit(rest, low & kHalf, by);
    }

    // One digit: `rest` followed by the 32 bits `next`, over `by`, whose top
    // bit is set.
    static constexpr uint64_t Digit(uint64_t rest, uint64_t next, uint64_t by) {
        const uint64_t b1 = by >> 32, b0 = by & kHalf;
        uint64_t digit = rest / b1, left = rest % b1;
        while (digit > kHalf || digit * b0 > ((left << 32) | next)) {
            --digit;
            left += b1;
            if (left > kHalf) break;
        }
        return digit;
    }
};

// OPENAOK_WIDE_INT defined: the class above even where the compiler has its
// own, to check one against the other.
#if defined(__SIZEOF_INT128__) && !defined(OPENAOK_WIDE_INT)
using Int128 = __int128_t;
#else
using Int128 = WideInt;
#endif

} // namespace Core
