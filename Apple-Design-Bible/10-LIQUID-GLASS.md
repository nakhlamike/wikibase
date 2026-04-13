# Chapter 10: Liquid Glass and the New Design System (2025+)

> **NO DEVIATION FROM THESE LIQUID GLASS GUIDELINES SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/ | WWDC 2025 Sessions

Liquid Glass is the most significant design evolution in Apple's platform history since iOS 7. Starting with iOS 26, iPadOS 26, macOS 26, watchOS 26, and visionOS 26, Liquid Glass is the foundational material for the entire system design. ALL new apps MUST adopt it. ALL existing apps SHOULD migrate.

---

## 10.1 What is Liquid Glass?

Liquid Glass is a new material that creates a translucent, refractive surface inspired by real glass. It dynamically responds to content behind it, lighting conditions, and user interaction. It replaces the previous flat/frosted blur materials for system chrome (toolbars, tab bars, navigation bars, sidebars).

### Core Properties
1. **Translucency** - Content behind glass surfaces is visible, creating depth
2. **Refraction** - Light bends through the glass, creating a lensing effect
3. **Dynamic lighting** - Highlights and shadows respond to content and movement
4. **Color adaptation** - Glass absorbs and reflects colors from surrounding content
5. **Responsiveness** - Glass surfaces react to scroll position, gestures, and state changes

---

## 10.2 Where Liquid Glass Appears

### System Components Using Liquid Glass
| Component | Before (iOS 18) | After (iOS 26) |
|-----------|-----------------|----------------|
| Tab Bar | Opaque/translucent bar | Liquid Glass floating bar |
| Toolbar | Opaque/translucent bar | Liquid Glass bar with scroll-edge effects |
| Navigation Bar | Separate component | Merged into toolbar with Liquid Glass |
| Sidebar | Opaque panel | Glass-material panel |
| Buttons | Filled/bordered styles | Glass button style available |
| Search Fields | Embedded in bars | Can live in tab bar with glass treatment |
| Popovers | Standard overlays | Glass-material overlays |
| Sheets | Standard overlays | Glass-accented presentations |
| App Icons | Flat, single-layer | Multi-layer with Liquid Glass depth |

---

## 10.3 Design Principles of Liquid Glass

### Principle 1: Content First
- Glass surfaces exist to frame content, not to be the content
- Content should always be readable through/above glass
- Don't place critical information directly on glass surfaces

### Principle 2: Depth Through Transparency
- Glass creates natural visual hierarchy
- Foreground content sits above glass; background content shows through
- The layering should feel physical and natural

### Principle 3: Responsive to Context
- Glass surfaces adapt their appearance based on what's behind them
- Darker backgrounds produce darker glass; lighter backgrounds produce lighter glass
- Let the system handle the adaptation - don't fight it

### Principle 4: Consistent Material
- Use glass consistently throughout your app
- Don't mix glass and opaque surfaces for the same type of element
- System components handle glass automatically - don't override

### Principle 5: Minimal, Not Invisible
- Glass surfaces should be perceptible but not distracting
- The refractive effect provides subtle visual interest
- Don't add extra visual effects on top of glass

---

## 10.4 Adopting Liquid Glass in Your App

### Automatic Adoption
Most apps get Liquid Glass automatically when linked against iOS 26 SDK:
- Tab bars become glass automatically
- Toolbars become glass automatically
- Navigation bars merge into the toolbar system
- System buttons get glass treatment in appropriate contexts
- Search fields adapt to glass placement

### What You Need to Do
1. **Recompile with iOS 26 SDK** - Many changes are automatic
2. **Review toolbar content** - Items may need regrouping for the new layout
3. **Review navigation hierarchy** - Navigation bar merges into toolbar
4. **Test scroll-edge effects** - Ensure content looks correct scrolling under glass
5. **Update app icons** - Create layered icons using Icon Composer
6. **Test color choices** - Ensure colors work well against glass surfaces
7. **Review custom materials** - Replace custom blur effects with system glass

### What NOT to Do
1. **Don't recreate Liquid Glass manually** - Use system APIs
2. **Don't override system glass materials** with custom effects
3. **Don't use opaque backgrounds** where glass should appear
4. **Don't fight the system's color adaptation** - Work with it
5. **Don't stack glass on glass** - One level of glass per layer
6. **Don't anchor all controls to the top toolbar** when bottom placement better serves content visibility
7. **Don't present modals where popovers would suffice** - Popovers are less disruptive and feel native to glass surfaces
8. **Don't apply glass material to interactive content elements without purpose** - Glass on content-layer elements should have clear functional intent

---

## 10.5 Toolbar Changes in iOS 26

### Before (iOS 18 and earlier)
```
[Navigation Bar]  ← Separate component with title + buttons
[Content Area]    ← Scrollable content
[Tab Bar]         ← Bottom navigation
```

### After (iOS 26)
```
[Toolbar (Glass)]  ← Merged: title + navigation + actions in glass toolbar
[Content Area]     ← Content extends under glass with scroll-edge effects
[Tab Bar (Glass)]  ← Glass tab bar, content visible beneath
```

### Key Toolbar Changes
1. Navigation bar functionality merges into the unified toolbar
2. Toolbars use glass material
3. **Scroll-edge effects:** When content is at top, toolbar may be transparent; as content scrolls beneath, glass appears
4. Group bar items logically (leading, center, trailing)
5. Use SF Symbols for toolbar items
6. Items that don't fit go into an overflow menu
7. Bottom toolbar is now a standard pattern (not just tab bar)

---

## 10.6 Tab Bar Changes in iOS 26

### Visual Changes
- Tab bar uses Liquid Glass material
- Content scrolls beneath the tab bar (visible through glass)
- Tab icons and labels sit on the glass surface
- Selected tab has enhanced visual treatment

### Behavioral Changes
- Tab bar can host the search field (global search)
- Tab bar combines with sidebar on iPad
- Tab bar position may float (not always docked to bottom edge)

---

## 10.7 Scroll-Edge Effects

### How They Work
1. When content is at the top (no scrolling), the toolbar may be fully transparent
2. As the user scrolls, the glass material transitions in smoothly
3. This creates a seamless connection between content and chrome
4. The effect is automatic for standard scroll views

### Design Implications
- Content should look good both with and without the glass overlay
- Don't place critical info at the exact scroll edge
- Header images/colors should work with the gradual glass transition
- Test extensively with different content types

---

## 10.8 Button Styles with Liquid Glass

### Glass Button Style
- Use for buttons that appear on or near glass surfaces
- The button adapts to the glass material behind it
- Provides subtle glass effect for secondary actions
- Bordered Prominent remains for primary actions

### Button Hierarchy with Glass
1. **Bordered Prominent** - Primary action (still uses tint fill)
2. **Glass** - Secondary action on glass surfaces
3. **Bordered** - Tertiary action
4. **Borderless** - Minimal action

---

## 10.9 Color on Glass

### Color Adaptation Rules
1. System colors automatically adapt for legibility on glass
2. Custom colors should be tested against various backgrounds
3. Avoid very low-contrast colors on glass surfaces
4. The system may adjust your colors for legibility
5. High-saturation colors can look different through glass refraction
6. Use system semantic colors (label, secondaryLabel) on glass for automatic adaptation

### Testing Colors on Glass
- Test against light wallpapers
- Test against dark wallpapers
- Test against colorful wallpapers
- Test against photographic wallpapers
- Test in both Light and Dark Mode

### Gradient Anchor Technique
When your app has a strong brand color palette and you need predictable glass rendering, use a deliberate background gradient to control what colors bleed through glass controls. CardPointers exemplifies this pattern: a purposeful purple gradient is placed behind the toolbar and tab bar, so the glass controls always absorb a consistent brand-purple hue regardless of the content scrolling beneath. This technique:
- Prevents jarring color shifts in chrome as varied content scrolls into view
- Reinforces brand identity through the glass material itself
- Works especially well for data-heavy apps where content colors vary widely
- Should be subtle — the gradient anchors the glass, it does not replace the content background

---

## 10.10 Popovers and Sheets with Liquid Glass

### Popovers
- iOS 26 strongly favors popovers over modals for secondary content
- Popovers now use glass material
- They emerge naturally from the glass toolbar/surface
- Arrow points to trigger element

### Sheets
- Sheets still use standard overlay presentation
- Glass accents may appear on sheet chrome
- Updated button placement guidance for sheets

---

## 10.11 Real-World Examples of Liquid Glass Adoption

From the Apple Design Gallery (https://developer.apple.com/design/new-design-gallery/):

| App | Key Liquid Glass Design Decisions |
|-----|-----------------------------------|
| Crumbl | Brand photography shines through glass; pink branding moves to content layer |
| Tide Guide | Blue color palette complements glass; submenus moved to popovers |
| Sky Guide | Controls shifted top to bottom; modals converted to popovers |
| Linearity Curve | Two-column Inspector for iPad; dynamic window adaptation |
| CardPointers | Purple gradient anchors glass controls; data-focused |
| American Airlines | Scroll-edge header effects; glass seat map buttons |
| Photoroom | Every action uses glass; increased UI size and spacing |
| Slack | Rounded compose field; breakout search in tab |
| Lucid Motors | "Liquid Glass was always there" - organic integration |
| GrowPal | watchOS workout tracker; scroll-edge effects; smart toolbar; more space for data while maintaining identity |
| Lumy | Sun-tracking app; floating Peek Panel; Quick Access Menu; fluid sliders for easier navigation |
| LTK | Video shopping; tab/nav bars repositioned for edge-to-edge content; benefits creators and consumers |
| Lowe's | Search moved to tab bar (globally available); blue headers scroll away for more content; brand colors shine through glass |
| OmniFocus 4 | iPad productivity; controls in top toolbar; clear interactive elements; native frameworks for cross-platform updates |
| CNN | Edge-to-edge content blending with UI; updated navigation; modern scrolling feed focus |
| Essayist | Academic writing; minimalist floating controls above canvas; simplified exposed tools |

### Key Takeaways from Gallery
1. **Move controls from top to bottom** for better content visibility
2. **Convert modals to popovers** for less interruption
3. **Let brand colors work with glass** rather than fighting it
4. **Increase spacing and touch targets** for the new system
5. **Content-first:** glass should amplify content, not compete with it

---

## 10.12 Migration Checklist

When updating an existing app for Liquid Glass:

- [ ] Recompile with iOS 26 / macOS 26 SDK
- [ ] Review automatic toolbar/tab bar changes
- [ ] Regroup toolbar items for the unified toolbar
- [ ] Create layered app icon using Icon Composer
- [ ] Test all colors against glass materials
- [ ] Replace custom blur effects with system glass
- [ ] Convert appropriate modals to popovers
- [ ] Test scroll-edge effects with all content types
- [ ] Update screenshots and marketing materials
- [ ] Test on actual devices (glass effects look different than simulator)
- [ ] Evaluate moving Search to the tab bar for global availability
- [ ] Audit top-vs-bottom control placement for content prioritization
- [ ] Test dynamic window adaptation on iPad (Split View, Stage Manager)
- [ ] Evaluate converting modals to popovers across the app
- [ ] Test Reduce Transparency fallback (glass must degrade to opaque gracefully)
- [ ] Verify cross-platform consistency if app runs on multiple Apple platforms

---

## 10.12a Advanced Glass Surface Types

Beyond the standard toolbar and tab bar glass, iOS 26 enables several specialized glass surface patterns observed in real-world apps. Each serves a distinct design intent.

### Floating Peek Panels (Lumy pattern)
A semi-transparent glass overlay that surfaces contextual data without leaving the current screen. The panel floats above content — anchored to an edge or a trigger point — and dismisses without a full modal transition. Use when you need to reveal secondary data (e.g., a sun-position readout, a quick stat) while keeping the primary view fully visible beneath. Keep peek panels narrow and purposeful; they should feel like a lens, not a drawer.

### Compose Field Glass Treatment (Slack pattern)
A rounded, glass-material text-input field that integrates visually with the keyboard and the content behind it. Rather than an opaque toolbar snapping above the keyboard, the compose field appears to float on the glass layer, letting the conversation content remain visible behind it. Use this pattern for messaging, note-taking, and any context where the user types while continuing to reference content above.

### Inspector Panels (Linearity Curve pattern)
Two-column glass inspectors for creative and productivity apps on iPad. The primary canvas occupies one column; the inspector occupies the other as a glass-surfaced panel. On smaller screens, the inspector collapses to a popover or sheet. Key rules: keep inspector controls light (avoid heavy opaque backgrounds), let the canvas content bleed through the glass partition, and ensure the inspector adapts gracefully in Split View and Stage Manager.

### Interactive Content-Layer Glass Buttons (American Airlines pattern)
Glass buttons placed directly on maps, seat maps, data charts, or other rich content views — not on chrome. These buttons sit in the content layer rather than in a toolbar, using the glass material so the underlying content remains partially visible through the button. Use sparingly and with purpose: each button must have a clear interactive role tied to the specific content beneath it. Avoid decorative glass buttons with no functional connection to the content they overlay.

### Floating Canvas Controls (Essayist pattern)
A minimal, compact toolbar that floats above the writing or drawing canvas rather than being anchored to a navigation bar. The control strip uses glass material so it does not obscure the content area and can be repositioned or auto-hidden during focused work. Expose only the most-needed tools; everything else lives in a popover or secondary panel. This pattern maximizes content space while keeping primary actions reachable without breaking the flow of creation.
