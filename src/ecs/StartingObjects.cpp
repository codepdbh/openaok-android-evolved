#include "ecs/StartingObjects.h"

#include <algorithm>
#include <cstdlib>

#include "core/ConfigManager.h"
#include "core/Edition.h"
#include "core/Random.h"
#include "core/Rules.h"
#include "ecs/BuildingGeometry.h"
#include "ecs/Buildings.h"
#include "ecs/Players.h"
#include "ecs/Units.h"
#include "ecs/Walls.h"

namespace ECS::StartingObjects {

namespace {

namespace R = Core::Rules;

// The Gate button, whose kin turn to the wall each is put on.
constexpr const char* kGate = "GTAX2";
// The Town Center's button, and the unit the scripts name.
constexpr const char* kTownCenterButton = "RTWC1X";

// Spots tried for a building at its own distances, and then at each tile
// further out, up to this many.
constexpr int kTries = 200;
constexpr int kWiden = 6;
// How far along its side from the middle a ring's gate may be put.
constexpr int kGateSlide = 5;
// Spots tried for a scattered villager before its distance is eased by a tile.
constexpr int kScatterTries = 400;
// The map's rim, where nothing is put.
constexpr int kRim = 2;

Core::Random Stream(uint32_t seed, Core::PlayerId player, uint64_t salt) {
    return Core::Random((static_cast<uint64_t>(seed) ^ salt) + static_cast<uint64_t>(player) * 0x9E3779B97F4A7C15ull);
}

int Squared(int dx, int dy) { return dx * dx + dy * dy; }

void PutWalls(entt::registry& registry, Physics::Grid& grid, const Group& wall, Core::PlayerId player, int cx, int cy) {
    std::vector<std::pair<int, int>> stands;
    for (const auto& [x, y] : Ring(wall, cx, cy, grid.GetWidth(), grid.GetHeight())) {
        if (!Buildings::CanPlace(grid, wall.unit_id, x, y)) continue;
        if (Buildings::Place(registry, grid, wall.unit_id, player, x, y, true) != entt::null) stands.emplace_back(x, y);
    }
    const int button = Core::ConfigManager::Get().GetUnitIdByName(kGate);
    const int out = (wall.nearest + wall.furthest) / 2;
    constexpr int kSides[4][2] = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}};
    for (const auto& side : kSides) {
        bool put = false;
        for (int step = 0; step <= 2 * kGateSlide && !put; ++step) {
            const int slide = (step % 2 == 0 ? 1 : -1) * ((step + 1) / 2);
            const int x = cx + side[0] * out + side[1] * slide;
            const int y = cy + side[1] * out + side[0] * slide;
            const int gate = Walls::GateFor(registry, player, button, x, y);
            // Only where the whole of it replaces wall.
            bool on_wall = true;
            Buildings::ForEachFootprintTile(Buildings::PlacedUnit(gate), x, y, [&](int tx, int ty) {
                on_wall = on_wall && std::find(stands.begin(), stands.end(), std::make_pair(tx, ty)) != stands.end();
            });
            if (!on_wall) continue;
            Walls::ClearForGate(registry, grid, player, gate, x, y);
            put = Buildings::Place(registry, grid, gate, player, x, y, true) != entt::null;
        }
    }
}

void PutBuildings(entt::registry& registry, Physics::Grid& grid, const Group& group, Core::PlayerId player,
                  int cx, int cy, Core::Random& rng) {
    std::vector<std::pair<int, int>> put;
    for (int i = 0; i < group.count; ++i) {
        bool done = false;
        for (int wider = 0; wider <= kWiden && !done; ++wider) {
            const int reach = group.furthest + wider;
            for (int attempt = 0; attempt < kTries && !done; ++attempt) {
                const int dx = rng.NextRange(-reach, reach), dy = rng.NextRange(-reach, reach);
                const int d = Squared(dx, dy);
                if (d < Squared(group.nearest, 0) || d > Squared(reach, 0)) continue;
                const int x = cx + dx, y = cy + dy;
                const bool clear = std::none_of(put.begin(), put.end(), [&](const std::pair<int, int>& other) {
                    return Squared(x - other.first, y - other.second) < Squared(group.apart, 0);
                });
                if (!clear || !Buildings::CanPlace(grid, group.unit_id, x, y)) continue;
                done = Buildings::Place(registry, grid, group.unit_id, player, x, y, true) != entt::null;
                if (done) put.emplace_back(x, y);
            }
        }
    }
}

// The tiles a unit can walk to from a tile, by tile index.
std::vector<uint8_t> Land(const Physics::Grid& grid, int cx, int cy) {
    const int width = grid.GetWidth();
    std::vector<uint8_t> reached(static_cast<size_t>(width) * static_cast<size_t>(grid.GetHeight()), 0);
    std::vector<std::pair<int, int>> open;
    auto visit = [&](int x, int y) {
        if (!grid.InBounds(x, y) || !grid.IsWalkable(x, y)) return;
        uint8_t& seen = reached[static_cast<size_t>(y * width + x)];
        if (seen) return;
        seen = 1;
        open.emplace_back(x, y);
    };
    visit(cx, cy);
    while (!open.empty()) {
        const auto [x, y] = open.back();
        open.pop_back();
        visit(x + 1, y);
        visit(x - 1, y);
        visit(x, y + 1);
        visit(x, y - 1);
    }
    return reached;
}

} // namespace

Start Read(const Core::RMSScript& script) {
    Start start;
    const Core::RMSSection* objects = script.GetSection("OBJECTS_GENERATION");
    if (!Core::Edition::Conquerors() || objects == nullptr) return start;
    auto& cfg = Core::ConfigManager::Get();
    const int town_center = cfg.GetUnitIdByName("RTWC");
    const int villager = cfg.GetUnitIdByName("VMBAS");
    const int castle = cfg.GetUnitIdByName("CSTL");
    bool has_town_center = false;
    bool has_villagers = false;
    for (const Core::RMSCommand& command : objects->commands) {
        if (command.name != "create_object" || !command.HasAttribute("set_place_for_every_player") ||
            command.HasAttribute("set_gaia_object_only")) {
            continue;
        }
        Group group;
        group.unit_id = command.Value();
        group.count = std::max(1, command.Attribute("number_of_objects", 1));
        group.nearest = std::max(0, command.Attribute("min_distance_to_players", 0));
        group.furthest = std::max(group.nearest, command.Attribute("max_distance_to_players", 0));
        group.apart = std::max({0, command.Attribute("min_distance_group_placement", 0),
                                command.Attribute("temp_min_distance_group_placement", 0)});
        if (group.unit_id == town_center) {
            has_town_center = true;
        } else if (group.unit_id == villager) {
            has_villagers = true;
            start.apart = std::max(start.apart, group.apart);
        } else if (Walls::IsWall(group.unit_id)) {
            start.walls.push_back(group);
        } else if (const R::UnitRules* rules = R::Unit(group.unit_id);
                   rules != nullptr && rules->type == 80 && group.unit_id != castle) {
            // Regicide's Castle is the game type's own (ecs/Simulation).
            start.buildings.push_back(group);
        }
    }
    start.nomad = has_villagers && !has_town_center;
    return start;
}

std::vector<std::pair<int, int>> Ring(const Group& wall, int cx, int cy, int width, int height) {
    const int out = (wall.nearest + wall.furthest) / 2;
    // Half of a straight side: the corners stay within the distances asked.
    const int half = out * 2 / 5;
    const int corners[8][2] = {{out, -half}, {out, half},   {half, out},   {-half, out},
                               {-out, half}, {-out, -half}, {-half, -out}, {half, -out}};
    auto on_map = [&](const int (&corner)[2]) {
        return std::make_pair(std::clamp(cx + corner[0], kRim, width - 1 - kRim),
                              std::clamp(cy + corner[1], kRim, height - 1 - kRim));
    };
    std::vector<std::pair<int, int>> tiles;
    for (int i = 0; i < 8; ++i) {
        const auto from = on_map(corners[i]);
        const auto to = on_map(corners[(i + 1) % 8]);
        for (const auto& tile : Walls::Line(from.first, from.second, to.first, to.second)) {
            if (std::find(tiles.begin(), tiles.end(), tile) == tiles.end()) tiles.push_back(tile);
        }
    }
    return tiles;
}

void Place(entt::registry& registry, Physics::Grid& grid, const Start& start, Core::PlayerId player,
           int cx, int cy, uint32_t seed) {
    for (const Group& wall : start.walls) PutWalls(registry, grid, wall, player, cx, cy);
    Core::Random rng = Stream(seed, player, 0xA5A3F0E1ull);
    for (const Group& group : start.buildings) PutBuildings(registry, grid, group, player, cx, cy, rng);
}

std::pair<int, int> Scatter(entt::registry& registry, const Physics::Grid& grid, const Start& start,
                            Core::PlayerId player, const std::vector<int>& units, int cx, int cy,
                            uint32_t seed, std::vector<std::pair<int, int>>& taken) {
    std::pair<int, int> first{cx, cy};
    const std::vector<uint8_t> land = Land(grid, cx, cy);
    Core::Random rng = Stream(seed, player, 0x4E4F4D41ull);
    bool any = false;
    for (int unit : units) {
        bool done = false;
        for (int apart = start.apart; apart >= 0 && !done; --apart) {
            for (int attempt = 0; attempt < kScatterTries && !done; ++attempt) {
                const int x = rng.NextRange(kRim, grid.GetWidth() - 1 - kRim);
                const int y = rng.NextRange(kRim, grid.GetHeight() - 1 - kRim);
                if (!land[static_cast<size_t>(y * grid.GetWidth() + x)]) continue;
                const bool clear = std::none_of(taken.begin(), taken.end(), [&](const std::pair<int, int>& other) {
                    return Squared(x - other.first, y - other.second) < Squared(std::max(1, apart), 0);
                });
                if (!clear) continue;
                Units::Spawn(registry, unit, player, {Core::Fixed32(x), Core::Fixed32(y)});
                taken.emplace_back(x, y);
                if (!any) first = {x, y};
                any = done = true;
            }
        }
    }

    Players::Player* seat = Players::Find(registry, player);
    const int button = Core::ConfigManager::Get().GetUnitIdByName(kTownCenterButton);
    if (seat != nullptr && button >= 0 && button < static_cast<int>(seat->units.size())) {
        R::UnitRules& rules = seat->units[static_cast<size_t>(button)];
        rules.enabled = true;
        for (int i = 0; i < rules.cost_count; ++i) {
            if (!rules.costs[i].paid) continue;
            Players::AddResource(*seat, rules.costs[i].resource, Core::Fixed32(rules.costs[i].amount));
        }
    }
    return first;
}

} // namespace ECS::StartingObjects
