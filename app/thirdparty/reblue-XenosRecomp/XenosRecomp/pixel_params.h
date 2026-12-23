#pragma once
// halowars-nx: when the console puts the pixel position and the point sprite coordinate in a pixel shader's register.
// Checked by tests/halowars/test_pixel_params.py.
#include <cstdint>

// program_control: the shader's SQ_PROGRAM_CNTL; bit 18 is the hardware's own enable (PARAM_GEN). context_misc: its
// SQ_CONTEXT_MISC, whose bits 1-2 and register byte were the only signs looked at. Halo Wars' two shaders that draw the
// fog of war's map as point sprites have the enable and nothing in context_misc: they read one fixed texel, "visible".
constexpr bool HasPixelParams(uint32_t program_control, uint32_t context_misc) {
    return (program_control & (1u << 18)) != 0 || (context_misc & 0x6) != 0 || ((context_misc >> 8) & 0xFF) != 0;
}
