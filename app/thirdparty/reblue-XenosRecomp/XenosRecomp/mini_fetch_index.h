// halowars-nx: a mini vertex fetch reads the vertex of the full fetch before it: the GPU keeps that fetch's address, so what
// a fetch in between loads into the index's register does not count. No dependencies, so
// tests/halowars/mini_fetch_index_test.cpp can compile it alone.
#pragma once

#include <cstdint>

// Whether a fetch into r[dstRegister] writes component 'srcComponent' (0-3) of r[srcRegister]. The destination swizzle has
// three bits a component; 7 leaves the component as it is.
inline bool fetchWritesIndex(uint32_t dstRegister, uint32_t dstSwizzle, uint32_t srcRegister, uint32_t srcComponent)
{
    return dstRegister == srcRegister && ((dstSwizzle >> (3 * srcComponent)) & 7) != 7;
}
