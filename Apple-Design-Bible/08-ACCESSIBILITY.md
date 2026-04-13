# Chapter 08: Accessibility

> **NO DEVIATION FROM THESE ACCESSIBILITY REQUIREMENTS SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/accessibility

Accessibility is NOT optional. Every Apple app MUST be accessible. Apple reviews accessibility during App Store review. Apps that fail accessibility standards may be rejected.

---

## 8.1 Core Accessibility Principles

1. **Perceivable** - All information must be presentable to users in ways they can perceive
2. **Operable** - All UI components must be operable by all users
3. **Understandable** - Information and UI operation must be understandable
4. **Robust** - Content must be robust enough for assistive technologies

---

## 8.2 VoiceOver

**Reference:** https://developer.apple.com/design/human-interface-guidelines/voiceover

### VoiceOver Requirements (MANDATORY)
1. **Every interactive element must have an accessibility label**
2. **Every image must have a description** (or be marked as decorative)
3. **Reading order must be logical** (left-to-right, top-to-bottom)
4. **Actions must be accessible** via VoiceOver gestures
5. **Custom views must implement accessibility traits**
6. **State changes must be announced** (loading, errors, updates)

### Label vs Value vs Hint
- **accessibilityLabel** — the name of the element (e.g., "Volume"). Describes what it is.
- **accessibilityValue** — the current state or value (e.g., "75%"). Use for sliders, toggles, progress indicators.
- **accessibilityHint** — what happens when the user activates it (e.g., "Double-tap to adjust"). Use sparingly; only when the action is not obvious from the label alone.

### Decorative Images
- Decorative images MUST be hidden from VoiceOver — they add noise without meaning
  - SwiftUI: `.accessibilityHidden(true)`
  - UIKit: `imageView.isAccessibilityElement = false`
- Every non-decorative image MUST have a descriptive `accessibilityLabel`

### VoiceOver Rotor
- Design for rotor navigation in custom content (e.g., article bodies, canvas views)
- Expose headings, links, and form fields as rotor items
- Implement `UIAccessibilityCustomRotor` / `.accessibilityRotorEntry()` for custom content types

### VoiceOver Best Practices
- **Labels should describe the element's purpose**, not its appearance
  - Good: "Delete message" / Bad: "Red X button"
- **Labels should be concise** - Short enough to be read quickly
- **Hints are optional** - Use only when the action isn't obvious from the label
- **Use accessibility traits** correctly:
  | Trait | Use For |
  |-------|---------|
  | `.button` | Tappable controls |
  | `.link` | Navigational links |
  | `.header` | Section headers |
  | `.image` | Meaningful images |
  | `.staticText` | Non-interactive text |
  | `.searchField` | Search inputs |
  | `.adjustable` | Sliders, steppers |
  | `.selected` | Currently selected items |
  | `.notEnabled` | Disabled controls |

### Accessibility Containers
- Group related elements into accessibility containers
- This allows VoiceOver users to navigate efficiently
- Each container should have a meaningful label
- Use rotor actions for complex custom views

### Custom Actions
- Provide custom VoiceOver actions for complex interactions
- Replace swipe gestures with accessible alternatives
- Ensure drag-and-drop has an accessible alternative

---

## 8.3 Dynamic Type (MANDATORY)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/typography

### Dynamic Type Requirements
1. **ALL text must scale** with Dynamic Type settings
2. Use text styles (not fixed point sizes) whenever possible
3. Support ALL Dynamic Type sizes, including Accessibility sizes:
   | Size Category | Scale Factor |
   |--------------|-------------|
   | xSmall | 0.82x |
   | Small | 0.88x |
   | Medium | 0.94x |
   | Large (Default) | 1.0x |
   | xLarge | 1.06x |
   | xxLarge | 1.12x |
   | xxxLarge | 1.18x |
   | AX1 | 1.65x |
   | AX2 | 1.94x |
   | AX3 | 2.35x |
   | AX4 | 2.76x |
   | AX5 | 3.12x |

4. **Layout must adapt** to larger text sizes without clipping or overlap
5. Test at the LARGEST size (AX5) - layouts must remain functional
6. Text should wrap, not truncate, at large sizes when possible
7. Use multiline labels where needed
8. Support Bold Text accessibility setting
9. Custom fonts MUST also scale with Dynamic Type

### Dynamic Type Implementation
```swift
// CORRECT: Uses text style that scales automatically
Text("Hello")
    .font(.body)

// CORRECT: Custom font that scales
Text("Hello")
    .font(.custom("MyFont", size: 17, relativeTo: .body))

// WRONG: Fixed size that won't scale
Text("Hello")
    .font(.system(size: 17))
```

---

## 8.4 Color and Contrast

### Contrast Requirements (WCAG AA Minimum)
| Content Type | Minimum Contrast Ratio |
|-------------|----------------------|
| Body text (< 18pt) | 4.5:1 |
| Large text (>= 18pt or 14pt bold) | 3:1 |
| UI components and graphical objects | 3:1 |
| Inactive/disabled elements | No requirement (but be reasonable) |

### Color Accessibility Rules
1. **NEVER use color as the only indicator** of information
   - Add text, icons, or patterns alongside color coding
   - Example: Use red + "Error" text + warning icon for errors
2. **Support Increased Contrast** accessibility setting
3. **Test with color filters** for color blindness simulation
4. **Use semantic colors** that automatically adapt to accessibility settings
5. **Provide high-contrast alternatives** for custom colors
6. **Don't use low-contrast placeholder text** - Use the system placeholder color

---

## 8.5 Motion Accessibility

### Reduce Motion (MANDATORY Support)
1. **Check UIAccessibility.isReduceMotionEnabled** / @Environment(\.accessibilityReduceMotion)
2. When Reduce Motion is ON:
   - Replace animations with fade transitions
   - Disable parallax effects
   - Stop auto-playing animations
   - Eliminate bouncing/spring physics
   - Use cross-dissolve instead of sliding transitions
3. **Never force animations** that can't be disabled
4. Avoid large-scale motion that can cause motion sickness
5. In visionOS: Minimize peripheral motion to prevent discomfort

---

## 8.6 Touch Accessibility

### Motor Accessibility
1. **44x44 point minimum** touch targets (critical for users with motor impairments)
2. Support AssistiveTouch
3. Support Switch Control - ensure all features are reachable
4. Don't require precise gestures for essential functions
5. Don't require multi-finger gestures for essential functions
6. Provide alternatives for shake gestures
7. Support full keyboard navigation (iPadOS, macOS)
8. Time-based interactions should be adjustable or avoidable

---

## 8.7 Audio Accessibility

### Hearing Accessibility
1. **Never rely on sound alone** to convey information
2. Provide visual alternatives for all audio cues
3. Support closed captions for video content
4. Support subtitles for spoken content
5. Provide transcripts where applicable
6. Test with system sounds muted

---

## 8.8 Cognitive Accessibility

### Cognitive Accessibility Guidelines
1. Use clear, simple language
2. Maintain consistent navigation patterns
3. Provide clear error messages with recovery steps
4. Don't use time-limited interactions unless essential
5. Allow users to review and confirm destructive actions
6. Support Guided Access for focused use

---

## 8.9 Assistive Access

**Reference:** https://developer.apple.com/design/human-interface-guidelines/accessibility

### Assistive Access (iOS 17+)
- Simplified interface mode for cognitive accessibility
- Apps should provide large, clear controls
- Minimize complexity and choices
- Support the simplified layout mode
- Follow Apple's Assistive Access integration guidelines

---

## 8.10 Accessibility Nutrition Labels

### App Store Accessibility Information
- Declare your app's accessibility features in App Store Connect
- Be honest about accessibility support
- This information appears on your App Store listing
- Users rely on this to decide if your app will work for them

---

## 8.12 Large Content Viewer

**Reference:** https://developer.apple.com/documentation/uikit/uilargecontentviewerinteraction

### Why It Exists
Elements that CANNOT scale with Dynamic Type — tab bar items, toolbar buttons, navigation bar items — must support the Large Content Viewer. When a user with Larger Accessibility Sizes enabled long-presses one of these fixed-size elements, a large overlay appears showing the element's icon and label at a readable size.

### Implementation Rules
- **System controls handle this automatically**: `UITabBar`, `UIToolbar`, `UINavigationBar`, and their SwiftUI equivalents require no extra work.
- **Custom views MUST opt in** if they are fixed-size and interactive:
  - UIKit: Add `UILargeContentViewerInteraction` to the view and set `showsLargeContentViewer = true`, `largeContentTitle`, and `largeContentImage` as needed.
  - SwiftUI: Apply `.accessibilityShowsLargeContentViewer()` — or `.accessibilityShowsLargeContentViewer { Label("Name", image: "icon") }` for a custom viewer.
- **Rule**: Any fixed-size interactive element that cannot grow with Dynamic Type MUST support Large Content Viewer.

```swift
// SwiftUI — custom fixed-size button in a toolbar
Button(action: share) {
    Image(systemName: "square.and.arrow.up")
}
.accessibilityShowsLargeContentViewer {
    Label("Share", systemImage: "square.and.arrow.up")
}
```

---

## 8.13 System Accessibility Settings

Custom UI must respect every relevant system-level accessibility toggle. Ignoring these settings is a failure.

### Button Shapes
- When **Button Shapes** is enabled, the system adds underlines or background fills to tappable text links to make them visually distinct.
- Custom buttons MUST NOT suppress or override this behavior.
- Check: `UIAccessibility.buttonShapesEnabled` / `@Environment(\.accessibilityShowButtonShapes)`

### Reduce Transparency
- When **Reduce Transparency** is enabled, blurs, vibrancy, and translucent surfaces must become fully opaque.
- System materials (`UIBlurEffect`, SwiftUI `.ultraThinMaterial`, etc.) adapt automatically.
- For custom translucent surfaces: check the flag and substitute a solid background using the dominant or brand color.
- Check: `UIAccessibility.isReduceTransparencyEnabled` / `@Environment(\.accessibilityReduceTransparency)`
- **CRITICAL with Liquid Glass** — any Liquid Glass surface MUST degrade gracefully to an opaque fallback when Reduce Transparency is on.

```swift
// SwiftUI example
@Environment(\.accessibilityReduceTransparency) var reduceTransparency

var body: some View {
    Color(reduceTransparency ? .systemBackground : .clear)
        .background(.ultraThinMaterial)
}
```

### Differentiate Without Color
- When **Differentiate Without Color** is enabled, do NOT rely on color alone to distinguish states or convey information.
- Add supplemental shapes, icons, patterns, or text labels so every state is distinguishable without perceiving hue.
- Check: `UIAccessibility.shouldDifferentiateWithoutColor` / `@Environment(\.accessibilityDifferentiateWithoutColor)`

### Auto-Play Video Previews
- When **Auto-Play Video Previews** is OFF, do NOT autoplay any video content.
- This setting is separate from Reduce Motion; both must be checked independently.
- Provide a static thumbnail image with a visible play button as the fallback state.
- Check: `UIAccessibility.isVideoAutoplayEnabled` / `@Environment(\.accessibilityPlayAnimatedImages)`

---

## 8.11 Accessibility Testing Checklist

Before every release, verify:

- [ ] All elements have VoiceOver labels
- [ ] VoiceOver navigation order is logical
- [ ] All images have descriptions (or marked decorative)
- [ ] Dynamic Type works at all sizes (including AX5)
- [ ] Bold Text setting is respected
- [ ] Color contrast meets WCAG AA (4.5:1 for text)
- [ ] No information conveyed by color alone
- [ ] Reduce Motion is respected (no forced animations)
- [ ] Switch Control can reach all features
- [ ] Keyboard navigation works (iPadOS/macOS)
- [ ] All audio has visual alternatives
- [ ] Error messages are clear and accessible
- [ ] Touch targets are >= 44x44 points
- [ ] Custom views have correct accessibility traits
- [ ] State changes are announced to assistive technologies
- [ ] Large Content Viewer works for all fixed-size interactive elements
- [ ] Button Shapes enabled — custom buttons display correctly
- [ ] Reduce Transparency enabled — all backgrounds opaque and legible
- [ ] Differentiate Without Color enabled — all states distinguishable without color
- [ ] Auto-Play Video Previews OFF — videos show static thumbnail
- [ ] AssistiveTouch can reach all features
- [ ] Guided Access does not break core flows
- [ ] Voice Control labels match visible text on all tappable elements
