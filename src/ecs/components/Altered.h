#pragma once
#include <cstdint>

namespace ECS::Components {

// What a scenario's triggers changed of one unit alone, past its owner's
// rules (ecs/Triggers).
struct Altered {
    int32_t hit_points = 0;   // added to its most, which Health already counts
    int32_t attack = 0;       // added to the attack its panel shows
    // Its own name: the scenario's trigger and the effect of it that gave it;
    // -1 for none.
    int32_t name_trigger = -1;
    int32_t name_effect = -1;
};

} // namespace ECS::Components
