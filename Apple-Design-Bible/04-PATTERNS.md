# Chapter 04: Patterns and Navigation

> **NO DEVIATION FROM THESE PATTERNS SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/patterns

---

## 4.1 Navigation

### Hierarchical Navigation
- Most common pattern for content-rich apps
- Push new screens onto a stack
- Always provide a back button
- Back button label should show the previous screen's title
- Support swipe-from-left-edge to go back (iOS)
- Never remove or hide the back button

### Flat Navigation (Tabs)
- For apps with distinct, parallel content areas
- Each tab maintains its own navigation state
- Tab bar persists across all primary screens
- Maximum 5 tabs visible; use "More" for additional
- Tab order should reflect usage frequency

### Modal Navigation
- For self-contained tasks requiring focus
- Present as sheets (preferred) or full-screen
- Always provide a clear dismiss mechanism (Done, Cancel, X)
- Don't nest modals more than one level deep

### Programmatic Navigation
- Deep links should bring users directly to content
- Support state restoration - return to where the user left off
- Handle universal links and URL schemes
- Preserve navigation state across app launches

---

## 4.2 Searching

**Reference:** https://developer.apple.com/design/human-interface-guidelines/searching

### Search Placement
- **iOS 26+:** Search field can live in the tab bar for global availability
- Pull down to reveal search in list views
- Place search prominently for search-primary apps
- Support search suggestions and recent searches

### Search Best Practices
1. Begin searching immediately as the user types
2. Show results in real-time (no submit button needed for filtering)
3. Provide search suggestions based on popular/recent queries
4. Support search tokens for structured filtering
5. Show a clear button (X) in the search field
6. Preserve search context when navigating results
7. Show "No Results" with helpful suggestions
8. Support scoped search (search within a category)

---

## 4.3 Onboarding

**Reference:** https://developer.apple.com/design/human-interface-guidelines/onboarding

### Onboarding Approaches
1. **In-context education** (PREFERRED) - Teach features as users encounter them
2. **Brief introductory screens** - Maximum 3 screens for core value proposition
3. **Interactive walkthrough** - Guided first-use experience

### Onboarding Rules
1. **Get users into the app quickly** - Don't block with long tutorials
2. **Never gate the app behind account creation** (unless the app requires it)
3. **Don't repeat onboarding** on every launch
4. **Show, don't tell** - Demonstrate features visually
5. **Allow skipping** - Experienced users shouldn't be forced through onboarding
6. **Use the launch screen properly** - It should match your first screen, not be a branding splash

### Splash Screens vs. Launch Screens
- **Launch Screen:** A static placeholder that mirrors your app's initial UI (REQUIRED)
- **Splash Screen:** A branded intro animation (OPTIONAL, should be brief if used)
- Launch screens should not be used for branding, messaging, or loading indicators
- Games may display a splash screen before gameplay

---

## 4.4 Loading

**Reference:** https://developer.apple.com/design/human-interface-guidelines/loading

### Loading Principles
1. **Make loading feel fast** - Show content progressively
2. **Show progress** when duration is known
3. **Show activity** when duration is unknown
4. **Pre-load content** when possible (anticipate user actions)
5. **Use placeholder content** (skeleton screens) while loading
6. **Never show empty screens** while content loads
7. **Download large assets in the background** - Don't block the UI
8. **Cache aggressively** to avoid repeated loading

### Loading Patterns
| Duration | Pattern |
|----------|---------|
| < 1 second | No indicator needed |
| 1-3 seconds | Activity indicator (spinner) |
| 3-10 seconds | Progress bar with context |
| > 10 seconds | Progress bar + description + cancel option |

---

## 4.5 Modality

**Reference:** https://developer.apple.com/design/human-interface-guidelines/modality

### When to Use Modals
- Getting critical information the app can't proceed without
- Self-contained tasks (compose email, create new item)
- Important decisions that require focused attention
- Alerts and confirmations

### When NOT to Use Modals
- Navigation between content areas
- Settings or preferences (unless critical)
- Information that can be presented inline
- Frequent operations (modal fatigue)

### Modal Presentation Rules
1. Keep modal tasks focused and completable quickly
2. Always provide Done/Cancel/Close actions
3. Warn before discarding unsaved changes
4. Don't nest modals (one level max)
5. Use sheets for most modals; alerts for critical decisions
6. In iOS 26+: Prefer popovers over modals for secondary content

---

## 4.6 Entering Data

**Reference:** https://developer.apple.com/design/human-interface-guidelines/entering-data

### Data Entry Best Practices
1. **Minimize required input** - Ask only for what's necessary
2. **Use the right keyboard type** for each field (email, URL, phone, number)
3. **Pre-fill when possible** - Use defaults, system data, previous entries
4. **Validate in real-time** - Show errors immediately, not on submit
5. **Support paste** for all text fields
6. **Use pickers** instead of free-text for constrained values
7. **Group related fields** visually
8. **Support autofill** for common data (name, email, address, credit card)
9. **Mark optional fields** (not required fields - assume most are required)
10. **Provide inline error messages** below the field, in red

---

## 4.7 Settings

**Reference:** https://developer.apple.com/design/human-interface-guidelines/settings

### Settings Guidelines
1. **Minimize settings** - Good defaults reduce the need for configuration
2. **Put settings in your app** - Don't rely solely on the Settings app
3. **Use Settings app only** for rarely-changed preferences
4. **Group settings logically** with sections and headers
5. **Provide descriptive labels** and explanatory footers
6. **Use appropriate controls** (toggles for on/off, pickers for selections)
7. **Show current values** for each setting
8. **Apply changes immediately** - No "Save" button needed for settings
9. **Sync settings via iCloud** when appropriate

---

## 4.8 Launching

**Reference:** https://developer.apple.com/design/human-interface-guidelines/launching

### Launch Experience
1. **Launch screen must match first screen** of your app
2. **Launch quickly** - Minimize initialization time
3. **Restore previous state** - Return to where the user left off
4. **Don't show terms/agreements on first launch** unless legally required
5. **Handle deep links immediately** - Navigate to correct content

---

## 4.9 Collaboration and Sharing

**Reference:** https://developer.apple.com/design/human-interface-guidelines/collaboration-and-sharing

### Sharing
- Use the system share sheet (UIActivityViewController)
- Place the share button in a consistent, discoverable location
- Use the standard share icon (square.and.arrow.up)
- Support appropriate share targets (Messages, Mail, AirDrop, etc.)

### Collaboration
- Show collaboration status clearly (who's viewing/editing)
- Use system collaboration UI when possible
- Indicate real-time presence of other collaborators
- Handle conflicts gracefully
- Place collaboration button/permissions prominently

---

## 4.10 File Management

**Reference:** https://developer.apple.com/design/human-interface-guidelines/file-management

### File Management Rules
1. Use the system document picker for file access
2. Support the Files app integration
3. Use document launcher in iOS/iPadOS for document-based apps
4. Support drag and drop for file operations
5. Provide clear file naming and organization
6. Auto-save frequently
7. Support iCloud document syncing

---

## 4.11 Notifications

**Reference:** https://developer.apple.com/design/human-interface-guidelines/notifications

### Notification Rules
1. **Only send valuable, timely notifications**
2. **Don't use notifications for marketing** or engagement hacking
3. **Support notification grouping** for multiple related notifications
4. **Provide notification actions** for quick responses
5. **Support rich notifications** with images and custom UI
6. **Request permission at a contextually appropriate moment** - Not on first launch
7. **Handle notification settings gracefully** - Work well even if notifications are denied
8. **Support focus modes** - Allow users to filter notification priority

---

## 4.12 Ratings and Reviews

**Reference:** https://developer.apple.com/design/human-interface-guidelines/ratings-and-reviews

### Rules
1. Use SKStoreReviewController (system prompt)
2. **Maximum 3 prompts per year** (system enforced)
3. Ask at a positive moment (after successful task completion)
4. Don't ask on first launch or during onboarding
5. Don't create custom rating prompts that mimic the system dialog
6. Don't incentivize ratings

---

## 4.13 Offering Help

**Reference:** https://developer.apple.com/design/human-interface-guidelines/offering-help

### Help Best Practices
1. Design the app to be self-explanatory first
2. Use TipKit for contextual tips and feature discovery
3. Provide tooltips for complex controls (visionOS, macOS)
4. Include a dedicated help section for complex apps
5. Link to documentation or support resources
6. Use in-context help bubbles, not separate help screens

---

## 4.14 Going Full Screen

**Reference:** https://developer.apple.com/design/human-interface-guidelines/going-full-screen

### Full-Screen Guidelines
1. Hide toolbars and navigation controls for immersive content
2. Provide easy access to exit full screen (tap to reveal controls)
3. Defer Home Screen indicator gestures in full-screen iOS/iPadOS games
4. Support full-screen mode on macOS
5. Respect Safe Areas even in full-screen mode (critical on iPhone)

---

## 4.15 Accessing Private Data

- Always use system permission prompts; never build custom
- Request permissions only when the feature is used (not on launch)
- Provide clear NSUsageDescription purpose strings explaining WHY
- Gracefully degrade if permission denied
- Support limited access (Photos: selected vs full library)
- Location: request "When In Use" before "Always"
- Never re-request denied permissions without user-initiated action

---

## 4.16 Drag and Drop

- Support on all platforms (required on iPadOS)
- Visual feedback during drag: lift animation, drop targets highlight
- Support multi-item drags
- Accept drops from other apps via NSItemProvider
- On iPhone: within same app; on iPad: cross-app
- Show badge count when dragging multiple items
- Support spring-loading: hovering over folder/tab opens it

---

## 4.17 Managing Accounts

- Support Sign in with Apple whenever any third-party login is offered (App Store requirement)
- Never force account creation for core functionality
- Support passkeys (iOS 16+/macOS 13+)
- Provide password autofill via associated domains
- Allow account deletion from within the app (App Store requirement since June 2022)
- iCloud Keychain integration

---

## 4.18 Multitasking (iPadOS)

- Support Slide Over, Split View, Stage Manager
- Use adaptive layouts; never hardcode portrait-only
- Respect assigned window size
- Support multiple windows (UISceneDelegate / SwiftUI WindowGroup)
- Persist state per scene independently
- Test at all sizes: 1/3, 1/2, 2/3, full

---

## 4.19 Playing Audio

- Set correct AVAudioSession category before playback
- Background audio: .playback category + background mode entitlement
- Respond to interruptions (phone calls, Siri): pause and resume
- Respond to route changes (headphone unplug): pause automatically
- Register for remote commands (MPRemoteCommandCenter)
- Provide Now Playing metadata
- Support AirPlay 2

---

## 4.20 Playing Haptics

- Use UIFeedbackGenerator subclasses for standard patterns (impact, selection, notification)
- Core Haptics (CHHapticEngine) for custom patterns
- Check device capability before triggering
- Use sparingly — reinforce meaningful actions only
- Match haptic intensity to visual feedback
- Notification haptic: success, warning, error variants

---

## 4.21 Playing Video

- Use AVPlayerViewController for system-standard playback UI
- Support Picture in Picture on iPhone 14+, iPad, macOS
- Support AirPlay for video
- Provide closed captions/subtitles
- Handle audio session for video (category: .playback)
- Inline video in feeds: mute by default, tap-to-unmute

---

## 4.22 Undo and Redo

- Support NSUndoManager
- iOS: three-finger swipe left = Undo, right = Redo
- iOS: shake-to-undo still supported
- macOS: Cmd+Z / Cmd+Shift+Z in Edit menu (required)
- Undo labels should be descriptive: "Undo Delete" not just "Undo"

---

## 4.23 Charting Data

- Use Swift Charts for native, accessible, animated charts
- Always provide text alternative or accessible summary
- Use system colors for chart series (color-blind safe)
- Support interactive charts: selection, scroll, zoom
- Label axes clearly
- Support Dynamic Type in chart labels

---

## 4.24 Workouts (watchOS)

- Use HealthKit and Workout APIs
- Display active workout metrics (heart rate, elapsed time, pace)
- Support pause/resume via Digital Crown or side button
- Always-On display support for workouts
- End workout with summary screen
- Support workout route recording via Core Location
