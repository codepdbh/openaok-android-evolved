#pragma once
#include <cstdint>
#include <utility>
#include <vector>

#include <entt/entt.hpp>

#include "core/RMSParser.h"
#include "core/Types.h"
#include "physics/Grid.h"

// What a random map script of The Conquerors gives each player beyond the
// usual start: Arena's ring of walls, Fortress's walls, towers, houses,
// barracks and farms, and Nomad's lack of a Town Center and a scout. The Age
// of Kings' scripts are not asked: its players all start alike.
namespace ECS::StartingObjects {

// Buildings placed about the Town Center, between two distances from it in
// tiles and, when asked, at least `apart` from each other.
struct Group {
    int unit_id = -1;
    int count = 1;
    int nearest = 0;
    int furthest = 0;
    int apart = 0;
};

struct Start {
    // Nomad: no Town Center or scout, the villagers scattered over the land
    // at least `apart` tiles from one another.
    bool nomad = false;
    int apart = 0;
    std::vector<Group> walls;
    std::vector<Group> buildings;
};

// What `script` gives. The usual start for The Age of Kings' data.
Start Read(const Core::RMSScript& script);

// The tiles of a ring of walls about a start, in order round it: an octagon
// midway between the group's distances, kept on a map of the given size.
std::vector<std::pair<int, int>> Ring(const Group& wall, int cx, int cy, int width, int height);

// Puts up a player's walls, a gate by the middle of each of the ring's four
// straight sides that stands whole, and then its other buildings, all finished. Call with the
// Town Center already standing.
void Place(entt::registry& registry, Physics::Grid& grid, const Start& start,
           Core::PlayerId player, int cx, int cy, uint32_t seed);

// Scatters a Nomad player's villagers (and its King, in Regicide) over the
// land its start is on, clear of every unit in `taken`, which they are added
// to. Gives the player the Town Center's button from the start, and its price.
// The first villager's tile, or the start's when there was no room.
std::pair<int, int> Scatter(entt::registry& registry, const Physics::Grid& grid, const Start& start,
                            Core::PlayerId player, const std::vector<int>& units, int cx, int cy,
                            uint32_t seed, std::vector<std::pair<int, int>>& taken);

} // namespace ECS::StartingObjects
