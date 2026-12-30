// Geometric check of an assembly with axis-aligned boxes. Units: whole millimetres (no rounding).
#pragma once
#include <algorithm>
#include <cstdint>
#include <string>
#include <vector>

namespace layout {

struct Box {
    std::string name;
    std::int32_t size[3], at[3]; // at = centre
    std::vector<std::string> on; // parts it touches
    float scale = 1.f;
    bool kit = false;            // modular part: scaling is forbidden
};

struct Issue {
    enum Kind { Gap, Overlap, BadSupport, Floating, BelowGround, ScaledKit, Duplicate } kind;
    std::string part, other;
    std::int32_t mm = 0;
};

// Distance between boxes in twice the mm (avoids .5). > 0 gap, 0 contact, < 0 overlap.
inline std::int64_t separation2(const Box& a, const Box& b) {
    std::int64_t s = INT64_MIN;
    for (int i = 0; i < 3; ++i) {
        const std::int64_t d = std::int64_t(a.at[i]) - b.at[i];
        s = std::max(s, 2 * (d < 0 ? -d : d) - a.size[i] - b.size[i]);
    }
    return s;
}

// Do not call it "check": Unreal has a macro with that name and the file would stop compiling.
inline std::vector<Issue> findIssues(const std::vector<Box>& parts, std::int32_t allowedOverlapMm = 0) {
    std::vector<Issue> out;
    const int n = static_cast<int>(parts.size());
    auto find = [&](const std::string& s) {
        for (int i = 0; i < n; ++i) if (parts[i].name == s) return i;
        return -1;
    };
    std::vector<std::vector<int>> touch(n);
    std::vector<int> queue;
    std::vector<char> grounded(n, 0);

    for (int i = 0; i < n; ++i) {
        const Box& p = parts[i];
        if (find(p.name) != i) out.push_back({Issue::Duplicate, p.name, "", 0});
        if (p.kit && p.scale != 1.f) out.push_back({Issue::ScaledKit, p.name, "", 0});
        const std::int64_t low2 = 2 * std::int64_t(p.at[2]) - p.size[2];
        if (low2 < 0) out.push_back({Issue::BelowGround, p.name, "", std::int32_t(-low2 / 2)});
        if (low2 == 0) { grounded[i] = 1; queue.push_back(i); }
        for (const auto& s : p.on) {
            const int j = find(s);
            if (j < 0 || j == i) { out.push_back({Issue::BadSupport, p.name, s, 0}); continue; }
            const std::int64_t g = separation2(p, parts[j]);
            if (g > 0) out.push_back({Issue::Gap, p.name, s, std::int32_t((g + 1) / 2)});
            else { touch[i].push_back(j); touch[j].push_back(i); }
        }
        for (int j = 0; j < i; ++j)
            if (const std::int64_t g = separation2(p, parts[j]); g < -2 * std::int64_t(allowedOverlapMm))
                out.push_back({Issue::Overlap, p.name, parts[j].name, std::int32_t(-g / 2)});
    }
    // Every part must reach the ground through a chain of contacts. Finds groups that hold each other up in the air.
    while (!queue.empty()) {
        const int i = queue.back(); queue.pop_back();
        for (int j : touch[i]) if (!grounded[j]) { grounded[j] = 1; queue.push_back(j); }
    }
    for (int i = 0; i < n; ++i) if (!grounded[i]) out.push_back({Issue::Floating, parts[i].name, "", 0});
    return out;
}

} // namespace layout
