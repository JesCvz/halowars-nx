#pragma once
// Halo Wars: this program was translated from one exact default.xex, so any other revision's data would crash it later.

#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

#include "crypto/sha256.h"

namespace halowars {

inline constexpr const char* kXexSha256 = "d52ad689ff81a19124a0cb9d7383d53dcad7a49225ee416e53dd8b666b362087";

// Empty when the folder holds the right default.xex; otherwise the message to show.
inline std::string DiscProblem(const std::filesystem::path& game) {
  const std::string wanted = "\n\nThis port needs the Halo Wars disc, version 0.0.0.10 (media ID 63AA304D).";
  std::ifstream file(game / "default.xex", std::ios::binary);
  if (!file) return "No default.xex in the game folder:\n" + game.string() + wanted;
  sha256::SHA256 hash;
  std::vector<char> block(1 << 20);
  while (file.read(block.data(), static_cast<std::streamsize>(block.size())) || file.gcount() > 0)
    hash.add(block.data(), static_cast<size_t>(file.gcount()));
  if (file.bad()) return "default.xex could not be read:\n" + game.string() + wanted;
  if (hash.getHash() != kXexSha256) return "This is another version of Halo Wars:\n" + game.string() + wanted;
  return {};
}

}  // namespace halowars
