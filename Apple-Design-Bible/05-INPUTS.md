# Chapter 05: Inputs and Interaction

> **NO DEVIATION FROM THESE INPUT GUIDELINES SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/inputs

---

## 5.1 Gestures

**Reference:** https://developer.apple.com/design/human-interface-guidelines/gestures

### Standard Gestures (NEVER Override These)

| Gesture | System Action | Platform |
|---------|--------------|----------|
| Tap | Activate control | iOS, iPadOS, watchOS, visionOS |
| Double Tap | Zoom in/out, select | iOS, iPadOS |
| Two-Finger Tap | Undo/Redo in text | iOS, iPadOS |
| Long Press | Context menu | iOS, iPadOS, watchOS |
| Swipe from Left Edge | Go back | iOS, iPadOS |
| Swipe from Right Edge | (Reserved by system) | iOS, iPadOS |
| Swipe from Top Edge | Notification Center | iOS, iPadOS |
| Swipe from Bottom Edge | Home / App Switcher | iOS, iPadOS |
| Pinch | Zoom in/out | iOS, iPadOS |
| Rotate | Rotate content | iOS, iPadOS |
| Pan / Drag | Scroll, move objects | iOS, iPadOS |
| Swipe | Quick actions (e.g., delete in list) | iOS, iPadOS, watchOS |
| Three-Finger Pinch | Copy | iOS, iPadOS |
| Three-Finger Spread | Paste | iOS, iPadOS |
| Three-Finger Swipe Left | Undo | iPadOS |
| Three-Finger Swipe Right | Redo | iPadOS |
| Shake | Undo | iOS |
| Double Tap (index+thumb pinch twice) | System action shortcut (watchOS 10+) | watchOS |
| Side Button double-press | Apple Pay | watchOS |
| Digital Crown Rotation | Scroll / Adjust | watchOS, visionOS |
| Look + Pinch | Select / Activate | visionOS |
| Look + Pinch Hold | Context menu | visionOS |
| Two-Hand Pinch + Move | Resize window | visionOS |
| Palm face-up | Control Center (RESERVED — do not override) | visionOS |

### Gesture Rules
1. **NEVER override system gestures** (edge swipes, Home indicator)
2. **Don't require complex gestures** for primary actions
3. **Provide visual feedback** during gesture recognition
4. **Support cancellation** - Allow users to abort gestures
5. **Use standard gesture recognizers** - Don't create custom ones for standard actions
6. **Gestures should be discoverable** - Don't rely solely on gestures for important actions
7. **Respond to gestures immediately** - No perceptible delay
8. **In visionOS:** Work with system overlays; don't conflict with spatial gestures

### watchOS Double Tap
- System gesture for confirming actions
- Support in notifications for response actions
- Don't conflict with this gesture in your app

---

## 5.2 Touch

### Touch Target Requirements
- **Minimum: 44 x 44 points** - This is absolute, non-negotiable
- Interactive elements must have sufficient spacing (minimum 8pt between targets)
- Increase touch targets for frequently used actions
- Corners and edges are harder to tap - keep primary actions away from them

### Touch Feedback
- Highlight state on touch-down (immediate visual feedback)
- Cancel highlight if finger moves off target
- Trigger action on touch-up (not touch-down)

---

## 5.3 Keyboards (Hardware)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/keyboards

### Keyboard Support Rules
1. **Support all standard keyboard shortcuts** on iPad and Mac
2. Provide a keyboard shortcut reference (hold Command key to show)
3. **Command+Z** for Undo (never override)
4. **Command+Shift+Z** for Redo
5. **Command+C/X/V** for Copy/Cut/Paste
6. **Command+A** for Select All
7. **Tab** for field navigation in forms
8. **Return/Enter** for primary action
9. **Escape** for cancel/dismiss
10. Support arrow key navigation for lists and grids
11. **For games:** Define key bindings on the Game Controls page, not here

### Reserved macOS Shortcuts (MUST NOT be overridden)
- **Cmd+W** — Close window/tab
- **Cmd+Q** — Quit application
- **Cmd+N** — New document/window
- **Cmd+S** — Save
- **Cmd+P** — Print
- **Cmd+F** — Find
- **Cmd+M** — Minimize window
- **Cmd+H** — Hide application
- **Cmd+Tab** — App switcher (system-level, cannot be intercepted)

### Custom Keyboard Shortcuts
- Follow system conventions for modifier key order: Control > Option > Shift > Command
- Use keyboard shortcut discoverability (iPad: hold Command key)
- Don't assign shortcuts that conflict with system shortcuts

---

## 5.4 Virtual Keyboards

**Reference:** https://developer.apple.com/design/human-interface-guidelines/virtual-keyboards

### Keyboard Type Selection (CRITICAL)
| Content Type | Keyboard Type |
|-------------|--------------|
| General text | `.default` |
| Email address | `.emailAddress` |
| URL | `.URL` |
| Phone number | `.phonePad` |
| Number | `.numberPad` |
| Decimal number | `.decimalPad` |
| Search | `.webSearch` |
| Twitter handle | `.twitter` |
| Password | `.default` with secure text entry |

### Virtual Keyboard Rules
1. **Always use the correct keyboard type** for the input context
2. **Handle keyboard appearance/dismissal** gracefully (scroll content above keyboard)
3. **Support keyboard dismiss** via scroll or tap outside
4. **Support input accessory views** for toolbars above keyboard
5. **Don't cover important content** when the keyboard appears
6. **Support hardware keyboard** seamlessly (hide virtual keyboard)
7. **watchOS:** Virtual keyboard is available; support Scribble
8. **iOS 26+:** Support displaying custom controls above the keyboard

---

## 5.5 Apple Pencil

**Reference:** https://developer.apple.com/design/human-interface-guidelines/apple-pencil-and-scribble

### Apple Pencil Support
1. **Support Scribble** - Handwriting-to-text in any text field
2. **Differentiate touch and pencil input** when appropriate
3. **Support pressure sensitivity** for drawing/markup apps
4. **Support tilt** for shading effects
5. **Apple Pencil Pro:** Support squeeze gesture for tool switching
6. **Apple Pencil Pro:** Support barrel roll for brush angle
7. **Support haptics** on Apple Pencil Pro for feedback
8. **Don't require Apple Pencil** - It should enhance, not gate features

### Pencil Interactions
| Interaction | Action |
|------------|--------|
| Draw | Create marks/strokes |
| Tap (double) | Switch tools (customizable) |
| Squeeze (Pro) | Show tool palette |
| Barrel Roll (Pro) | Rotate brush angle |
| Hover | Preview position before drawing |
| Scribble | Handwriting to text |

---

## 5.6 Digital Crown

**Reference:** https://developer.apple.com/design/human-interface-guidelines/digital-crown

### Platforms
- **watchOS:** Primary input for scrolling and value adjustment
- **visionOS:** Available on Apple Vision Pro, but apps don't receive direct Crown data

### Digital Crown Rules
1. Use for scrolling through content (primary use)
2. Use for adjusting values (volume, timer, etc.)
3. Provide haptic feedback at notable positions
4. Support both clockwise and counter-clockwise rotation
5. Don't override the system's use of Crown press (home action)

---

## 5.7 Game Controllers

**Reference:** https://developer.apple.com/design/human-interface-guidelines/game-controls

### Controller Support Rules
1. **Don't require a controller** - Touch must work as primary input
2. Map controls to standard MFi controller layout
3. Support remapping of controls
4. Show appropriate button glyphs based on connected controller
5. Support adaptive triggers and haptics on DualSense
6. Provide on-screen touch controls as fallback
7. **Touch control best practices:** Large targets, thumb-reachable positions
8. **visionOS:** Support spatial game controller input

### Standard Game Controller Mapping for UI
| Button | UI Action |
|--------|----------|
| A / X | Confirm / Select |
| B / Circle | Back / Cancel |
| Menu | Pause / Menu |
| D-Pad | Navigate |
| Left Stick | Navigate / Move |
| Right Stick | Camera / Look |
| Shoulder buttons | Tab switching |

---

## 5.8 Eyes (visionOS)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/eyes

### Eye Input in visionOS
- Eyes are the primary pointing mechanism in visionOS
- Users look at targets and pinch to select (indirect interaction)
- **Never track or record eye position** - Privacy critical
- Hover effects activate when user looks at interactive elements
- Support custom hover effects for enhanced visual feedback

### Eye Input Rules
1. Make interactive elements large enough to gaze-select
2. Provide clear hover/focus states
3. Don't rely on precise eye targeting for small elements
4. Respect the user's gaze privacy
5. Interactive targets should be at least 60pt for comfortable selection
6. Space interactive elements with sufficient gaps to avoid mis-selection

---

## 5.9 Focus and Selection

**Reference:** https://developer.apple.com/design/human-interface-guidelines/focus-and-selection

### Focus System (tvOS, macOS, iPadOS with keyboard)
1. Only one element has focus at a time
2. Focus moves predictably (directional navigation)
3. Focused element must be visually distinct
4. Support standard focus appearance
5. In tvOS: Focused items scale up and elevate
6. In visionOS: Focus is replaced by hover effects (distinct from tvOS focus)

---

## 5.10 Pointing Devices (Mouse/Trackpad)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/pointing-devices

### Pointer Support (iPadOS, macOS, visionOS)
1. Support pointer hover effects on interactive elements
2. Pointer should adapt shape based on context (arrow, hand, I-beam, etc.)
3. Support right-click for context menus
4. Support scroll wheel for scrollable content
5. Support trackpad gestures (two-finger scroll, pinch to zoom)
6. iPadOS: Pointer snaps to interactive elements for easy targeting

---

## 5.11 Nearby Interactions

**Reference:** https://developer.apple.com/design/human-interface-guidelines/nearby-interactions

### UWB (Ultra-Wideband) Interactions
- Spatial awareness between Apple devices
- Use for device-to-device features (AirDrop direction, FindMy)
- Provide directional feedback when guiding users to nearby items
- Respect privacy - always request permission
- Don't use as primary interaction method

---

## 5.12 Action Button (iPhone 15 Pro+, iPhone 16)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/action-button

- Custom-assignable physical button on iPhone 15 Pro and all iPhone 16 models
- Default is mute toggle; users can reassign
- Apps can register via AppIntent conformance
- Do not assume a specific action — respond to the configured intent
- Provide fallback for devices without the button

---

## 5.13 Camera Control (iPhone 16)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/camera-control

- Capacitive slide-and-click button on right edge of iPhone 16 series
- Supports tap, swipe, half-press, and full press
- Third-party apps can adopt LockedCameraCapture/CameraControlKit
- Only use in camera or capture contexts
- Do not intercept for unrelated app actions

---

## 5.14 Gyroscope and Accelerometer

**Reference:** https://developer.apple.com/design/human-interface-guidelines/motion

- Motion data via Core Motion framework
- Used for game tilt controls, AR world-anchoring, step counting, shake-to-undo
- ALWAYS provide alternative input method
- Respect Low Power Mode by reducing polling rate
- Request motion permission only when actively needed
- Do not use as required input for critical features

---

## 5.15 Remotes (Siri Remote / tvOS)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/remotes

- Primary tvOS input device
- Clickpad: directional navigation (swipe or click edges)
- Select button: confirm/activate (map to primary action, never destructive)
- Menu button: MUST always navigate back one level or return to top of app
- Play/Pause: transport controls
- TV/Home button: returns to Apple TV home (app cannot intercept)
- Support game controllers as alternative input

---

## 5.16 Spatial Interactions (visionOS)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/spatial-interactions

- Indirect interaction (default): look at target, pinch to activate from any distance
- Direct touch: reach out and touch virtual surfaces when within arm's reach
- Two-handed gestures: pinch both hands and move to resize windows; pinch and drag to reposition
- System-reserved gestures (NEVER override): look up + pinch = Home; palm face-up = Control Center
- Hover effects: use `.hoverEffect()` modifier; let system render highlight
- Do NOT implement custom hover that competes with system hover
- Ornaments: place supplementary controls outside window frame

---

## 5.17 Touch Bar (macOS - Legacy)

**Reference:** https://developer.apple.com/design/human-interface-guidelines/touch-bar

- Available on MacBook Pro models through 2021
- Display context-sensitive controls
- ALWAYS include Escape key equivalent
- Replicate Touch Bar actions in menus or keyboard shortcuts (never Touch Bar-exclusive)
- Use system-provided control types (buttons, sliders, segmented controls)
- Keep controls relevant to current context
- Do not place destructive actions in Touch Bar without confirmation
