#include "verify/Harness.h"

#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>

#include <nlohmann/json.hpp>

#include "core/ConfigManager.h"
#include "core/Language.h"
#include "core/Rules.h"
#include "core/Strings.h"

namespace Verify {

namespace {

constexpr int kArcher = 4;
constexpr int kArcherName = 5083;
constexpr int kDarkAge = 4201;
constexpr int kLoom = 22;

// A language of a few words, as tools/evolved/add_language.py writes them.
std::string Write(const std::string& folder, const std::string& archer, const std::string& help,
                  const std::string& loom, const std::string& cost,
                  const std::string& food) {
    std::filesystem::create_directories(folder + "history");
    const nlohmann::json strings = {{std::to_string(kArcherName), archer}};
    const nlohmann::json labels = {
        {"units", {{std::to_string(kArcher), archer}}},
        {"techs", {{std::to_string(kLoom), loom}}},
        {"interface", {{std::to_string(kArcher), {archer, help}}}},
        {"labels", {{"cost", cost}}},
        {"resources", {food}},
    };
    std::ofstream(folder + "strings.json") << strings;
    std::ofstream(folder + "labels.json") << labels;
    std::ofstream(folder + "history/test.txt") << "test";
    return folder;
}

} // namespace

// Another language: what it names is named anew, what it lacks stays, its own
// files are found, and no figure changes. The words are put back after.
bool CheckLanguage() {
    Core::ConfigManager& config = Core::ConfigManager::Get();
    const std::string root = (std::filesystem::temp_directory_path() / "openaok_language").string() + "/";
    const Core::ConfigManager::UnitInterface before = *config.GetUnitInterface(kArcher);
    const std::string age = Core::Strings::Get(kDarkAge), loom = Core::Rules::TechLabel(kLoom);
    const std::string cost = config.LabelFor("cost"), food = config.GetResourceName(0);
    const std::string own = Write(root + "own/", before.name, before.help, loom, cost, food);
    const std::string other = Write(root + "other/", "Bowman", "Shoots", "Weaving", "Price: ", "Meals");

    const char* verdict = "ok";
    if (Core::Language::Use("../other") || Core::Language::Use("zz")) verdict = "a language that is not there was taken";
    else if (!Core::Language::Load(other)) verdict = "not read";
    const Core::ConfigManager::UnitInterface& after = *config.GetUnitInterface(kArcher);
    if (std::string(verdict) != "ok") {
    } else if (Core::Strings::Get(kArcherName) != "Bowman" || Core::Rules::UnitLabel(kArcher) != "Bowman" ||
               after.name != "Bowman" || after.help != "Shoots") {
        verdict = "a unit keeps its old name";
    } else if (Core::Rules::TechLabel(kLoom) != "Weaving") {
        verdict = "a technology keeps its old name";
    } else if (config.LabelFor("cost") != "Price: " || config.GetResourceName(0) != "Meals") {
        verdict = "a label keeps its old words";
    } else if (Core::Strings::Get(kDarkAge) != age) {
        verdict = "a string the language lacks was lost";
    } else if (after.hp != before.hp || after.icon != before.icon || after.train_time != before.train_time) {
        verdict = "a figure changed";
    } else if (Core::Language::File("history/test.txt").empty() || !Core::Language::File("history/none.txt").empty()) {
        verdict = "its files are not found";
    }
    Core::Language::Load(own);
    std::error_code ignored;
    std::filesystem::remove_all(root, ignored);
    std::printf("language=%s\n", verdict);
    return std::string(verdict) == "ok";
}

} // namespace Verify
