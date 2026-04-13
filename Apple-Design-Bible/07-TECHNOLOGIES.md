# Chapter 07: Technologies and Integrations

> **NO DEVIATION FROM THESE TECHNOLOGY GUIDELINES SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/technologies

When integrating Apple technologies, you MUST follow the specific design guidelines for each technology. Using Apple branding, icons, or features incorrectly can result in App Store rejection.

---

## 7.1 Apple Pay

**Reference:** https://developer.apple.com/design/human-interface-guidelines/apple-pay

### Requirements
1. Use official Apple Pay buttons and marks (never create your own)
2. Apple Pay should be the FIRST payment option presented
3. Support Apple Pay on web browsers and Apple Vision Pro
4. Show the Apple Pay button in black or white (system provided)
5. Don't alter the Apple Pay button shape, color, or text
6. Display payment summary before confirmation
7. Show clear pricing and itemization
8. Third-party Buy Now Pay Later integrations may appear in the payment sheet via supported payment providers (Apple Pay Later was discontinued April 2024)

### Button Styles
| Style | Use Case |
|-------|----------|
| Buy with Apple Pay | Purchase flow |
| Pay with Apple Pay | Payment flow |
| Check out with Apple Pay | Checkout flow |
| Donate with Apple Pay | Charitable donations |
| Set Up Apple Pay | Initial setup |
| Add Money with Apple Pay | Wallet funding |

---

## 7.2 Wallet

**Reference:** https://developer.apple.com/design/human-interface-guidelines/wallet

### Pass Types
| Type | Design Notes |
|------|-------------|
| Boarding Pass | Show relevant gate/time info |
| Coupon | Show discount/offer clearly |
| Event Ticket | Support poster style for rich events |
| Generic Pass | For loyalty cards, memberships |
| Store Card | Show balance if applicable |

### Wallet Rules
1. Use "Add to Apple Wallet" button (official artwork only)
2. Show pass preview before adding
3. Update pass information via push notifications
4. Support pass image dimensions per specifications
5. Help people add orders to Wallet
6. Follow specific color and typography guidelines for each pass type

---

## 7.3 Widgets

**Reference:** https://developer.apple.com/design/human-interface-guidelines/widgets

### Widget Families
| Family | Size | Platform |
|--------|------|----------|
| Small | Square | iOS, iPadOS, macOS |
| Medium | Wide rectangle | iOS, iPadOS, macOS |
| Large | Tall rectangle | iOS, iPadOS, macOS |
| Extra Large | Full width | iPadOS, macOS |
| Accessory Circular | Circle | watchOS, iOS Lock Screen |
| Accessory Rectangular | Rectangle | watchOS, iOS Lock Screen |
| Accessory Inline | Text line | watchOS, iOS Lock Screen |

### Widget Rules
1. Show relevant, glanceable information
2. Support tap to deep-link into your app
3. Update content at appropriate intervals (timeline-based)
4. Support both light and dark appearances
5. **iOS 18+/26+:** Support accented widgets (tinted appearance)
6. Don't recreate your app's UI in a widget - show curated info
7. Use consistent margins and padding
8. Design for Smart Stack on watchOS
9. Support widget intents for user customization
10. Support CarPlay widgets (iOS 26+)

---

## 7.4 Live Activities

**Reference:** https://developer.apple.com/design/human-interface-guidelines/live-activities

### Display Locations
| Location | Layout Constraints |
|----------|-------------------|
| Lock Screen | Banner-style, limited height |
| Dynamic Island (compact) | Minimal info, icon-sized |
| Dynamic Island (expanded) | Two-column layout |
| Dynamic Island (minimal) | Single glyph/number |
| StandBy | Full-screen optimized |
| watchOS | Wrist-optimized layout |
| macOS | Notification-style (iOS 26+) |
| CarPlay | Dashboard-style (iOS 26+) |

### Live Activity Rules
1. Show real-time, time-sensitive information only
2. Update frequently during the activity
3. End the activity when the event concludes
4. Support all Dynamic Island presentation sizes
5. Design for both expanded and compact states
6. Keep information hierarchy clear at all sizes
7. Use alerts sparingly for critical updates
8. Support all platform variations

---

## 7.5 App Shortcuts and Siri

**Reference:** https://developer.apple.com/design/human-interface-guidelines/app-shortcuts

### App Shortcuts Rules
1. Define natural-language phrases for key actions
2. Provide clear, concise Siri responses
3. Show visual results via Siri snippets when appropriate
4. Support App Intents framework
5. Design for system experiences (Spotlight, Shortcuts app)
6. Keep invocation phrases short and memorable
7. Support parameterized shortcuts for flexibility

---

## 7.6 App Clips

**Reference:** https://developer.apple.com/design/human-interface-guidelines/app-clips

### App Clip Requirements
1. Must be under 15MB (50MB with on-demand resources)
2. Focus on a single, immediate task
3. Launch instantly (no onboarding screens)
4. Don't require sign-in for core functionality
5. Promote downloading the full app
6. Design the App Clip card (what users see before launch)
7. Support demo App Clips for testing/preview
8. Support NFC, QR codes, App Clip Codes, and links

---

## 7.7 SharePlay

**Reference:** https://developer.apple.com/design/human-interface-guidelines/shareplay

### SharePlay Design
1. Make shared activity prominent during FaceTime/Messages
2. Support playback synchronization for media
3. Support shared interaction for collaborative features
4. Handle participants joining/leaving gracefully
5. In visionOS: Design for spatial sharing experiences
6. Show participant presence clearly

---

## 7.8 Game Center

**Reference:** https://developer.apple.com/design/human-interface-guidelines/game-center

### Game Center Integration
1. Use the Game Center access point (system-provided button)
2. Display leaderboards, achievements, and challenges
3. Support multiplayer matchmaking
4. Support the Apple Games app and Game Overlay (iOS 26+)
5. Use system achievement and leaderboard UI
6. Design activity preview images per specifications
7. Support new challenges and multiplayer activities
8. In visionOS: Use access point and dashboard

---

## 7.9 Maps

**Reference:** https://developer.apple.com/design/human-interface-guidelines/maps

### Maps Integration
1. Use MapKit for embedded maps
2. Support standard map interactions (pan, zoom, rotate)
3. Use system-provided annotations and callouts
4. Support place cards for location details
5. Don't cover map controls with your own UI
6. Support multiple map types (standard, satellite, hybrid)

---

## 7.10 HealthKit

**Reference:** https://developer.apple.com/design/human-interface-guidelines/healthkit

### Health Data Rules
1. Use the official Apple Health icon when referencing Health
2. Request only the health data types you actually need
3. Clearly explain why you need each data type
4. Handle denied permissions gracefully
5. Display health data accurately and responsibly
6. Follow Activity ring color conventions exactly

---

## 7.11 iCloud

**Reference:** https://developer.apple.com/design/human-interface-guidelines/icloud

### iCloud Design
1. Sync data seamlessly without user intervention
2. Handle conflicts gracefully
3. Don't expose iCloud implementation details to users
4. Support offline mode with sync-when-available
5. Synchronize game data through iCloud for cross-device progress

---

## 7.12 Sign in with Apple

**Reference:** https://developer.apple.com/design/human-interface-guidelines/sign-in-with-apple

### Requirements
1. Use official Sign in with Apple buttons (never custom)
2. Place Sign in with Apple as the first sign-in option
3. Match button style to your UI (black, white, or outline)
4. Don't modify button text, shape, or logo
5. Support Hide My Email feature
6. Handle relay email addresses properly

---

## 7.13 In-App Purchase

**Reference:** https://developer.apple.com/design/human-interface-guidelines/in-app-purchase

### IAP Design
1. Clearly describe what users are purchasing
2. Show pricing prominently
3. Support offer codes and promotional offers
4. Design a clear subscription management experience
5. Show restore purchases option
6. Handle failed purchases gracefully
7. Use StoreKit views for standard purchase UI

---

## 7.14 Tap to Pay on iPhone

**Reference:** https://developer.apple.com/design/human-interface-guidelines/tap-to-pay-on-iphone

### Requirements
1. Guide merchants through setup process
2. Educate merchants on how to accept payments
3. Use official Tap to Pay branding
4. Handle payment status clearly (success, failure, processing)

---

## 7.15 Machine Learning / AI

**Reference:** https://developer.apple.com/design/human-interface-guidelines/machine-learning

### ML Integration Design
1. Be transparent about what ML is doing
2. Provide manual corrections for ML predictions
3. Don't over-promise ML capabilities
4. Handle uncertainty gracefully
5. Let users understand and control ML features
6. Calibrate confidence thresholds appropriately

---

## 7.16 Generative AI (NEW - iOS 26+)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/generative-ai

### Generative AI Design Guidelines
1. Be transparent when content is AI-generated
2. Provide clear attribution and provenance
3. Give users control over AI features
4. Handle errors and limitations honestly
5. Respect user privacy in AI interactions
6. Design for responsible AI use
7. Don't present AI output as authoritative without verification

---

## 7.17 Additional Technologies

| Technology | Key Guideline | Reference |
|-----------|---------------|-----------|
| AirPlay | Use the system AirPlay route picker (AVRoutePickerView); never build a custom route picker. Mirror and stream states must be visually distinguishable. Support AirPlay 2 for multi-room audio where relevant. | /design/human-interface-guidelines/airplay |
| ARKit | Guide the user through camera/LiDAR session setup with clear permission prompts. Show a coaching overlay (ARCoachingOverlayView) while tracking initializes. Communicate tracking quality changes (e.g., limited, not available) with non-intrusive UI. Design for both portrait and landscape AR orientations. | /design/human-interface-guidelines/augmented-reality |
| Camera Control | Design for the capacitive Camera Control button on iPhone 16+. Support single-press, double-press, and swipe gestures on the Camera Control. Provide discoverable affordances — do not rely solely on Camera Control as the only input path. | /design/human-interface-guidelines/camera-control |
| HomeKit | Design accessory setup flows using the system HMAccessorySetupManager. Show accessories grouped by room. Support scenes and automations with clear naming. Display accessory state (on/off, temperature, lock status) at a glance. Support Matter protocol accessories alongside HomeKit. | /design/human-interface-guidelines/homekit |
| ID Verifier | Handle identity verification securely | /design/human-interface-guidelines/id-verifier |
| NFC | Present the system NFC scanning sheet using Core NFC. Provide clear on-screen instructions before initiating a scan. Handle tag-not-found and read errors gracefully with user-friendly messages. Support background tag reading where appropriate. | /design/human-interface-guidelines/nfc |
| Photo Editing | Implement PHContentEditingController for system photo extension integration. Follow the cancel/apply pattern for all edits. Ensure all edits are non-destructive (preserve original). Show a live preview of edits before applying. Support both photos and videos where applicable. | /design/human-interface-guidelines/photo-editing |
| ResearchKit | Follow research study UI patterns | /design/human-interface-guidelines/researchkit |
| Playing Audio | Respect silent mode, use audio sessions | /design/human-interface-guidelines/playing-audio |
| Playing Video | Use system player controls | /design/human-interface-guidelines/playing-video |
| Playing Haptics | Match haptic patterns to actions | /design/human-interface-guidelines/playing-haptics |

---

## 7.18 Always On (watchOS)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/always-on

### Always On Design Requirements
1. Design a time-relevant dimmed UI specifically for the always-on state — do not simply dim the active UI
2. Reduce luminance significantly while keeping key information legible at a glance
3. Avoid animations in always-on state; animations consume battery and are suppressed by the system
4. Complications must display fresh, up-to-date data in always-on mode
5. Hide sensitive information (health metrics, messages, financial data) in always-on state
6. Update the always-on display at most once per minute to preserve battery life
7. Use a reduced color palette in always-on state — prefer black backgrounds with minimal bright elements
8. Design both the active and always-on states as a cohesive pair, not as afterthoughts

---

## 7.19 CarPlay

**Reference:** https://developer.apple.com/design/human-interface-guidelines/carplay

### CarPlay Design Requirements
1. Use ONLY Apple-provided CarPlay templates — custom full-screen UI is not permitted
2. Supported templates: List, Grid, Now Playing, Map, Information, Point of Interest, Search, Alert, Action Sheet, Tab Bar, Contact
3. Navigation and audio apps have extended template access beyond the standard set
4. Follow driver distraction guidelines strictly: minimize text entry, avoid scrolling lists while the vehicle is in motion
5. Support CarPlay dashboard widgets (iOS 26+)
6. Eligible app categories: Audio, Messaging, Navigation, EV Charging, Fueling, Parking, Quick Food Ordering, Driving Tasks
7. Next-gen CarPlay requires automaker integration and a separate entitlement from Apple — do not assume availability
8. Keep all interactions brief and completable with minimal glances away from the road

---

## 7.20 Complications (watchOS)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/complications

### Complications Design Requirements
1. Support all complication families appropriate to your data: Circular Small, Modular Small, Modular Large, Utilitarian Small, Utilitarian Small Flat, Utilitarian Large, Graphic Corner, Graphic Bezel, Graphic Circular, Graphic Rectangular, Graphic Extra Large
2. Provide timeline data so the system can display accurate past and future states without launching your app
3. In privacy mode (wrist-down, passcode locked): show a generic placeholder — never expose personal or sensitive data
4. Tapping a complication must deep-link directly into the relevant context inside your app, not just the app's root
5. Use system complication templates; do not attempt to replicate system styles manually
6. Build complications with WidgetKit (iOS 16+ / watchOS 9+) — ClockKit is deprecated and must not be used in new projects
7. Provide a placeholder image and description that accurately represent your complication's content
8. Keep complication content glanceable — a single value, icon, or short string is preferable to dense data

---

## 7.21 Game Controls

**Reference:** https://developer.apple.com/design/human-interface-guidelines/game-controls

### Game Controls Design Requirements
1. Support MFi game controllers, touch controls, AND keyboard/mouse simultaneously — players switch between input methods without relaunching
2. Use the GCController framework for all controller input; do not poll raw HID events
3. Display the correct button glyphs for the connected controller type: Xbox (A/B/X/Y), PlayStation (Cross/Circle/Square/Triangle), or generic glyphs when no controller is connected
4. On-screen touch controls must not overlap critical game content, HUD elements, or the home indicator area
5. Support controller haptics via GCDeviceHaptics for immersive feedback
6. Design touch controls with large tap targets (minimum 44×44 pt) placed in thumb-reachable zones near screen edges
7. Gracefully handle controller connection and disconnection mid-session — pause the game or show a reconnect prompt
8. Respect the system game controller glyphs provided by GCController.buttonMenu and related APIs rather than hard-coding artwork
