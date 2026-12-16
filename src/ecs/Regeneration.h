#pragma once
#include <cstdint>

#include <entt/entt.hpp>

// Units that mend themselves: The Conquerors' Berserks regain a hit point
// every so many seconds, the dat's resource 96 of their owner, which
// Berserkergang shortens. Nobody does in The Age of Kings.
namespace ECS::Regeneration {

// `tick` is the simulation's count, which every unit's healing keeps time by.
void Update(entt::registry& registry, uint64_t tick, int32_t dt_ms);

} // namespace ECS::Regeneration
