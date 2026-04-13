# Chapter 06: Platform-Specific Guidelines

> **NO DEVIATION FROM THESE PLATFORM GUIDELINES SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/

Each Apple platform has distinct characteristics. Your app must feel native to each platform it supports. Cross-platform apps that ignore platform conventions will be rejected or poorly received.

---

## 6.1 Designing for iOS (iPhone)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/designing-for-ios

### Core Principles
- **Touch-first** - Every interaction designed for fingers
- **One-handed use** - Primary actions within thumb reach
- **Full-screen immersion** - Content extends edge-to-edge
- **Motion and depth** - Transitions reinforce spatial model
- **Always connected** - Design for online and offline states

### iOS-Specific Requirements
1. Support all current iPhone screen sizes (SE through Pro Max)
2. Support portrait AND landscape (unless strong reason not to)
3. Respect the Dynamic Island / notch area
4. Respect the Home indicator area
5. Use standard iOS navigation (tab bar, navigation stack, sheets)
6. Support swipe-from-left-edge for back navigation
7. **iOS 26+:** Adopt Liquid Glass for toolbars and tab bars
8. **iOS 26+:** Support layered app icons
9. Use system haptics for touch feedback
10. Support Control Center and Spotlight integration

### iOS Layout Rules
- Standard margin: 16pt
- Content insets from edges: follow Safe Area guides
- Minimum touch target: 44x44 points
- Tab bar at bottom (5 tabs max)
- Navigation title at top with back button
- Search bar: pull-down to reveal or in tab bar (iOS 26+)

---

## 6.2 Designing for iPadOS

**Reference:** https://developer.apple.com/design/human-interface-guidelines/designing-for-ipados

### Core Principles
- **Expansive canvas** - Take advantage of the larger screen
- **Multi-column layouts** - Use sidebars and split views
- **Multitasking** - Support Slide Over, Split View, Stage Manager
- **Productivity** - Keyboard and Apple Pencil are primary inputs
- **Desktop-class features** - Toolbars, menus, keyboard shortcuts

### iPadOS-Specific Requirements
1. **Use adaptive layouts** that work in all Split View sizes
2. Support sidebar + content navigation (iPadOS 18+)
3. Support keyboard shortcuts (show with Command key hold)
4. Support Apple Pencil and Scribble
5. Support pointer/trackpad interaction
6. Support drag and drop between apps
7. Support multitasking (Slide Over, Split View, Stage Manager)
8. **iPadOS 26+:** Support resizable windows
9. **iPadOS 26+:** Support the menu bar
10. **iPadOS 26+:** Support multitasking with multiple windows
11. Don't just enlarge your iPhone layout - redesign for the larger screen
12. Use two or three-column layouts where appropriate
13. Toolbars should contain more items than on iPhone

### iPad Layout Rules
- Standard margin: 20pt
- Use Regular width layout for full-screen and Split View > 2/3
- Use Compact width layout for Split View < 1/2
- Sidebars: 320pt default width
- Keep content within readable width guides for text-heavy screens

---

## 6.3 Designing for macOS

**Reference:** https://developer.apple.com/design/human-interface-guidelines/designing-for-macos

### Core Principles
- **Precision input** - Mouse/trackpad enable fine control
- **Multiple windows** - Users expect window management
- **Menu bar** - Complete app functionality accessible via menus
- **Keyboard-centric** - Full keyboard shortcut support
- **Desktop integration** - Finder, Dock, Notification Center

### macOS-Specific Requirements
1. Support the menu bar with comprehensive menus
2. Support multiple windows and window management
3. Support keyboard shortcuts for ALL major actions
4. Respect standard menu structure (App, File, Edit, View, Window, Help)
5. Support toolbar customization
6. Support full-screen mode
7. Support Continuity features (Handoff, Universal Clipboard)
8. Use macOS-standard controls (checkboxes, radio buttons, not iOS switches)
9. Support Dark Mode (Appearance menu)
10. **macOS 26+:** Adopt Liquid Glass for window chrome
11. Use SF Symbols at appropriate sizes for macOS
12. Support system color picker
13. Provide About window, Preferences/Settings window

### macOS Layout Rules
- Standard window padding: 20pt
- Toolbar height: 38pt (standard), 52pt (expanded)
- Sidebar width: 200-320pt
- Minimum window size: Define reasonable minimums
- Controls are smaller than iOS (no 44pt minimum - precision input)

### macOS-Specific Controls
| Control | macOS Style | iOS Equivalent |
|---------|------------|----------------|
| Checkbox | Standard checkbox | Toggle/Switch |
| Radio Button | Standard radio | Segmented Control |
| Pop-Up Button | Dropdown menu | Picker |
| Disclosure Triangle | Expandable sections | Disclosure Group |
| Stepper | +/- arrows | Stepper |

---

## 6.4 Designing for watchOS

**Reference:** https://developer.apple.com/design/human-interface-guidelines/designing-for-watchos

### Core Principles
- **Glanceable** - Information visible in < 2 seconds
- **Actionable** - Quick interactions, not lengthy tasks
- **Focused** - Show only what's needed right now
- **Personal** - On the wrist, intimate interaction

### watchOS-Specific Requirements
1. Design for glanceability - users look for < 5 seconds typically
2. Support Digital Crown for scrolling and value adjustment
3. Use vertical scrolling only (no horizontal swipes for navigation)
4. Support complications for watch face integration
5. Support Always On Display (dim state)
6. Minimize text - use visuals and icons
7. Large, tappable controls (the whole screen is small)
8. Use dark backgrounds (blend with bezel)
9. Support all screen sizes: 40mm (Series 4-6 small), 41mm (Series 7+ small), 44mm (Series 4-6 large), 45mm (Series 7+ large), 49mm (Ultra)
10. **watchOS 26+:** Adopt Liquid Glass
11. Support Smart Stack widgets
12. Design for offline use (Watch may not have phone nearby)
13. Preserve battery - minimize animations and background work

### watchOS Layout Rules
- Full-width content with system margins
- Navigation: Page-based (horizontal swipe) or hierarchical (push/pop)
- Lists are the primary content pattern
- Buttons should be full-width
- Use system colors (vibrant on dark backgrounds)

### Always On Display
- Provide a dimmed version of your interface
- Reduce bright colors and white areas
- Update once per minute maximum in Always On state
- Hide sensitive information in Always On state

---

## 6.5 Designing for tvOS

**Reference:** https://developer.apple.com/design/human-interface-guidelines/designing-for-tvos

### Core Principles
- **10-foot experience** - Designed for viewing from across the room
- **Focus-based navigation** - Siri Remote drives focus between elements
- **Immersive content** - Full-screen, cinematic presentation
- **Shared experience** - Multiple viewers, simple interactions

### tvOS-Specific Requirements
1. All navigation is focus-based (no touch screen)
2. Use focus effects (scale, shadow, parallax)
3. Support Siri Remote (swipe surface, buttons)
4. Large text and UI elements (10-foot viewing distance)
5. Full-screen content layout (no status bar)
6. Support Top Shelf extensions
7. Use parallax effect on app icons and content images
8. Support game controllers
9. Design for 1920x1080 (1080p) and 3840x2160 (4K)
10. Minimum element size: 66pt for focusable items

### tvOS Layout Rules
- Safe area margins: 60pt (top/bottom), 80pt (left/right)
- Content should be large and readable from 10 feet
- Use focus movement for navigation (D-pad paradigm)
- Buttons should be large with clear focus states
- Background images should be high-quality, full-bleed

---

## 6.6 Designing for visionOS (Apple Vision Pro)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/designing-for-visionos

### Core Principles
- **Spatial computing** - Apps exist in 3D space around the user
- **Eye and hand input** - Look to target, pinch to select
- **Immersion spectrum** - From windows to full immersion
- **Comfort first** - Prevent visual fatigue and motion discomfort

### visionOS-Specific Requirements
1. Design for windows (flat 2D), volumes (3D bounded), and spaces (immersive)
2. Support eye tracking as primary input (never record eye data)
3. Support hand gestures (pinch, drag, zoom)
4. Consider depth and spatial relationships
5. Use glass material for window backgrounds
6. Support ornaments for floating UI elements
7. Design for mixed reality (passthrough) by default
8. Full immersion should be opt-in, not default
9. Minimize motion to prevent discomfort
10. Respect the user's physical space

### Immersive Experiences
**Reference:** https://developer.apple.com/design/human-interface-guidelines/immersive-experiences

| Immersion Level | Description |
|----------------|-------------|
| Window | Standard flat 2D window floating in space |
| Volume | Bounded 3D container; visible alongside other apps |
| Full Space (mixed) | App has full rendering control; real world still visible through passthrough |
| Full Space (full) | Complete virtual environment, passthrough hidden |

### Spatial Layout
**Reference:** https://developer.apple.com/design/human-interface-guidelines/spatial-layout

1. Place windows at comfortable viewing distances
2. Keep interactive elements from overlapping in space
3. Use depth to create hierarchy (closer = more important)
4. Ensure content is readable at expected viewing distances
5. Support both seated and standing use
6. Center important content in the user's field of view
7. Portrait-oriented progressive immersion is available

### visionOS Input Model
- Support both indirect interaction (look + pinch from a distance) and direct touch (reaching out to touch when close to the element).
- Do not suppress the system hover effect on interactive elements — it is the user's only visual confirmation of gaze targeting.

### visionOS Layout Rules
- Window min size: 734 x 414 pt
- Standard window padding: 36pt
- Interactive elements: 60pt minimum for gaze selection
- Spacing between interactive elements: 16pt minimum
- Z-depth separation between layers: Subtle (don't create uncomfortable parallax)

---

## 6.7 Designing for CarPlay

**Reference:** https://developer.apple.com/design/human-interface-guidelines/carplay

### Core Principles
- **Driving-safe** - Minimal distraction, glanceable information
- **Voice-first** - Siri integration for hands-free control
- **System-controlled layout** - CarPlay controls the layout, not your app
- **Limited categories** - Audio, messaging, navigation, EV charging, fueling, parking, quick food ordering

### CarPlay Requirements
1. Follow strict template-based layouts (system-controlled)
2. Support Siri for voice interactions
3. Minimize visual complexity
4. Large touch targets for in-car use
5. Support the next-generation CarPlay design system (2024+)
6. Each automaker can express vehicle character through the design system
7. Support widgets and Live Activities in CarPlay

### CarPlay Templates
CarPlay apps must use system-provided templates. Template availability is restricted by app category.

| Template | Description |
|----------|-------------|
| CPListTemplate | Scrollable list of items (navigation, audio, etc.) |
| CPGridTemplate | Grid of buttons (limited categories) |
| CPTabBarTemplate | Tab-based navigation between templates |
| CPNowPlayingTemplate | Playback controls for audio apps |
| CPMapTemplate | Map with navigation overlays (navigation apps only) |
| CPPointOfInterestTemplate | Location-based POI listings |
| CPInformationTemplate | Static information display with action buttons |
| CPAlertTemplate | Modal alerts and confirmations |

**Important:** Category-to-template restrictions are enforced by the system. Audio apps may not use CPMapTemplate; navigation apps have access to templates unavailable to other categories. Always verify entitlement requirements for your app category.

---

## 6.8 Designing for Games (Cross-Platform)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/designing-for-games

### Core Principles
- **Onboarding through play** - Teach mechanics in-context; avoid long tutorial screens before gameplay begins
- **Controller-agnostic input** - Support touch, keyboard, game controller, and platform-native input simultaneously
- **Accessibility as a requirement** - Provide subtitles, color-blind modes, and motor accommodations
- **Respect the platform** - Follow each platform's safe areas, monetization norms, and input model

### Game Design Requirements
1. **Onboarding:** Introduce mechanics progressively during play, not via mandatory pre-game tutorials
2. **Input support:** Design for all available input types on each platform — touch (iOS/iPadOS), keyboard (macOS/iPadOS), game controller (all platforms), and spatial game controller (visionOS)
3. **Game Center:** Integrate leaderboards and achievements via Game Center where appropriate
4. **HUDs:** Design heads-up displays that respect platform safe areas on all screen sizes and orientations
5. **Session management:** Provide clear, reliable pause, save, and resume flows — users must never lose progress unexpectedly
6. **Touch controls:** Use large touch targets (minimum 44x44 pt); position controls within thumb-reachable zones on iPhone and iPad
7. **Monetization UX:** Follow platform-specific App Store guidelines for in-app purchase UX; do not use dark patterns (false urgency, hidden costs, manipulative prompts)
8. **visionOS:** Support the spatial game controller in visionOS immersive experiences

### Accessibility Requirements for Games
- **Subtitles and captions:** Provide subtitles for all in-game dialogue and story-critical audio
- **Color-blind modes:** Do not rely on color alone to convey game-critical information; provide alternative visual treatments
- **Motor accommodations:** Support remappable controls, adjustable game speed where possible, and switch access

### Platform Input Matrix
| Input Type | iOS | iPadOS | macOS | tvOS | visionOS | watchOS |
|-----------|-----|--------|-------|------|----------|---------|
| Touch | Required | Required | — | — | Direct touch | Limited |
| Keyboard | — | Supported | Required | — | Supported | — |
| Game Controller | Supported | Supported | Supported | Supported | Supported | — |
| Spatial Controller | — | — | — | — | Required (immersive) | — |
| Focus/Remote | — | — | — | Required | — | — |
