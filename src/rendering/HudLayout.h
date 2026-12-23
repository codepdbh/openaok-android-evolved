#pragma once
#include <SDL2/SDL.h>
#include <algorithm>
#include <cstdint>

#include "core/Edition.h"

namespace Rendering {

// Where every battlefield interface element sits, for each of the three
// screen sizes, over the interface art (interfac.drs 51101+, 51121+, 51141+;
// one frame per civilisation). The Age of Kings' art fills the whole frame,
// its middle transparent; Galactic Battlegrounds' is the bottom panel alone,
// placed by its hotspot, with the top bar a strip of its own (bar_art).
struct HudLayout {
    int width;
    int height;
    uint32_t art_base;           // the first civilisation's frame; civ n is base + n - 1
    int top_bar_h;               // the top bar's rows
    int panel_top;               // the bottom panel's first row

    // Top bar: each stockpile's number ends at its slot's right edge; the age
    // is centred in the band between the population slot's right edge and the
    // first button (x 553 at 1024).
    int resource_right[5];       // wood, food, gold, stone, population
    int text_y;                  // top of the readout's text cell
    int age_y;                   // and of the age's
    int age_left;
    int age_right;
    SDL_Point bar_button[5];     // objectives, tech tree, chat, diplomacy, menu
    // The food symbol (53010) is drawn over the art's own icon.
    SDL_Point food_icon;

    // The command grid: button 1's top-left, and the step to the next.
    SDL_Point grid;
    int pitch_x;
    int pitch_y;

    // The selected object, in the parchment.
    SDL_Point name;
    SDL_Point portrait;
    SDL_Point hp_text;
    SDL_Point stat_icon;
    SDL_Point stat_text;
    int stat_pitch;
    SDL_Point civ;               // civilisation, player, diplomatic stance
    int civ_pitch;

    // Many selected: their cards fill this area, from the parchment's left
    // edge -- six pixels left of the name, two below it -- to its right edge.
    SDL_Rect selection;

    // The mini-map's diamond, and the buttons around it.
    SDL_Rect minimap;
    uint32_t minimap_slp;
    SDL_Point minimap_button[8];

    // Rollover help: the box it is shown in, over the map's lower left just
    // above the panel, its left, width and bottom (y + h); the box is as tall
    // as the help's lines. At 800 and 1280 the 1024 box's figures in
    // proportion.
    SDL_Rect help;

    // Galactic Battlegrounds' differences; the defaults are The Age of Kings'.
    int grid_columns = 5;        // the command grid's buttons a row
    uint32_t bar_art = 0;        // the top bar's own strip, one frame per player colour from bar_art_frame
    int bar_art_frame = 0;
    bool readout_in_panel = false; // the stockpiles and the age are on the panel
    bool minimap_buttons = true;   // the buttons round the mini-map are placed
    // Where the panel is cut to carry it out to a wider frame, and its plain
    // stretch repeated there: -1 for The Age of Kings' (PanelCut, PanelBand).
    int panel_cut_x = -1;
    uint32_t bar_button_slp = 50726; // the top bar's buttons (kBarButtonFrame), and their rows
    int bar_button_h = 17;
    bool light_ink = false;      // the selected object's words light, on a dark panel
    bool bar_buttons_in_panel = false; // the bar's buttons stand in the panel, at its size
};

// The buttons round the mini-map, in kLayouts' order.
enum MinimapButton : int {
    kSignalAllies = 0,
    kIdleVillager = 1,
    kStatistics = 2,       // the scores over the map, on or off
    kHelpToggle = 3,       // the rollover help in the lower-left corner
    kAdvancedCommands = 4,
    kNormalMode = 5,
    kEconomicMode = 6,
    kCombatMode = 7,
    kMinimapButtonCount = 8,
};

// Each button's frames in its sheet: the button, then it pressed or lit.
constexpr int kMinimapButtonFrame[kMinimapButtonCount] = {2, 12, 6, 0, 14, 8, 10, 4};

// The top bar's buttons, in kLayouts' order, and their frames in 50726: the
// button, then pressed.
enum BarButton : int {
    kObjectives = 0,
    kTechTree = 1,
    kChat = 2,
    kDiplomacy = 3,
    kGameMenu = 4,
    kBarButtonCount = 5,
};
constexpr uint32_t kBarButtonSlp = 50726;
constexpr int kBarButtonFrame[kBarButtonCount] = {8, 4, 2, 6, 0};
// The objectives button while there is news in them, flashing.
constexpr int kObjectivesLitFrame = 10;

constexpr HudLayout kLayouts[] = {
    // 800x600.
    {800, 600, 51101, 25, 455,
     {75, 152, 229, 306, 383}, 5, 5, 384, 507,
     {{506, 3}, {566, 3}, {626, 3}, {686, 3}, {745, 3}}, {86, 4},
     {5, 465}, 41, 41,
     {224, 469}, {226, 490}, {266, 524}, {225, 539}, {267, 542}, 20,
     {360, 501}, 20,
     {218, 471, 285, 124},
     {511, 465, 265, 133}, 50789,
     {{516, 477}, {516, 554}, {719, 477}, {749, 477}, {768, 499}, {768, 542},
      {719, 565}, {748, 563}},
     {3, 362, 422, 90}},
    // 1024x768.
    {1024, 768, 51121, 25, 593,
     {75, 152, 229, 306, 383}, 5, 5, 384, 722,
     {{721, 4}, {781, 4}, {841, 4}, {901, 4}, {960, 4}}, {86, 4},
     {37, 624}, 41, 41,
     {301, 621}, {303, 639}, {344, 673}, {301, 688}, {343, 691}, 20,
     {436, 650}, 20,
     {295, 623, 375, 124},
     {690, 600, 322, 163}, 50788,
     {{716, 614}, {715, 719}, {928, 612}, {955, 606}, {964, 631}, {963, 709},
      {922, 729}, {950, 733}},
     {4, 475, 540, 115}},
    // 1280x1024. The readout's icons and numbers sit six rows lower than at
    // 1024; the age's box stays at y 3 on every size. The object panel is
    // 1024's size, so its contents keep their offsets in it.
    {1280, 1024, 51141, 32, 806,
     {75, 152, 229, 306, 383}, 11, 5, 521, 843,
     {{978, 6}, {1038, 6}, {1098, 6}, {1158, 6}, {1217, 6}}, {86, 10},
     {44, 845}, 41, 41,
     {354, 832}, {356, 850}, {397, 884}, {354, 899}, {396, 902}, 20,
     {489, 861}, 20,
     {348, 834, 375, 124},
     {870, 818, 390, 197}, 50790,
     {{887, 829}, {886, 956}, {1148, 826}, {1187, 826}, {1210, 856}, {1211, 946},
      {1145, 979}, {1186, 975}},
     {5, 650, 675, 153}},
};

// Galactic Battlegrounds' panel: the command grid four by four, the selected
// object's area in the middle, the mini-map on the right, and on the panel's
// top edge the age's box and the five readouts (food, carbon, nova, ore,
// population; each number ends at its field's right edge). There is no top
// bar: the map reaches the frame's top, and the bar's buttons stand one above
// another in the panel's right column (game menu, objectives, chat,
// diplomacy, tech tree from the top).
constexpr HudLayout kStarWarsLayouts[] = {
    // 800x600: the panel from row 430.
    {800, 600, 51101, 0, 430,
     {508, 579, 650, 721, 792}, 434, 434, 299, 405,
     {{742, 491}, {742, 554}, {742, 512}, {742, 533}, {742, 470}}, {-1, -1},
     {8, 434}, 41, 41,
     {184, 459}, {186, 480}, {226, 514}, {185, 529}, {227, 532}, 20,
     {320, 491}, 20,
     {178, 461, 259, 135},
     {453, 461, 266, 134}, 50789,
     {{516, 477}, {516, 554}, {719, 477}, {749, 477}, {768, 499}, {768, 542},
      {719, 565}, {748, 563}},
     {3, 337, 422, 90},
     4, 0, 0, true, false, 283, 50754, 19, true, true},
    // 1024x768: the panel from row 568.
    {1024, 768, 51121, 0, 568,
     {685, 763, 842, 920, 998}, 572, 572, 394, 552,
     {{957, 641}, {957, 710}, {957, 664}, {957, 687}, {957, 618}}, {-1, -1},
     {18, 588}, 42, 42,
     {245, 603}, {247, 621}, {288, 655}, {245, 670}, {287, 673}, 20,
     {380, 632}, 20,
     {239, 605, 327, 156},
     {607, 599, 326, 164}, 50788,
     {{716, 614}, {715, 719}, {928, 612}, {955, 606}, {964, 631}, {963, 709},
      {922, 729}, {950, 733}},
     {4, 450, 540, 115},
     4, 0, 0, true, false, 348, 50754, 19, true, true},
    // 1280x1024: the panel from row 774.
    {1280, 1024, 51141, 0, 774,
     {854, 953, 1051, 1149, 1244}, 781, 784, 500, 662,
     {{1206, 879}, {1206, 954}, {1206, 904}, {1206, 929}, {1206, 854}}, {-1, -1},
     {31, 805}, 50, 51,
     {306, 819}, {308, 837}, {349, 871}, {306, 886}, {348, 889}, 20,
     {441, 848}, 20,
     {300, 821, 389, 196},
     {769, 820, 395, 198}, 50790,
     {{887, 829}, {886, 956}, {1148, 826}, {1187, 826}, {1210, 856}, {1211, 946},
      {1145, 979}, {1186, 975}},
     {5, 618, 675, 153},
     4, 0, 0, true, false, 472, 50754, 19, true, true},
};

// The game's three tables.
inline const HudLayout* Layouts() {
    return Core::Edition::StarWars() ? kStarWarsLayouts : kLayouts;
}

// The frame being drawn, as the renderer last set it. At the three 4:3 sizes
// the table is used as it is; a widescreen frame (the Options screen's
// Widescreen) is wider than its height's 4:3 size, and its interface is that
// size's carried out to the frame's edges (Edged), the map filling the rest.
struct Frame {
    int w = 0;
    int h = 0;
};
inline Frame& CurrentFrame() {
    static Frame frame;
    return frame;
}
inline void SetFrame(int w, int h) { CurrentFrame() = {w, h}; }

// The 4:3 table for a frame `height` rows tall.
inline const HudLayout& LayoutForHeight(int height) {
    if (height <= 600) return Layouts()[0];
    if (height <= 768) return Layouts()[1];
    return Layouts()[2];
}

// Where the interface art is cut to carry it out to a wider frame's edges:
// the top bar in the plain stretch beside the age, the panel between the
// parchment and the mini-map's frame. What lies left of the cut stays at the
// left edge, what lies right of it goes to the right edge, and the art's own
// plain stretch -- the band beside the age, the carving behind the command
// grid -- is repeated across the gap.
inline int BarCut(const HudLayout& base) { return base.age_right - 60; }
inline int PanelCut(const HudLayout& base) {
    return base.panel_cut_x >= 0 ? base.panel_cut_x : base.selection.x + base.selection.w + 2;
}
inline SDL_Rect BarBand(const HudLayout& base) { return {BarCut(base), 0, 50, base.top_bar_h}; }
inline SDL_Rect PanelBand(const HudLayout& base) {
    // Galactic Battlegrounds' is a stretch of the selected object's area.
    if (base.panel_cut_x >= 0) return {base.panel_cut_x, base.panel_top, 16, base.height - base.panel_top};
    return {base.grid.x + 60, base.panel_top, 40, base.height - base.panel_top};
}
// The row between the bar's art and the panel's, in the transparent middle:
// what is above it is the top bar's, what is below it the panel's.
inline int HudSplit(const HudLayout& base) { return (base.top_bar_h + base.panel_top) / 2; }

// `base` carried out to a frame `width` wide: the readout, the command grid,
// the parchment and the help stay at the left edge; the bar's buttons, the
// right end of the age's box, and the mini-map with its buttons go to the
// right edge.
inline HudLayout Edged(const HudLayout& base, int width) {
    HudLayout l = base;
    const int dx = std::max(0, width - base.width);
    l.width = base.width + dx;
    // A panel cut inside the selected object's area widens that area, and
    // what is right of the cut goes to the right edge.
    if (base.panel_cut_x >= 0) {
        l.selection.w += dx;
        if (l.civ.x >= base.panel_cut_x) l.civ.x += dx;
    }
    if (base.readout_in_panel) {
        for (int& right : l.resource_right) right += dx;
        if (base.age_left >= PanelCut(base)) {
            l.age_left += dx;
            l.age_right += dx;
        }
    } else {
        l.age_right += dx;
    }
    for (SDL_Point& p : l.bar_button) p.x += dx;
    l.minimap.x += dx;
    for (SDL_Point& p : l.minimap_button) p.x += dx;
    return l;
}

// The table for a frame of this width and the last set height: the 4:3
// table for its own width, carried out to the edges (Edged) for any other.
// With no frame set yet, the 4:3 size nearest the width.
inline const HudLayout& LayoutFor(int width) {
    const Frame& f = CurrentFrame();
    if (f.h <= 0) {
        if (width <= 800) return Layouts()[0];
        if (width <= 1024) return Layouts()[1];
        return Layouts()[2];
    }
    const HudLayout& base = LayoutForHeight(f.h);
    if (width == base.width) return base;
    // A frame and its interface's parts (UIRenderer's HudSpace) ask for three
    // widths at most a frame; each is worked out once, and kept for a good
    // while after, so a layout handed out this frame is never written over
    // in it -- not even the frame the Options change a part's size.
    struct Cached {
        int width = -1;
        int height = -1;
        HudLayout layout{};
    };
    constexpr int kKept = 12;
    static Cached cache[kKept];
    static int next = 0;
    for (const Cached& c : cache) {
        if (c.width == width && c.height == f.h) return c.layout;
    }
    Cached& slot = cache[next];
    next = (next + 1) % kKept;
    slot.width = width;
    slot.height = f.h;
    slot.layout = Edged(base, width);
    return slot.layout;
}

} // namespace Rendering
