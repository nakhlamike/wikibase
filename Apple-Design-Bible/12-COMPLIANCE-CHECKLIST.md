# Chapter 12: Compliance Checklist

> **EVERY ITEM ON THIS CHECKLIST MUST BE VERIFIED BEFORE SUBMISSION.**
> **NO DEVIATION SHALL BE TAKEN.**

This checklist covers every major guideline area. Use this before every App Store submission, design review, or code review.

---

## 12.1 Pre-Design Checklist

- [ ] Read the platform-specific "Designing for [platform]" HIG page
- [ ] Downloaded latest Apple Design Resources (Figma/Sketch kit)
- [ ] Installed latest SF Symbols app
- [ ] Installed Icon Composer (for iOS 26+ apps)
- [ ] Installed system fonts (SF Pro, SF Compact, SF Mono, New York)
- [ ] Reviewed Apple Design Award winners for inspiration
- [ ] Identified which HIG chapters apply to your app's features
- [ ] Defined minimum supported OS version and deployment target
- [ ] Confirmed RTL language support requirements (Arabic, Hebrew)
- [ ] Reviewed App Store Review Guidelines Section 4 (Design) before starting

---

## 12.2 Design Foundations Checklist

### Color
- [ ] Using system colors as primary palette
- [ ] Using semantic colors for text (label, secondaryLabel, etc.)
- [ ] Using semantic colors for backgrounds (systemBackground, etc.)
- [ ] All custom colors tested in Light Mode
- [ ] All custom colors tested in Dark Mode
- [ ] All custom colors tested with Increased Contrast
- [ ] Color contrast meets WCAG AA (4.5:1 body text, 3:1 large text)
- [ ] No information conveyed by color alone
- [ ] Colors tested against Liquid Glass surfaces (iOS 26+)
- [ ] Colors defined as named colors in Asset Catalog (not hardcoded)

### Typography
- [ ] Using Dynamic Type text styles (not fixed sizes)
- [ ] All text scales with Dynamic Type settings
- [ ] Tested at LARGEST Dynamic Type size (AX5)
- [ ] Tested at smallest Dynamic Type size (xSmall)
- [ ] Bold Text accessibility setting supported
- [ ] Minimum text size is 11 points
- [ ] Custom fonts (if any) scale with Dynamic Type
- [ ] Text truncates gracefully with ellipsis

### Layout
- [ ] Respects Safe Areas on all devices
- [ ] Works on smallest supported screen (iPhone SE)
- [ ] Works on largest supported screen (iPad Pro 13")
- [ ] Works in portrait and landscape (or has justified landscape restriction)
- [ ] Adaptive layout for Split View sizes (iPad)
- [ ] Standard margins used (16pt iPhone, 20pt iPad)
- [ ] Content within readable width on wide screens
- [ ] No content obscured by Dynamic Island, notch, or Home indicator
- [ ] Content extends edge-to-edge beneath glass (iOS 26+)

### Icons
- [ ] Using SF Symbols for system actions
- [ ] Icon weight matches accompanying text weight
- [ ] Custom icons follow SF Symbol design metrics
- [ ] Consistent icon sizing throughout the app

### Images
- [ ] All raster images provided at @2x and @3x
- [ ] Images maintain correct aspect ratio
- [ ] Images have accessibility descriptions
- [ ] Wide color (P3) images where color accuracy matters
- [ ] Images optimized for file size

### Motion / Animation
- [ ] Animations use spring physics or standard easing curves
- [ ] All animations are under 500ms for transitions
- [ ] Reduce Motion setting replaces animations with fades/dissolves

### Audio
- [ ] Audio session category set correctly for app type
- [ ] Respects Silent Mode (no unexpected audio when muted)
- [ ] Responds to audio interruptions (phone calls, Siri) gracefully
- [ ] Responds to route changes (headphone disconnect) appropriately

### Writing / UX Copy
- [ ] Sentence case used for body copy and descriptions
- [ ] Title case used only for navigation titles and tab labels
- [ ] Button labels use verbs ("Save", "Delete", not "OK")
- [ ] Error messages explain what happened AND what to do

### Branding
- [ ] App icon and brand marks follow HIG placement rules
- [ ] Tint color used as primary brand expression
- [ ] No Apple trademarks used without license

### Privacy
- [ ] Permissions requested at moment of need, not on launch
- [ ] All NSUsageDescription purpose strings are clear and specific
- [ ] Privacy nutrition labels are accurate in App Store Connect

### Right-to-Left
- [ ] Layout mirrors correctly for RTL languages (if supported)
- [ ] Directional icons (chevrons, arrows) mirror appropriately
- [ ] Media controls and clocks do NOT mirror

### Dark Mode
- [ ] Tested in Dark Mode with all screens and states
- [ ] Elevated surfaces use lighter grays (not darker) in Dark Mode
- [ ] Dark Mode image variants provided where needed

---

## 12.3 Components Checklist

### Buttons
- [ ] Touch targets are >= 44x44 points
- [ ] Using verb labels ("Save", "Delete" not "OK")
- [ ] One primary action per screen (Bordered Prominent)
- [ ] Destructive actions in red with confirmation
- [ ] Disabled state is visually dimmed

### Navigation
- [ ] Back button present for all pushed screens
- [ ] Swipe-from-left-edge works for back navigation (iOS)
- [ ] Tab bar has <= 5 tabs
- [ ] Each tab has icon AND label
- [ ] Tab state preserved when switching tabs
- [ ] Navigation hierarchy is clear and predictable
- [ ] Toolbar items appropriate for iOS 26+ unified toolbar

### Lists and Tables
- [ ] Standard cell styles used where appropriate
- [ ] Swipe actions implemented for common operations
- [ ] Self-sizing cells for Dynamic Type
- [ ] Section headers for grouped content
- [ ] Pull-to-refresh where appropriate

### Alerts and Sheets
- [ ] Alerts have descriptive button labels (not "Yes"/"No")
- [ ] Maximum 2-3 buttons per alert
- [ ] Sheets have clear Done/Cancel actions
- [ ] No nested modals
- [ ] Warning before discarding unsaved changes

### Additional Components
- [ ] Menus use SF Symbols for menu item icons
- [ ] Context menus accessible via long-press (iOS) / right-click (macOS)
- [ ] Text fields use correct keyboard type for each input context
- [ ] Pickers use system date/time/color pickers (not custom)
- [ ] Progress indicators: determinate for known duration, indeterminate for unknown
- [ ] Toggles have clear labels and safe default states
- [ ] Popovers used instead of modals for secondary content (iOS 26+)
- [ ] Segmented controls have maximum 5 segments
- [ ] Scroll views support rubber-band scrolling (never disable)

---

## 12.4 Patterns Checklist

### Searching
- [ ] Real-time search results as user types
- [ ] Search suggestions provided
- [ ] Clear button in search field
- [ ] "No Results" state with helpful suggestions

### Onboarding
- [ ] Users can access core features quickly (no long onboarding)
- [ ] Onboarding can be skipped
- [ ] Launch screen matches first screen of app
- [ ] No branding splash screens that delay app access
- [ ] Onboarding doesn't repeat on every launch

### Loading
- [ ] Activity indicator for operations 1-3 seconds
- [ ] Progress bar for operations > 3 seconds
- [ ] Placeholder/skeleton content while loading
- [ ] No empty screens during loading
- [ ] Cancel option for long operations

### Data Entry
- [ ] Correct keyboard type for each input field
- [ ] Autofill supported for common data
- [ ] Real-time validation with inline errors
- [ ] Paste supported in all text fields
- [ ] Content scrolls above keyboard when it appears

### Notifications
- [ ] Permission requested at contextually appropriate moment
- [ ] Notifications are valuable and timely (no marketing)
- [ ] Rich notifications with images/actions where appropriate
- [ ] Focus mode support

### Settings
- [ ] Settings are in the app (not just the Settings app)
- [ ] Changes apply immediately (no Save button)
- [ ] Good defaults minimize need for settings

### System Integration
- [ ] Drag and drop supported (required on iPadOS)
- [ ] Undo/Redo supported (NSUndoManager, three-finger swipe, Cmd+Z)
- [ ] Account deletion available from within the app (App Store requirement)
- [ ] Sign in with Apple offered as first option when third-party login exists
- [ ] State restoration tested (app backgrounds and restores correctly)
- [ ] Haptic feedback used for meaningful interactions
- [ ] Audio session category set correctly (respects Silent mode)
- [ ] Sharing uses system share sheet (UIActivityViewController)
- [ ] Multitasking tested on iPad (Slide Over, Split View, Stage Manager)

---

## 12.5 Accessibility Checklist (CRITICAL)

- [ ] **VoiceOver:** Every element has an accessibility label
- [ ] **VoiceOver:** Logical navigation order
- [ ] **VoiceOver:** All images have descriptions
- [ ] **VoiceOver:** Custom views have correct traits
- [ ] **VoiceOver:** State changes are announced
- [ ] **Dynamic Type:** ALL text scales (tested at AX5)
- [ ] **Dynamic Type:** Layout adapts without clipping/overlap
- [ ] **Bold Text:** Setting is respected
- [ ] **Color contrast:** WCAG AA (4.5:1 body, 3:1 large text)
- [ ] **Color alone:** No info conveyed by color alone
- [ ] **Reduce Motion:** Animations replaced with fades/dissolves
- [ ] **Switch Control:** All features reachable
- [ ] **Keyboard Navigation:** Works on iPad/Mac
- [ ] **Touch targets:** >= 44x44 points
- [ ] **Audio:** Visual alternatives for all sound cues
- [ ] **Large Content Viewer:** Works for fixed-size interactive elements
- [ ] **Button Shapes:** Custom buttons display correctly when enabled
- [ ] **Reduce Transparency:** All backgrounds opaque and legible when enabled
- [ ] **Differentiate Without Color:** States distinguishable without color
- [ ] **Auto-Play Video Previews OFF:** Videos show static thumbnail
- [ ] **Voice Control:** Labels match visible text on tappable elements
- [ ] **Guided Access:** Does not break core flows

---

## 12.6 Platform-Specific Checklist

### iOS
- [ ] Supports all current iPhone screen sizes
- [ ] Respects Dynamic Island/notch
- [ ] Respects Home indicator
- [ ] Supports swipe-from-left-edge back
- [ ] System haptics used for feedback
- [ ] Liquid Glass adopted (iOS 26+)
- [ ] Layered app icon provided (iOS 26+)
- [ ] StandBy mode support considered

### iPadOS
- [ ] Multi-column layout for regular width
- [ ] Supports multitasking (Split View, Slide Over)
- [ ] Keyboard shortcuts supported (hold Command to show)
- [ ] Apple Pencil / Scribble supported
- [ ] Pointer/trackpad interaction supported
- [ ] Drag and drop supported
- [ ] Sidebar navigation for primary categories
- [ ] Stage Manager multi-window tested

### macOS
- [ ] Menu bar with standard menus (App, File, Edit, View, Window, Help)
- [ ] Keyboard shortcuts for all major actions
- [ ] Multiple windows supported
- [ ] Full-screen mode supported
- [ ] macOS-standard controls (checkboxes, radio buttons)
- [ ] Toolbar customization supported
- [ ] About and Preferences windows provided
- [ ] Handoff / Universal Clipboard supported

### watchOS
- [ ] Glanceable design (info visible in < 2 seconds)
- [ ] Dark background (blends with bezel)
- [ ] Digital Crown scrolling supported
- [ ] Complications provided
- [ ] Always On state designed
- [ ] Large, tappable controls
- [ ] Smart Stack widget provided

### tvOS
- [ ] Focus-based navigation works correctly
- [ ] Focus effects (scale, parallax) applied
- [ ] Siri Remote supported
- [ ] Content readable from 10 feet
- [ ] Safe area margins respected (60pt/80pt)
- [ ] 1080p and 4K support
- [ ] Top Shelf extension provided

### CarPlay
- [ ] Uses Apple-provided CarPlay templates only
- [ ] Driver distraction guidelines followed
- [ ] Siri integration for hands-free control
- [ ] Template matches app category restrictions

### visionOS
- [ ] Window design for spatial environment
- [ ] Eye tracking as primary input (60pt min targets)
- [ ] Hand gesture support (pinch to select)
- [ ] Glass material for windows
- [ ] Minimal motion to prevent discomfort
- [ ] Mixed reality considered (passthrough)
- [ ] Ornaments used sparingly

---

## 12.7 Technology Integration Checklist

- [ ] Apple Pay: Official buttons, first payment option
- [ ] Sign in with Apple: Official buttons, first sign-in option
- [ ] Widgets: Glanceable, all sizes, light/dark support
- [ ] Live Activities: All Dynamic Island sizes, real-time data
- [ ] App Shortcuts: Natural-language phrases defined
- [ ] HealthKit: Official icon, minimal data requests
- [ ] iCloud: Seamless sync, offline support
- [ ] Game Center: Access point, leaderboards, achievements
- [ ] Maps: MapKit with standard interactions

---

## 12.8 App Icon Checklist

- [ ] 1024x1024 App Store icon
- [ ] All required sizes in Asset Catalog
- [ ] No text in icon
- [ ] No transparency (iOS)
- [ ] No Apple logos or product imagery
- [ ] Recognizable at 29pt
- [ ] Layered icon via Icon Composer (iOS 26+)
- [ ] Light/dark/tinted variants tested
- [ ] Consistent across all platforms
- [ ] Works on light and dark wallpapers

---

## 12.9 Liquid Glass Checklist (iOS 26+ / macOS 26+)

- [ ] Compiled with iOS 26 / macOS 26 SDK
- [ ] Toolbar items reviewed for unified toolbar
- [ ] Tab bar adopts glass material
- [ ] Scroll-edge effects tested with all content
- [ ] Colors tested against glass surfaces
- [ ] Custom blur effects replaced with system glass
- [ ] Modals reviewed (convert appropriate ones to popovers)
- [ ] Layered app icon created
- [ ] Tested on physical device (glass effects differ from simulator)

---

## 12.10 Final Pre-Submission Checklist

- [ ] App tested on all target devices (real hardware)
- [ ] App tested in Light Mode and Dark Mode
- [ ] App tested with all Dynamic Type sizes
- [ ] App tested with VoiceOver enabled
- [ ] App tested with Reduce Motion enabled
- [ ] App tested with Bold Text enabled
- [ ] App tested with Increased Contrast enabled
- [ ] App tested offline and with poor connectivity
- [ ] App Store screenshots prepared using official bezels
- [ ] App Store description and metadata finalized
- [ ] Privacy manifest and purpose strings accurate
- [ ] App Review Guidelines compliance verified
- [ ] No placeholder content remaining
- [ ] Performance profiled (no jank, smooth scrolling)
- [ ] Memory usage within acceptable limits
- [ ] Launch time under 2 seconds
- [ ] State restoration tested (background and restore)
- [ ] No use of private APIs
- [ ] Tested on oldest supported OS version
- [ ] All privacy permission purpose strings present and meaningful
- [ ] RTL layout tested (if supporting Arabic/Hebrew)
- [ ] Audio session handling tested (Silent mode, interruptions)
- [ ] Crash-free rate verified via Instruments/TestFlight

---

## 12.11 Reference Links for Verification

When in doubt on any guideline, verify against the official source:

| Topic | URL |
|-------|-----|
| Human Interface Guidelines | https://developer.apple.com/design/human-interface-guidelines/ |
| What's New (latest changes) | https://developer.apple.com/design/whats-new/ |
| Design Resources | https://developer.apple.com/design/resources/ |
| App Store Review Guidelines | https://developer.apple.com/app-store/review/guidelines/ |
| SF Symbols | https://developer.apple.com/sf-symbols/ |
| Icon Composer | https://developer.apple.com/icon-composer/ |
| Accessibility | https://developer.apple.com/accessibility/ |
| Documentation | https://developer.apple.com/documentation/ |
| Design Tips | https://developer.apple.com/design/tips/ |
| Design Awards | https://developer.apple.com/design/awards/ |
| New Design Gallery | https://developer.apple.com/design/new-design-gallery/ |
| Adopting Liquid Glass | https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass |

---

**END OF APPLE DESIGN BIBLE**

This document is your definitive reference. Every design decision, every component choice, every color selection, every interaction pattern MUST conform to these guidelines. When building for Apple platforms, there is no room for deviation.

_"Design is not just what it looks like and feels like. Design is how it works." - Steve Jobs_
