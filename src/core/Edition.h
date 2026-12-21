#pragma once
#include <vector>

// Which game the loaded data is: The Age of Kings, The Conquerors, its
// expansion, or Star Wars: Galactic Battlegrounds with Clone Campaigns. The engine plays both; what differs is in their data, and the
// few figures that are not are asked here. Known by the rules' civilisations,
// so every function wants Rules::Load to have run.
namespace Core::Edition {

bool Conquerors();
bool StarWars();

// The playable civilisations, numbered from 1: 13, or The Conquerors' 18.
int CivCount();

// Whether a civilisation trains Eagle Warriors instead of cavalry, and so
// starts with one for a scout: the Aztecs and the Mayans.
bool EagleScout(int civ);

// A map of the lobby's Map Type list: its random map script, and its name in
// LANGUAGE.DLL.
struct Map {
    const char* script;
    int name;
    // Drawn by the list's Random. The real world maps are not.
    bool drawn = true;
};

// The maps offered, in the list's order; Random follows them.
const std::vector<Map>& Maps();

// The maps Random draws from: the first this many of Maps().
int DrawnMaps();

} // namespace Core::Edition
