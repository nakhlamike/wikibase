# Chapter 02: Foundations

> **NO DEVIATION FROM THESE FOUNDATIONS SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/foundations

> **Note:** Accessibility is covered in Chapter 08. App Icons are covered in Chapter 11.

---

## 2.1 Color

**Reference:** https://developer.apple.com/design/human-interface-guidelines/color

### System Colors (Mandatory First Choice)
Always prefer system-defined colors. They automatically adapt to:
- Light and Dark Mode
- Increased Contrast accessibility setting
- Vibrancy contexts (materials, Liquid Glass)
- Platform-specific appearance

#### iOS/iPadOS System Colors
| Color Name | Light Mode | Dark Mode | Purpose |
|-----------|-----------|----------|---------|
| systemRed | #FF3B30 | #FF453A | Destructive actions, errors |
| systemOrange | #FF9500 | #FF9F0A | Warnings, attention |
| systemYellow | #FFCC00 | #FFD60A | Caution, highlights |
| systemGreen | #34C759 | #30D158 | Success, positive actions |
| systemMint | #00C7BE | #63E6E2 | Fresh accents |
| systemTeal | #30B0C7 | #40CBE0 | Information |
| systemCyan | #32ADE6 | #64D2FF | Links, interactive |
| systemBlue | #007AFF | #0A84FF | Primary actions, links (default tint) |
| systemIndigo | #5856D6 | #5E5CE6 | Creative features |
| systemPurple | #AF52DE | #BF5AF2 | Premium features |
| systemPink | #FF2D55 | #FF375F | Social, expressive |
| systemBrown | #A2845E | #AC8E68 | Earthy, natural |

#### System Gray Colors (iOS/iPadOS)
| Color Name | Light Mode | Dark Mode |
|-----------|-----------|----------|
| systemGray | #8E8E93 | #8E8E93 |
| systemGray2 | #AEAEB2 | #636366 |
| systemGray3 | #C7C7CC | #48484A |
| systemGray4 | #D1D1D6 | #3A3A3C |
| systemGray5 | #E5E5EA | #2C2C2E |
| systemGray6 | #F2F2F7 | #1C1C1E |

### Color Best Practices
1. **Use a limited color palette** - One accent color + system colors
2. **Ensure sufficient contrast** - WCAG AA minimum (4.5:1 for body text, 3:1 for large text)
3. **Don't rely on color alone** to convey information (accessibility requirement)
4. **Test colors in both** Light Mode and Dark Mode
5. **Test with Increased Contrast** accessibility setting enabled
6. **Use semantic colors** (label, secondaryLabel, tertiaryLabel, quaternaryLabel) for text
7. **Use system background colors** (systemBackground, secondarySystemBackground, tertiarySystemBackground)
8. **Support vibrancy** when content appears over materials
9. **For Liquid Glass (iOS 26+):** Use system colors that adapt automatically to the glass material; avoid opaque colors on glass surfaces
10. **Never hardcode color values** - always use named/semantic colors that adapt

### Color for Liquid Glass (iOS 26+)
- Liquid Glass surfaces automatically adjust content colors for legibility
- Use system-provided tint colors that work with glass materials
- Avoid high-saturation colors directly on glass surfaces
- Let the system handle the color adaptation - don't fight it
- Test color choices against various wallpapers and backgrounds

### Semantic Label Colors
| Token | Purpose |
|-------|---------|
| label | Primary text |
| secondaryLabel | Secondary text |
| tertiaryLabel | Tertiary text |
| quaternaryLabel | Quaternary text |
| placeholderText | Placeholder text in inputs |
| separator | Thin separators |
| opaqueSeparator | Separators that don't blend |
| link | Clickable links |

### Semantic Background Colors
| Token | Purpose |
|-------|---------|
| systemBackground | Primary background |
| secondarySystemBackground | Grouped content background |
| tertiarySystemBackground | Nested grouped content |
| systemGroupedBackground | Table view grouped style background |
| secondarySystemGroupedBackground | Grouped table cell background |
| tertiarySystemGroupedBackground | Nested grouped table cell |

### Color in watchOS
- Use dark black backgrounds to blend with the bezel
- Use vibrant, saturated colors for content on dark backgrounds
- System green is the default accent for Activity

### Color in visionOS
- Balance brightness levels to avoid visual strain
- Use subtle, desaturated colors for large background areas
- Bright, saturated colors work for small interactive elements
- Consider how colors appear in passthrough (mixed reality)

---

## 2.2 Typography

**Reference:** https://developer.apple.com/design/human-interface-guidelines/typography

### System Fonts
| Font | Platform | Purpose |
|------|----------|---------|
| SF Pro | iOS, iPadOS, macOS, tvOS | Primary system font |
| SF Compact | watchOS | Optimized for small screens |
| SF Mono | All | Code, monospaced content |
| New York | All | Serif reading face |
| SF Pro Rounded | All | Friendly, approachable contexts |

### Font Weights (9 Available)
1. Ultralight
2. Thin
3. Light
4. Regular
5. Medium
6. Semibold
7. Bold
8. Heavy
9. Black

### Dynamic Type Styles (iOS/iPadOS) - MANDATORY SUPPORT
| Style | Default Size | Weight | Leading |
|-------|-------------|--------|---------|
| Large Title | 34pt | Regular | 41pt |
| Title 1 | 28pt | Regular | 34pt |
| Title 2 | 22pt | Regular | 28pt |
| Title 3 | 20pt | Regular | 25pt |
| Headline | 17pt | Semibold | 22pt |
| Body | 17pt | Regular | 22pt |
| Callout | 16pt | Regular | 21pt |
| Subheadline | 15pt | Regular | 20pt |
| Footnote | 13pt | Regular | 18pt |
| Caption 1 | 12pt | Regular | 16pt |
| Caption 2 | 11pt | Regular | 13pt |

### Typography Rules
1. **ALWAYS support Dynamic Type** - Use text styles, not fixed sizes
2. **Minimum text size: 11 points** - Nothing smaller is readable
3. **Use text styles** (Body, Title, Caption) instead of arbitrary sizes
4. **Let text truncate gracefully** with ellipsis when space is constrained
5. **Support Bold Text** accessibility setting
6. **Use SF Pro Display** for sizes 20pt and above (automatic with system font)
7. **Use SF Pro Text** for sizes below 20pt (automatic with system font)
8. **Never disable text scaling** for accessibility
9. **Test at the largest Dynamic Type size** (Accessibility XXL)
10. **Use emphasized weights** for critical information within a text style

### Typography for visionOS
- Use billboarding to keep text facing the user in 3D space
- Minimum text size in spatial contexts is larger than flat screens
- Consider reading distance when choosing text sizes

### Custom Fonts
- If using custom fonts, you MUST still support Dynamic Type scaling
- Map your custom font sizes to the system text styles
- Provide the same range of weights as the system font where possible
- Test extensively with Dynamic Type accessibility sizes

---

## 2.3 Layout

**Reference:** https://developer.apple.com/design/human-interface-guidelines/layout

### Safe Areas
- **ALWAYS respect Safe Areas** - Never place content under the status bar, Home indicator, or Dynamic Island
- Use Auto Layout / SwiftUI layout system to adapt to all screen sizes
- Content should extend to edges for visual effect but interactive elements stay in Safe Areas

### Device Screen Specifications (Current Devices)

#### iPhone
| Device | Screen Size | Points | Scale | Safe Area (top/bottom) |
|--------|------------|--------|-------|----------------------|
| iPhone 17 Pro Max | 6.9" | 440 x 956 | @3x | 59/34 |
| iPhone 17 Pro | 6.3" | 402 x 874 | @3x | 59/34 |
| iPhone 17 | 6.1" | 393 x 852 | @3x | 59/34 |
| iPhone 17 Air | 6.6" | 430 x 932 | @3x | 59/34 |
| iPhone 16 Pro Max | 6.9" | 440 x 956 | @3x | 59/34 |
| iPhone 16 Pro | 6.3" | 402 x 874 | @3x | 59/34 |
| iPhone 16 Plus | 6.7" | 430 x 932 | @3x | 59/34 |
| iPhone 16 | 6.1" | 393 x 852 | @3x | 59/34 |
| iPhone SE (3rd) | 4.7" | 375 x 667 | @2x | 20/0 |

#### iPad
| Device | Screen Size | Points |
|--------|------------|--------|
| iPad Pro 13" (M4) | 13" | 1032 x 1376 |
| iPad Pro 11" (M4) | 11" | 834 x 1194 |
| iPad Air 13" | 13" | 1032 x 1376 |
| iPad Air 11" | 11" | 820 x 1180 |
| iPad (10th) | 10.9" | 820 x 1180 |
| iPad mini (A17) | 8.3" | 744 x 1133 |

#### Apple Watch
> **Note:** Verify against Apple's official specifications for the latest devices. Device names and specs below may be speculative for unreleased hardware.

| Device | Screen Size | Points |
|--------|------------|--------|
| Ultra 3 | 49mm | 205 x 251 |
| Series 11 (46mm) | 46mm | 198 x 242 |
| Series 11 (42mm) | 42mm | 176 x 215 |
| SE 3 | 44mm/40mm | 184x224 / 162x197 |

### Layout Principles
1. **Use standard margins** - 16pt on iPhone, 20pt on iPad
2. **Align content to a grid** - Consistency creates trust
3. **Use system spacing** values (8pt grid system base)
4. **Create clear visual hierarchy** with spacing and grouping
5. **Support all orientations** unless your app has a strong reason not to
6. **Adapt to multitasking** sizes on iPad (1/3, 1/2, 2/3, full screen)
7. **Never hard-code widths** - Use flexible/responsive layouts
8. **Center content vertically** in visionOS windows
9. **Avoid system control areas** in iPadOS (Home indicator, multitasking indicators)
10. **For Liquid Glass:** Content should extend edge-to-edge beneath glass toolbars and tab bars

### Readable Content Width
- On wide screens (iPad, Mac), constrain text to a readable width
- The system provides `readableContentGuide` for this purpose
- Don't stretch text across the full width of a 13" iPad

### Adaptive Layouts
- Use Size Classes to adapt between compact and regular widths
- Compact width: single column, full-width content
- Regular width: multi-column, sidebars, split views
- Design for the smallest screen first, then expand

---

## 2.4 Icons

**Reference:** https://developer.apple.com/design/human-interface-guidelines/icons

### SF Symbols (Primary Icon System)
- **6,900+ symbols** in SF Symbols 7
- Available in 9 weights and 3 scales (small, medium, large)
- Automatically align with SF Pro text
- Support 4 rendering modes:
  1. **Monochrome** - Single color
  2. **Hierarchical** - Primary + secondary opacity levels
  3. **Palette** - Custom multi-color
  4. **Multicolor** - Fixed, Apple-defined colors

### SF Symbols 7 Features (Latest)
- **Draw** animation preset
- **Variable Draw** animation
- **New Annotation** capabilities
- **Enhanced Magic Replace**
- **Gradient rendering** support

### Common Action Icons (SF Symbols)
| Action | Symbol Name |
|--------|------------|
| Add | plus |
| Remove | minus |
| Delete | trash |
| Edit | pencil |
| Share | square.and.arrow.up |
| Search | magnifyingglass |
| Settings | gear |
| Info | info.circle |
| Close | xmark |
| Back | chevron.left |
| Forward | chevron.right |
| More | ellipsis |
| Refresh | arrow.clockwise |
| Download | arrow.down.circle |
| Favorite | heart |
| Bookmark | bookmark |
| Camera | camera |
| Photo | photo |
| Location | location |
| Send | paperplane |
| Compose | square.and.pencil |
| Filter | line.3.horizontal.decrease |

### Icon Design Rules
1. **Use SF Symbols first** - Only create custom icons when no symbol exists
2. **Match icon weight** to accompanying text weight
3. **Use consistent icon sizes** throughout your app
4. **Ensure icons are recognizable at small sizes**
5. **Don't add text to icons** - Use labels instead
6. **Custom symbols** should follow SF Symbol design metrics
7. **Provide filled and outlined variants** where appropriate
8. **For tab bars:** Use filled variants for selected state

---

## 2.5 Images

**Reference:** https://developer.apple.com/design/human-interface-guidelines/images

### Image Requirements
1. **Provide @2x and @3x** assets for all raster images
2. **Use PDF vectors** when possible for scalability
3. **Display images at intended aspect ratio** - Never distort
4. **Support Dark Mode** variants where images need adaptation
5. **Use Asset Catalogs** for image management
6. **Optimize file sizes** - Large images impact performance and memory

### Image Best Practices
- Use appropriate compression (HEIF for photos, PNG for UI elements)
- Provide Wide Color (P3) images when color accuracy matters
- Include image descriptions for VoiceOver accessibility
- Use placeholder images or shimmer effects while loading
- Support spatial photos and spatial scenes in visionOS

---

## 2.6 Materials

**Reference:** https://developer.apple.com/design/human-interface-guidelines/materials

### Material Types
Materials are translucent effects that create depth and hierarchy.

#### Traditional Materials (Pre-Liquid Glass)
| Material | Thickness | Use Case |
|----------|-----------|----------|
| Ultra Thin | Lightest blur | Subtle background separation |
| Thin | Light blur | Secondary surfaces |
| Regular | Medium blur | Standard overlays |
| Thick | Heavy blur | Primary overlays |
| Chrome | Opaque-adjacent chrome finish for bars and navigation elements | Navigation bars, toolbars |

#### Vibrancy Levels
| Level | Purpose |
|-------|---------|
| Primary (Label) | Primary content on materials |
| Secondary | Secondary content on materials |
| Tertiary | Tertiary content on materials |
| Quaternary | Thin separators on materials |

#### Liquid Glass (iOS 26+, macOS 26+, watchOS 26+, visionOS 26+)
See Chapter 10 for comprehensive Liquid Glass guidelines.

### Material Rules
1. **Use system-provided materials** - Don't recreate blur effects manually
2. **Apply vibrancy** to content on translucent surfaces
3. **Materials provide context** - They show what's behind the current surface
4. **Layer materials intentionally** - Don't stack multiple translucent layers
5. **Use appropriate thickness** for the level of separation needed

### SwiftUI Material API
```swift
// Apply a regular material background
.background(.regularMaterial)

// Other material options:
// .ultraThinMaterial, .thinMaterial, .regularMaterial, .thickMaterial, .ultraThickMaterial
```

### Materials in visionOS
- Glass windows are the primary surface type
- Materials define the visual relationship between virtual and physical space
- Use material thickness to indicate interactive vs. passive areas

### Materials in watchOS
- Use materials to provide context and orientation
- Dark backgrounds blend with the watch bezel

---

## 2.7 Motion

**Reference:** https://developer.apple.com/design/human-interface-guidelines/motion

### Motion Principles
1. **Motion should be meaningful** - Every animation must serve a purpose
2. **Motion provides feedback** - Confirm actions, show state changes
3. **Motion creates continuity** - Connect transitions between screens
4. **Motion establishes hierarchy** - Show spatial relationships
5. **Motion should be natural** - Follow physics (momentum, gravity, elasticity)

### Motion Guidelines
- **Keep animations short** - 200-500ms for most transitions
- **Use system animations** whenever possible
- **Match animation curves** to the action (ease-in for departure, ease-out for arrival)
- **Respect Reduce Motion** accessibility setting - Provide alternative transitions
- **Don't animate purely for decoration** - Every motion must communicate something
- **Use spring animations** for natural, physical-feeling motion
- **Minimize peripheral motion** in visionOS to prevent discomfort

### Liquid Glass Motion (iOS 26+)
- Glass surfaces respond to movement with subtle light refraction
- Toolbar transitions use smooth scroll-edge effects
- Tab bar transitions should feel fluid and connected
- Content beneath glass should scroll smoothly

### Motion for Games
- Use motion to reinforce game mechanics
- Provide impact feedback through animation and haptics
- Screen shake should be subtle and purposeful
- Always respect Reduce Motion setting even in games

---

## 2.8 SF Symbols Deep Dive

**Reference:** https://developer.apple.com/design/human-interface-guidelines/sf-symbols

### Symbol Configuration
```
// Always configure symbols with the appropriate rendering mode
Image(systemName: "heart.fill")
    .symbolRenderingMode(.hierarchical)
    .font(.title)
```

### Animation Presets (SF Symbols 7)
| Animation | Effect | Use Case |
|-----------|--------|----------|
| Appear | Fade/scale in | Element entry |
| Disappear | Fade/scale out | Element exit |
| Bounce | Spring bounce | Attention/confirmation |
| Pulse | Opacity pulse | Ongoing activity |
| Variable Color | Layer-by-layer color | Progress/activity |
| Scale | Size change | Selection/emphasis |
| Wiggle | Rotation oscillation | Alert/notification |
| Rotate | Full rotation | Loading/refresh |
| Breathe | Slow pulse | Passive activity |
| Draw | Stroke drawing | Path reveal |
| Variable Draw | Progressive draw | Progressive reveal |
| Replace | Cross-transition | State change |
| Magic Replace | Intelligent symbol-to-symbol morphing with automatic layered transition | Seamless state/icon swap |

> **SF Symbols 7:** Includes hundreds of new symbols across all categories. Always check the SF Symbols app for the latest additions before creating a custom symbol.

### Symbol Categories
- General, Communication, Weather, Objects & Tools, Devices, Gaming
- Connectivity, Transportation, Accessibility, Privacy & Security
- Human, Home, Fitness, Nature, Editing, Text Formatting
- Media, Keyboard, Commerce, Time, Health, Shapes, Arrows, Indices, Math

### Custom Symbol Rules
1. Export from SF Symbols app template
2. Match the 9 weights and 3 scales
3. Align to the same optical metrics
4. Test at all sizes and weights
5. Support all four rendering modes

---

## 2.9 Branding

**Reference:** https://developer.apple.com/design/human-interface-guidelines/branding

### Tint Color as Brand Expression
- The app's tint color is the primary vehicle for brand identity within the platform
- Choose a single tint color that reflects the brand and meets contrast requirements
- Apply it consistently to interactive elements (buttons, links, selected states)
- Avoid overusing the tint — use it to highlight what matters most

### App Naming Conventions
- App names should be short, memorable, and easy to type
- Avoid generic names that could conflict with system app names
- Do not include platform names (e.g., "for iPhone") in the app name
- Use title case for the app name as it appears in the Home Screen

### Brand Mark Placement
- Brand marks (logos, wordmarks) belong in onboarding, About screens, and splash screens
- Do not place persistent logos in the navigation bar — use the app name or a relevant title
- Keep brand marks proportionate and do not let them dominate functional UI
- Respect minimum clear space around brand marks

### Apple Trademark Restrictions
- Do not use Apple product names, SF Symbols, or Apple logos in your own branding
- Do not imply Apple endorsement or partnership
- Follow Apple's guidelines for referencing compatibility (e.g., "Works with iPhone")
- Review Apple's trademark guidelines at https://www.apple.com/legal/intellectual-property/trademark/

### Integrating Brand Without Overriding Platform Conventions
1. **Use the tint color system** — don't replace system controls with custom-styled replicas
2. **Keep navigation patterns standard** — users expect back buttons, tab bars, and sheets to behave consistently
3. **Brand through content, not chrome** — imagery, illustration, and tone carry brand personality without breaking conventions
4. **Custom fonts are permitted** but must still support Dynamic Type scaling
5. **Avoid full-screen brand takeovers** after the initial launch experience

---

## 2.10 Dark Mode

**Reference:** https://developer.apple.com/design/human-interface-guidelines/dark-mode

### Elevated Surface Behavior
- In Dark Mode, elevated surfaces use **lighter** grays, not darker ones
- This mirrors physical light behavior: raised surfaces catch more light
- systemGray6 (#1C1C1E) is the base; elevated cards use systemGray5 (#2C2C2E) and above
- Never make elevated surfaces darker than their background in Dark Mode

### UIUserInterfaceStyle API
```swift
// Detect the current interface style
traitCollection.userInterfaceStyle // .light, .dark, or .unspecified

// Override for a specific view or view controller
overrideUserInterfaceStyle = .dark

// SwiftUI environment
@Environment(\.colorScheme) var colorScheme // .light or .dark
```

### Testing Matrix
Every screen must be tested across all four combinations:

| | Standard Contrast | Increased Contrast |
|---|---|---|
| **Light Mode** | Required | Required |
| **Dark Mode** | Required | Required |

Use the Xcode Simulator's Environment Overrides panel to toggle all four states quickly.

### Dark-Specific Image Assets
- In Asset Catalog, add a Dark appearance variant for images that contain light backgrounds or fine light lines
- Photography generally does not need a Dark variant
- UI illustrations, diagrams, and iconographic images often do
- Use `UIImageAsset` or `NSImageAsset` for programmatic image switching

### Web Content and prefers-color-scheme
- Web views embedded in the app automatically receive the system appearance via `WKWebView`
- Implement `prefers-color-scheme` media query in web content to match native appearance:
```css
@media (prefers-color-scheme: dark) {
  body { background: #1c1c1e; color: #f2f2f7; }
}
```

---

## 2.11 Inclusion

**Reference:** https://developer.apple.com/design/human-interface-guidelines/inclusion

### Inclusive Language
- Use plain, straightforward language accessible to a wide audience
- Avoid idioms, slang, and culturally specific expressions that do not translate
- Do not use language that demeans, excludes, or stereotypes any group
- Prefer gender-neutral terms (e.g., "they/them" for unknown individuals)
- Avoid ableist language (e.g., "crazy", "blind to", "lame")

### Representing Diversity in Imagery
- Use imagery that reflects the diversity of the real world
- Include people of different ages, skin tones, body types, abilities, and backgrounds
- Avoid tokenism — diversity should feel natural, not performative
- When using human figures (including SF Symbols person glyphs), vary representation across the experience

### Avoiding Stereotypes
- Do not associate specific groups with specific roles, behaviors, or traits
- Review imagery and copy for unintentional stereotype reinforcement
- Apply the same scrutiny to icons, illustrations, and emoji choices

### Multi-Script Text Support
- Design layouts that accommodate scripts with different directionality (LTR, RTL, vertical)
- Test UI strings with CJK (Chinese, Japanese, Korean) characters, which are wider
- Test with long compound words from languages such as German or Finnish
- Use `NSLocalizedString` / `String(localized:)` for all user-facing text — never hardcode strings

### Cultural Sensitivity in Icons and Imagery
- Hand gestures have different meanings across cultures — avoid ambiguous gestures
- Colors carry cultural connotations — test color choices with international audiences
- Religious, political, and national symbols should be used with care
- Default to abstract, universal metaphors where possible

---

## 2.12 Privacy

**Reference:** https://developer.apple.com/design/human-interface-guidelines/privacy

### Permission Request Timing
- **Request permissions at the moment of need**, not at app launch
- The user must understand why the permission is needed before the system prompt appears
- Show a custom pre-prompt screen explaining the benefit before triggering the system dialog
- Never request permissions speculatively "in case" the user needs a feature

### Purpose String Requirements
All permission usage description strings in `Info.plist` must:
- Clearly state what data is accessed
- Explain specifically how it will be used
- Be written in plain language (not legal boilerplate)
- Match the actual use (App Review will reject misleading strings)

| Key | Data Type |
|-----|-----------|
| NSCameraUsageDescription | Camera |
| NSMicrophoneUsageDescription | Microphone |
| NSLocationWhenInUseUsageDescription | Location (foreground) |
| NSLocationAlwaysUsageDescription | Location (always) |
| NSPhotoLibraryUsageDescription | Photo library (read) |
| NSPhotoLibraryAddUsageDescription | Photo library (add only) |
| NSContactsUsageDescription | Contacts |
| NSCalendarsUsageDescription | Calendars |

### Progressive Permission Pattern
1. User triggers a feature that requires a permission
2. App presents a custom screen explaining the benefit and how data is used
3. User taps "Continue" — system permission dialog appears
4. If denied: degrade gracefully and offer a path to Settings to reconsider

### Data Minimization
- Request only the data your app actually needs
- Request the least-privileged scope (e.g., "When In Use" location vs. "Always")
- Do not retain data longer than necessary
- Provide in-app deletion of user data where applicable

### Privacy Nutrition Labels
- App Store privacy nutrition labels must accurately reflect all data collection
- Include third-party SDK data collection (analytics, ads, crash reporting) in the label
- Review and update the label whenever SDKs or data practices change

### On-Device Processing Preference
- Prefer on-device ML and processing over sending data to servers
- Use Core ML, Create ML, and on-device frameworks to keep data local
- Clearly communicate when data leaves the device

### ATTrackingManager
```swift
import AppTrackingTransparency

// Request tracking authorization — call AFTER app is active, not at launch
ATTrackingManager.requestTrackingAuthorization { status in
    switch status {
    case .authorized: // Enable personalized ads/tracking
    case .denied, .restricted, .notDetermined: // Use non-personalized path
    @unknown default: break
    }
}
```
- Only request if your app actually uses cross-app tracking
- Must include `NSUserTrackingUsageDescription` in `Info.plist`

---

## 2.13 Right to Left

**Reference:** https://developer.apple.com/design/human-interface-guidelines/right-to-left

### SwiftUI Automatic RTL Mirroring
SwiftUI automatically mirrors the layout for RTL locales. Most standard layouts require no extra work:
```swift
// HStack automatically flips to trailing-leading order in RTL
HStack {
    Image(systemName: "chevron.left")
    Text("Back")
}
// In Arabic/Hebrew locale: chevron appears on the right, text on the left
```

### Elements That Flip in RTL
| Element | RTL Behavior |
|---------|-------------|
| Navigation bar back button | Moves to right side, chevron points right |
| Chevron icons (forward/back) | Horizontally mirrored |
| List disclosure indicators | Mirrored |
| Page curl / swipe direction | Reversed |
| Text alignment | Trailing becomes leading |
| Leading/trailing layout anchors | Automatically swapped |
| Horizontal stack order | Reversed |

### Elements That Do NOT Flip in RTL
| Element | Reason |
|---------|--------|
| Media playback controls | Universal left-to-right timeline convention |
| Maps and geographic content | Real-world orientation is fixed |
| Clocks and analog dials | Clockwise direction is universal |
| Mathematical expressions | Follow mathematical notation conventions |
| Graphs and charts with time axes | Time flows left-to-right by convention |
| Camera viewfinder | Mirrors physical world |

### Testing RTL
1. In Simulator: Settings > General > Language & Region > set to Arabic or Hebrew
2. In Xcode: Scheme > Run > Options > Application Language > "Right to Left Pseudolanguage"
3. Check all navigation flows, swipe gestures, and icon directions
4. Verify text truncation occurs at the correct end

---

## 2.14 Writing

**Reference:** https://developer.apple.com/design/human-interface-guidelines/writing

### Case Conventions
| Context | Convention | Example |
|---------|-----------|---------|
| Navigation bar titles | Title Case | "Account Settings" |
| Tab bar labels | Title Case | "My Library" |
| Body copy and descriptions | Sentence case | "Your files are saved automatically." |
| Button labels | Sentence case (verb-first) | "Save changes" |
| Alert titles | Title Case | "Delete This Item?" |
| Alert body text | Sentence case | "This action cannot be undone." |
| Menu items | Title Case | "Open in New Tab" |
| Settings labels | Title Case | "Enable Notifications" |

### Button Labels as Verbs
- Button labels must describe the action taken, not the outcome
- Use verb phrases: "Save", "Delete", "Send Message", "Open Settings"
- Avoid vague labels: never use "OK", "Yes", or "No" as the sole button text
- Pair with a descriptive action noun when needed: "Delete Post", "Cancel Subscription"

### Error Message Format
Good error messages have two parts:
1. **What happened** — Describe the problem clearly and without jargon
2. **What to do** — Give the user a concrete next step

| Bad | Good |
|-----|------|
| "Error 403" | "You don't have permission to view this. Contact your administrator to request access." |
| "Upload failed." | "The file couldn't be uploaded. Check your connection and try again." |
| "Invalid input." | "Enter a valid email address, like name@example.com." |

### Avoiding Idioms
- Do not use idioms, slang, or culturally specific phrases
- Phrases like "hit the ground running", "ballpark figure", or "under the hood" do not translate well
- Write plainly; clarity survives translation, idioms do not

### Localization String Length Buffer
- Translated strings are often significantly longer than the English source
- Design UI to accommodate **40% text expansion** as a baseline
- Some languages (German, Finnish) may expand by 50–100% in short strings
- Test your layouts with the "Double-Length Pseudolanguage" in Xcode scheme options
- Never clip or truncate labels by default — use dynamic layout and scrolling where needed
