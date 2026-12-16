#include "ecs/Regeneration.h"

#include "core/ConfigManager.h"
#include "core/Edition.h"
#include "core/FixedPoint.h"
#include "core/Rules.h"
#include "core/Types.h"
#include "ecs/Players.h"
#include "ecs/components/Health.h"
#include "ecs/components/Identity.h"
#include "ecs/components/Owner.h"

namespace ECS::Regeneration {

namespace {

constexpr const char* kBerserk = "VBRSK";
constexpr const char* kEliteBerserk = "UVBRK";

} // namespace

void Update(entt::registry& registry, uint64_t tick, int32_t dt_ms) {
    if (!Core::Edition::Conquerors() || dt_ms <= 0) return;
    // Whose Berserks heal on this tick.
    bool heals[Core::kMaxPlayers] = {};
    bool any = false;
    for (int seat = 1; seat < Core::kMaxPlayers; ++seat) {
        const Players::Player* player = Players::Find(registry, static_cast<Core::PlayerId>(seat));
        if (player == nullptr || !player->active) continue;
        const Core::Fixed32 seconds = Players::Resource(*player, Core::Rules::Res::BerserkHealTime);
        const int64_t every = (seconds * Core::Fixed32(1000)).ToInt() / dt_ms;
        heals[seat] = every > 0 && tick % static_cast<uint64_t>(every) == 0;
        any = any || heals[seat];
    }
    if (!any) return;

    auto& cfg = Core::ConfigManager::Get();
    const int berserk = cfg.GetUnitIdByName(kBerserk);
    const int elite = cfg.GetUnitIdByName(kEliteBerserk);
    auto units = registry.view<const Components::Identity, const Components::Owner, Components::Health>();
    for (auto e : units) {
        const int unit = units.get<const Components::Identity>(e).unit_id;
        if (unit != berserk && unit != elite) continue;
        if (!heals[units.get<const Components::Owner>(e).player_id]) continue;
        auto& health = units.get<Components::Health>(e);
        if (health.current_hp > 0 && health.current_hp < health.max_hp) ++health.current_hp;
    }
}

} // namespace ECS::Regeneration
