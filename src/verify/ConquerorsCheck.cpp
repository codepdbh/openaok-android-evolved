#include "verify/Harness.h"

#include <cstdio>
#include <cstring>
#include <utility>
#include <vector>

#include "core/ConfigManager.h"
#include "core/Edition.h"
#include "core/GameSetup.h"
#include "core/Rules.h"
#include "ecs/Combat.h"
#include "ecs/Players.h"
#include "ecs/Simulation.h"
#include "ecs/Units.h"
#include "ecs/components/Gate.h"
#include "ecs/components/Health.h"
#include "ecs/components/Identity.h"
#include "ecs/components/Owner.h"
#include "ecs/components/Transform.h"
#include "ecs/components/Worker.h"
#include "physics/Grid.h"

namespace Verify {

namespace {

constexpr Core::PlayerId kUs = Core::PLAYER_LOCAL;
constexpr int kTickMs = 16;
constexpr int kPersians = 8;
constexpr int kVikings = 11;
constexpr int kAztecs = 15;
constexpr int kMayans = 16;
constexpr int kHuns = 17;
constexpr int kStoneWall = 117;
constexpr int kWatchTower = 79;

int Count(const entt::registry& reg, Core::PlayerId player, int unit_id) {
    int n = 0;
    auto view = reg.view<const ECS::Components::Identity, const ECS::Components::Owner>();
    for (auto e : view) {
        n += view.get<const ECS::Components::Owner>(e).player_id == player &&
             view.get<const ECS::Components::Identity>(e).unit_id == unit_id && ECS::Combat::Alive(reg, e);
    }
    return n;
}

int Stock(const entt::registry& reg, int resource) {
    return ECS::Players::Resource(*ECS::Players::Find(reg, kUs), resource).ToInt();
}

// Whether a unit by the start can walk further than `reach` tiles from it.
bool WalksOut(const Physics::Grid& grid, std::pair<int, int> start, int reach) {
    const int width = grid.GetWidth();
    std::vector<uint8_t> seen(static_cast<size_t>(width * grid.GetHeight()), 0);
    std::vector<std::pair<int, int>> open;
    auto visit = [&](int x, int y) {
        if (!grid.InBounds(x, y) || !grid.IsWalkable(x, y) || seen[static_cast<size_t>(y * width + x)]) return;
        seen[static_cast<size_t>(y * width + x)] = 1;
        open.emplace_back(x, y);
    };
    visit(start.first + 4, start.second);
    while (!open.empty()) {
        const auto [x, y] = open.back();
        open.pop_back();
        const int dx = x - start.first, dy = y - start.second;
        if (dx * dx + dy * dy > reach * reach) return true;
        visit(x + 1, y);
        visit(x - 1, y);
        visit(x, y + 1);
        visit(x, y - 1);
    }
    return false;
}

const char* Openings() {
    auto& cfg = Core::ConfigManager::Get();
    struct Opening { int civ; int food; int wood; bool eagle; };
    // The change to the opening stock of a standard game, and the scout.
    for (const Opening& o : {Opening{kPersians, 50, 50, false}, Opening{kAztecs, 0, 0, true},
                             Opening{kMayans, -50, 0, true}, Opening{kHuns, 0, -100, false}}) {
        Core::GameSetup setup = Core::DefaultSetup();
        setup.players[kUs].civ = o.civ;
        ECS::Simulation sim;
        sim.Init(setup);
        const auto& reg = sim.GetRegistry();
        namespace Res = Core::Rules::Res;
        if (Stock(reg, Res::Food) != Core::StartingStock(setup.resources, Res::Food) + o.food ||
            Stock(reg, Res::Wood) != Core::StartingStock(setup.resources, Res::Wood) + o.wood) {
            return "a civilisation's opening food or wood is not its own";
        }
        if (Count(reg, kUs, cfg.GetUnitIdByName("EAGLE")) != (o.eagle ? 1 : 0) ||
            Count(reg, kUs, cfg.GetUnitIdByName("SCOUT")) != (o.eagle ? 0 : 1)) {
            return "a civilisation started with the wrong scout";
        }
    }
    return nullptr;
}

const char* WalledStart(const char* map, int furthest, bool fortress) {
    auto& cfg = Core::ConfigManager::Get();
    Core::GameSetup setup = Core::DefaultSetup();
    setup.map_script = map;
    ECS::Simulation sim;
    sim.Init(setup);
    const auto& reg = sim.GetRegistry();
    for (Core::PlayerId p : {Core::PlayerId(1), Core::PlayerId(2)}) {
        int gates = 0;
        auto view = reg.view<const ECS::Components::Gate, const ECS::Components::Owner>();
        for (auto e : view) gates += view.get<const ECS::Components::Owner>(e).player_id == p;
        if (Count(reg, p, kStoneWall) < 40) return "a walled start has no ring of walls";
        // The forest round Arena closes the sides it stands on.
        if (gates < 2 || gates > 4) return "a ring of walls has not its gates";
        if (WalksOut(sim.GetGrid(), sim.player_starts[static_cast<size_t>(p - 1)], furthest + 2)) {
            return "a ring of walls has a gap";
        }
        if (fortress && (Count(reg, p, kWatchTower) != 4 || Count(reg, p, cfg.GetUnitIdByName("HOUS")) != 4 ||
                         Count(reg, p, 12) != 1 || Count(reg, p, 50) != 5)) {
            return "a Fortress start has not its towers, houses, barracks and farms";
        }
    }
    return nullptr;
}

const char* NomadStart() {
    auto& cfg = Core::ConfigManager::Get();
    Core::GameSetup setup = Core::DefaultSetup();
    setup.map_script = "Nomad";
    ECS::Simulation sim;
    sim.Init(setup);
    const auto& reg = sim.GetRegistry();
    if (Count(reg, kUs, cfg.GetUnitIdByName("RTWC")) != 0) return "a Nomad player has a Town Center";
    if (Count(reg, kUs, cfg.GetUnitIdByName("SCOUT")) != 0) return "a Nomad player has a scout";
    std::vector<ECS::Components::Vector2D> at;
    auto villagers = reg.view<const ECS::Components::Worker, const ECS::Components::Transform>();
    for (auto v : villagers) at.push_back(villagers.get<const ECS::Components::Transform>(v).position);
    if (at.size() != 6) return "two Nomad players have not six villagers";
    for (size_t i = 0; i < at.size(); ++i) {
        for (size_t j = 0; j < i; ++j) {
            const int dx = (at[i].x - at[j].x).ToInt(), dy = (at[i].y - at[j].y).ToInt();
            if (dx * dx + dy * dy < 14 * 14) return "Nomad villagers start together";
        }
    }
    const auto* button = ECS::Players::UnitOf(reg, kUs, cfg.GetUnitIdByName("RTWC1X"));
    const auto* seat = ECS::Players::Find(reg, kUs);
    if (button == nullptr || !button->enabled || !ECS::Players::CanPay(*seat, button->costs, button->cost_count)) {
        return "a Nomad player cannot build its Town Center";
    }
    return nullptr;
}

const char* Berserks() {
    Core::GameSetup setup = Core::DefaultSetup();
    setup.players[kUs].civ = kVikings;
    ECS::Simulation sim;
    sim.Init(setup);
    auto& reg = sim.GetRegistry();
    const auto [x, y] = sim.player_starts[0];
    const entt::entity unit = ECS::Units::Spawn(reg, Core::ConfigManager::Get().GetUnitIdByName("VBRSK"), kUs,
                                                {Core::Fixed32(x + 5), Core::Fixed32(y)});
    auto& health = reg.get<ECS::Components::Health>(unit);
    health.current_hp -= 20;
    const int hurt = health.current_hp;
    // Three seconds a hit point.
    for (int t = 0; t < 30 * 1000 / kTickMs; ++t) sim.Update(kTickMs);
    const int healed = reg.get<ECS::Components::Health>(unit).current_hp - hurt;
    return healed >= 9 && healed <= 11 ? nullptr : "a Berserk does not heal a hit point in three seconds";
}

} // namespace

bool CheckConquerors() {
    const char* verdict = nullptr;
    if (Core::Edition::Conquerors()) {
        verdict = Openings();
        if (verdict == nullptr) verdict = WalledStart("Arena", 22, false);
        if (verdict == nullptr) verdict = WalledStart("Fortress", 20, true);
        if (verdict == nullptr) verdict = NomadStart();
        if (verdict == nullptr) verdict = Berserks();
    }
    std::printf("conquerors=%s\n", verdict != nullptr ? verdict : "ok");
    return verdict == nullptr;
}

} // namespace Verify
