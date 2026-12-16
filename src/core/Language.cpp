#include "core/Language.h"

#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <iostream>

#include <nlohmann/json.hpp>

#include "core/ConfigManager.h"
#include "core/Rules.h"
#include "core/Strings.h"

namespace Core::Language {

namespace {

std::string g_folder;

} // namespace

bool Load(const std::string& folder) {
    std::ifstream in(folder + "labels.json");
    const nlohmann::json data = nlohmann::json::parse(in, nullptr, false);
    if (!data.is_object() || !Strings::Load(folder + "strings.json")) return false;
    ConfigManager& config = ConfigManager::Get();
    try {
        for (const auto& [id, name] : data.at("units").items()) Rules::NameUnit(std::stoi(id), name);
        for (const auto& [id, name] : data.at("techs").items()) Rules::NameTech(std::stoi(id), name);
        for (const auto& [id, text] : data.at("interface").items()) {
            config.NameUnit(std::stoi(id), text.at(0), text.at(1));
        }
        for (const auto& [key, text] : data.at("labels").items()) config.SetLabel(key, text);
        int resource = 0;
        for (const auto& name : data.at("resources")) config.NameResource(resource++, name);
    } catch (const std::exception& error) {
        std::cerr << "[Language] " << folder << "labels.json: " << error.what() << std::endl;
        return false;
    }
    g_folder = folder;
    return true;
}

bool Use(const std::string& code) {
    const bool plain = !code.empty() && std::all_of(code.begin(), code.end(), [](unsigned char c) {
        return std::islower(c) != 0;
    });
    const std::string folder = "../languages/" + code + "/";
    std::error_code ignored;
    if (!plain || !std::filesystem::exists(folder + "strings.json", ignored)) return false;
    return Load(folder);
}

std::string File(const std::string& name) {
    if (g_folder.empty()) return {};
    std::error_code ignored;
    const std::string path = g_folder + name;
    return std::filesystem::exists(path, ignored) ? path : std::string{};
}

} // namespace Core::Language
