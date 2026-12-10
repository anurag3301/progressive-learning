// cpp19: one checksum (Adler-32, RFC 1950), written three ways.
#pragma once
#include <concepts>
#include <cstddef>
#include <cstdint>
#include <ranges>
#include <type_traits>

// 1. unconstrained: accepts anything, complains (if at all) deep inside the body
template <class R>
std::uint32_t checksum_any(const R& r) {
    std::uint32_t a = 1, b = 0;
    for (auto x : r) {
        a = (a + static_cast<unsigned char>(x)) % 65521;
        b = (b + a) % 65521;
    }
    return b << 16 | a;
}

// 2. before C++20: SFINAE with enable_if
template <class R,
          class V = std::remove_cvref_t<decltype(*std::begin(std::declval<const R&>()))>,
          std::enable_if_t<sizeof(V) == 1 && (std::is_integral_v<V> || std::is_same_v<V, std::byte>), int> = 0>
std::uint32_t checksum_sfinae(const R& r) {
    return checksum_any(r);
}

// 3. C++20: name the requirement
template <class T>
concept Byte = (std::integral<T> && sizeof(T) == 1) || std::same_as<T, std::byte>;

template <class R>
concept ByteRange = std::ranges::input_range<R> && Byte<std::ranges::range_value_t<R>>;

template <ByteRange R>
std::uint32_t checksum(const R& r) {
    return checksum_any(r);
}
