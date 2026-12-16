#include "verify/Harness.h"

#include <cstdio>
#include <string>

#include "ai/Brain.h"
#include "core/CommandQueue.h"
#include "core/Edition.h"
#include "core/GameSetup.h"
#include "core/Strings.h"
#include "ecs/Buildings.h"
#include "ecs/Combat.h"
#include "ecs/Simulation.h"
#include "ecs/Triggers.h"
#include "ecs/Units.h"
#include "ecs/components/Building.h"
#include "ecs/components/Combat.h"
#include "ecs/components/Health.h"
#include "ecs/components/Owner.h"
#include "physics/Grid.h"
#include "rendering/Messages.h"
#include "scenario/Campaign.h"
#include "scenario/Scenario.h"

namespace Verify {

namespace {

constexpr int kTicksPerSecond = 1000 / 16;
constexpr int kPlayedSeconds = 5;
constexpr int kCampaigns = 4;
// Attila, El Cid, Montezuma and the Battles of the Conquerors.
constexpr size_t kScenarios[kCampaigns] = {6, 6, 6, 8};

// A scenario read, built and played a little: what is wrong with it, or
// nothing.
std::string Wrong(const std::string& path, int entry) {
    Scenario::File file;
    std::string error;
    if (!Scenario::Load(path, entry, file, &error)) return "unread: " + error;
    for (const auto& t : file.triggers) {
        for (const auto& c : t.conditions) {
            if (!ECS::Triggers::ConditionSupported(c.type)) return "condition " + std::to_string(c.type) + " not carried out";
        }
        for (const auto& e : t.effects) {
            if (!ECS::Triggers::EffectSupported(e.type)) return "effect " + std::to_string(e.type) + " not carried out";
        }
    }
    Core::GameSetup setup = Core::DefaultSetup();
    if (!Scenario::SetupFor(path, entry, setup, &error)) return "no lobby: " + error;
    ECS::Simulation sim;
    sim.Init(setup);
    const auto& reg = sim.GetRegistry();
    // All but what the editor left on the map's very edge, off its last tiles.
    size_t expected = 0;
    for (int p = 0; p <= Scenario::kPlayers; ++p) {
        if (p != 0 && !file.players[p].active) continue;
        for (const auto& unit : file.players[p].units) expected += unit.x.value > 0;
    }
    const auto* state = ECS::Triggers::Read(reg);
    const size_t placed = state != nullptr ? state->placed.size() : 0;
    if (placed != expected) return "placed " + std::to_string(placed) + " units of " + std::to_string(expected);
    const AI::Brains* brains = reg.ctx().find<AI::Brains>();
    if (brains == nullptr) return "no brains";
    for (const AI::Brain& b : brains->brains) {
        if (file.players[b.player].ai_script.empty()) continue;
        if (!b.program.errors.empty()) return "player " + std::to_string(b.player) + "'s script: " + b.program.errors.front();
    }
    for (int t = 0; t < kPlayedSeconds * kTicksPerSecond; ++t) sim.Update(16);
    return {};
}

// The effects that alter one unit, carried out on a man of player 2's by
// effects that name player 0, as the campaigns' do: named, 50 hit points and
// 2 attack added, 30 hit points taken, then struck dead; and a House's
// foundation laid.
std::string Effects() {
    constexpr int kMilitia = 74, kHouse = 70;
    constexpr int32_t kId = 77;
    ECS::Simulation sim;
    sim.Init();
    auto& reg = sim.GetRegistry();
    auto& grid = const_cast<Physics::Grid&>(sim.GetGrid());
    const auto [x, y] = sim.player_starts.front();
    const entt::entity man = ECS::Units::Spawn(reg, kMilitia, 2, {Core::Fixed32(x + 4), Core::Fixed32(y + 4)});
    const entt::entity foe = ECS::Units::Spawn(reg, kMilitia, 1, {Core::Fixed32(x - 4), Core::Fixed32(y - 4)});
    const int hp = reg.get<ECS::Components::Health>(man).max_hp;

    Scenario::File file;
    Scenario::Trigger trigger;
    auto add = [&](int type, int amount, const char* message) {
        Scenario::Effect e;
        e.type = type;
        e.player = 0;
        e.amount = amount;
        e.message = message;
        e.units = {kId};
        trigger.effects.push_back(e);
    };
    namespace ET = Scenario::EffectType;
    add(ET::ChangeObjectName, -1, "Takan");
    add(ET::ChangeObjectHitPoints, 50, "");
    add(ET::ChangeObjectAttack, 2, "");
    add(ET::DamageObject, 30, "");
    add(ET::FreezeUnit, -1, "");
    int hx = -1, hy = -1;
    for (int r = 6; r < 20 && hx < 0; ++r) {
        if (ECS::Buildings::CanPlace(grid, kHouse, x + r, y)) hx = x + r, hy = y;
    }
    Scenario::Effect lay;
    lay.type = ET::PlaceFoundation;
    lay.player = 2;
    lay.object = kHouse;
    lay.location = {hx, hy};
    trigger.effects.push_back(lay);
    file.triggers.push_back(trigger);
    trigger.effects.clear();
    trigger.enabled = false;
    add(ET::DamageObject, 1000, "");
    file.triggers.push_back(trigger);
    reg.ctx().insert_or_assign(file);
    ECS::Triggers::Setup(reg, file, {{kId, man}});
    for (int t = 0; t < 2 * kTicksPerSecond; ++t) ECS::Triggers::Update(reg, grid, 16);

    const auto& health = reg.get<ECS::Components::Health>(man);
    if (ECS::Triggers::NameGiven(reg, man) != "Takan") return "a unit was not named";
    if (health.max_hp != hp + 50 || health.current_hp != hp + 20) return "a unit's hit points were not changed";
    if (ECS::Combat::AddedAttack(reg, man) != 2) return "a unit's attack was not raised";
    const auto* own = ECS::Combat::FightingRules(reg, man);
    const auto* armour = ECS::Combat::DefendingRules(reg, foe);
    if (ECS::Combat::Damage(own->attacks, own->attack_count, *armour, 2) !=
        ECS::Combat::Damage(own->attacks, own->attack_count, *armour) + 2) return "a raised attack strikes no harder";
    if (reg.get<ECS::Components::Combat>(man).stance != ECS::Components::Stance::NoAttack) return "a frozen unit would fight";
    int laid = 0;
    for (auto [e, building, owner] : reg.view<ECS::Components::Building, ECS::Components::Owner>().each()) {
        laid += owner.player_id == 2 && !building.begun && building.state != ECS::Components::BuildingState::Complete;
    }
    if (laid != 1) return "a foundation was not laid";
    reg.ctx().get<ECS::Triggers::State>().runs[1].on = true;
    for (int t = 0; t < 2 * kTicksPerSecond; ++t) ECS::Triggers::Update(reg, grid, 16);
    if (ECS::Combat::Alive(reg, man)) return "a unit outlived more damage than its hit points";
    return {};
}

// The colour a scenario's line starts by naming is taken off it, and a word
// that names none stays.
std::string Colours() {
    const SDL_Color own{1, 2, 3, 255};
    std::string plain = "Bleda: hello", purple = "<PURPLE>" + plain, white = "<WHITE>" + plain, team = "<Team>" + plain;
    if (Rendering::Messages::TakeColour(plain, own).r != own.r) return "an unmarked line lost its colour";
    Rendering::Messages::TakeColour(purple, own);
    if (purple != plain) return "a line's colour word is written out";
    if (Rendering::Messages::TakeColour(white, own).r != 255 || white != plain) return "a white line is not white";
    Rendering::Messages::TakeColour(team, own);
    return team == plain ? "a word that is no colour was taken off" : "";
}

} // namespace

// The Conquerors' four campaigns: each file there, numbered and named, and
// every scenario of them read whole, its triggers all carried out, its units
// all placed and its computer players' scripts loaded; and the effects only
// they use.
bool CheckConquerorsCampaigns() {
    std::string verdict = "ok";
    int played = 0;
    for (int n = 1; n <= kCampaigns && Core::Edition::Conquerors(); ++n) {
        const std::string name = "xcam" + std::to_string(n);
        const std::string path = "../assets/original/Campaign/" + name + ".cpx";
        Scenario::Campaign campaign;
        std::string error;
        if (!Scenario::LoadCampaign(path, campaign, &error)) {
            verdict = name + " unread: " + error;
            break;
        }
        const Scenario::CampaignStrings strings = Scenario::StringsOf(campaign);
        if (Scenario::CampaignNumber(campaign) != Scenario::kConquerorsCampaigns + n) verdict = name + " is not numbered";
        else if (campaign.scenarios.size() != kScenarios[n - 1]) verdict = name + " has not its scenarios";
        else if (Core::Strings::Get(strings.name).empty() || Core::Strings::Get(strings.description).empty()) {
            verdict = name + " has no name";
        }
        for (size_t i = 0; i < campaign.scenarios.size(); ++i) {
            const int entry = static_cast<int>(i);
            std::string wrong = Wrong(path, entry);
            Core::CommandQueue::Get().PopAllCommands();
            if (wrong.empty() && Core::Strings::Get(Scenario::ScenarioString(campaign, entry)).empty()) wrong = "no name";
            if (!wrong.empty()) {
                std::fprintf(stderr, "%s: %s\n", campaign.scenarios[i].file.c_str(), wrong.c_str());
                if (verdict == "ok") verdict = campaign.scenarios[i].file + ": " + wrong;
            }
            ++played;
        }
    }
    if (Core::Edition::Conquerors()) {
        const std::string wrong = Effects();
        Core::CommandQueue::Get().PopAllCommands();
        if (verdict == "ok" && !wrong.empty()) verdict = wrong;
        if (verdict == "ok" && !Colours().empty()) verdict = Colours();
        if (!wrong.empty()) std::fprintf(stderr, "effects: %s\n", wrong.c_str());
    }
    std::printf("conquerorscampaigns=%s scenarios=%d\n", verdict.c_str(), played);
    return verdict == "ok";
}

} // namespace Verify
