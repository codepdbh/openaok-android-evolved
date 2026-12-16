#include "verify/Harness.h"

#include <cstdio>
#include <filesystem>
#include <string>

#include "screens/Screens.h"

namespace Verify {

namespace {

constexpr int kFewest = 40;   // topics; The Age of Kings has 49, The Conquerors 54

} // namespace

// The History screen's topics: listed, each named and with its text there.
bool CheckHistory() {
    std::string verdict = "ok";
    int topics = 0;
    for (const Screens::HistoryTopic& topic : Screens::HistoryTopics()) {
        if (topic.file.empty()) continue;   // the gap between two groups
        ++topics;
        std::error_code error;
        const auto size = std::filesystem::file_size(topic.file, error);
        if (verdict == "ok" && (error || size == 0)) verdict = "no text for " + topic.title;
    }
    if (verdict == "ok" && topics < kFewest) verdict = "the book is blank";
    std::printf("history=%s topics=%d\n", verdict.c_str(), topics);
    return verdict == "ok";
}

} // namespace Verify
