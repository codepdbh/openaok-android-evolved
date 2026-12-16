#pragma once
#include <string>

// Another language over the data's own: a folder languages/CODE beside the
// data's assets (tools/evolved/add_language.py), with the game's text by string
// id (strings.json), the names and help the data holds as text (labels.json),
// and the spoken and written files that differ. It changes what is read and
// heard and no rule of the game.
namespace Core::Language {

// Plays in the language of a code ("en"), once the data is loaded. False, and
// the data's own language, when the data has no such one.
bool Use(const std::string& code);

// The same from a folder, which ends in a slash.
bool Load(const std::string& folder);

// The language's own version of a file, named in lower case from its folder
// ("history/british.txt"), or nothing when the data's is the one to use.
std::string File(const std::string& name);

} // namespace Core::Language
