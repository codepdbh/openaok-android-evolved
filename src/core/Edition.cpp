#include "core/Edition.h"

#include <algorithm>

#include "core/Rules.h"

namespace Core::Edition {

namespace {

constexpr int kKingsCivs = 13;
constexpr int kAztecs = 15;
constexpr int kMayans = 16;

const std::vector<Map> kKingsMaps = {
    {"Arabia", 10875},       {"Archipelago", 10876}, {"Baltic", 10877},      {"Black Forest", 10878},
    {"Coastal", 10879},      {"Continental", 10880}, {"Crater Lake", 10881}, {"Fortress", 10882},
    {"Gold Rush", 10883},    {"Highland", 10884},    {"Islands", 10885},     {"Mediterranean", 10886},
    {"Migration", 10887},    {"Rivers", 10888},      {"Team Islands", 10889},
};

const std::vector<Map> kConquerorsMaps = {
    {"Arabia", 10875},       {"Archipelago", 10876}, {"Arena", 10895},       {"Baltic", 10877},
    {"Black Forest", 10878}, {"Coastal", 10879},     {"Continental", 10880}, {"Crater Lake", 10881},
    {"Fortress", 10882},     {"Ghost Lake", 10898},  {"Gold Rush", 10883},   {"Highland", 10884},
    {"Islands", 10885},      {"Mediterranean", 10886}, {"Migration", 10887}, {"Mongolia", 10892},
    {"Nomad", 10901},        {"Oasis", 10897},       {"Rivers", 10888},      {"Salt Marsh", 10893},
    {"Scandinavia", 10891},  {"Team Islands", 10889}, {"Yucatan", 10894},
    // The real world maps.
    {"World Spain", 13544, false},     {"World Britain", 13545, false},   {"World Mideast", 13546, false},
    {"World Texas", 13547, false},     {"World Italy", 13548, false},     {"World Caribbean", 13549, false},
    {"World France", 13550, false},    {"World Norse Lands", 13551, false}, {"World Japan", 13552, false},
    {"World Byzantium", 13553, false},
};

// Galactic Battlegrounds' maps known so far (tools/data/extract_terrain_data.py).
const std::vector<Map> kStarWarsMaps = {
    {"Desert", 10875},      {"Motherlode", 10897},       {"Ice Lake", 10898},
    {"Raiders", 10901},     {"Space Mass", 10902},       {"Space Satellites", 10903},
    {"Team Space Satellites", 10905},
};

} // namespace

int CivCount() {
    // Civ 0 is Gaia.
    const int civs = static_cast<int>(Rules::Get().civs.size()) - 1;
    return civs > 0 ? civs : kKingsCivs;
}

bool Conquerors() { return CivCount() > kKingsCivs; }

bool StarWars() { return Rules::Get().star_wars; }

bool EagleScout(int civ) { return Conquerors() && (civ == kAztecs || civ == kMayans); }

const std::vector<Map>& Maps() {
    if (StarWars()) return kStarWarsMaps;
    return Conquerors() ? kConquerorsMaps : kKingsMaps;
}

int DrawnMaps() {
    const auto& maps = Maps();
    return static_cast<int>(std::count_if(maps.begin(), maps.end(), [](const Map& m) { return m.drawn; }));
}

} // namespace Core::Edition
