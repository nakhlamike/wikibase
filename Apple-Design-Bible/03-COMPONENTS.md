# Chapter 03: Components

> **NO DEVIATION FROM THESE COMPONENT GUIDELINES SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/components

All apps MUST use system-provided components whenever possible. Custom components must mirror system component behavior exactly.

---

## 3.1 Content

### Image Views
- Display images, icons, and custom graphics
- Support aspect-fit, aspect-fill, and scale-to-fill modes
- **Always maintain aspect ratio** unless deliberately stretching for effect
- Provide accessibility descriptions for meaningful images
- Use decorative trait for purely visual images (VoiceOver will skip them)

### Lists and Tables
- Primary way to display structured, scrollable data
- Use standard cell styles: Basic, Subtitle, Right Detail, Left Detail
- Support swipe actions (leading and trailing)
- Support reordering with drag handles
- Use section headers and footers for grouping
- **Inset Grouped style** is the modern default for iOS
- Sidebar style for navigation lists on iPad/Mac
- Support self-sizing cells for Dynamic Type

### Scroll Views
- Enable vertical scrolling by default
- Show scroll indicators to communicate content extent
- Support pull-to-refresh where appropriate
- **Scroll-edge effects** (iOS 26+): Toolbars and navigation bars transition when content scrolls beneath them
- Support rubber-banding (elastic bounce) - never disable it
- In visionOS: Support Look to Scroll for hands-free scrolling
- Paginated scrolling for discrete content (e.g., onboarding pages)

### Text Views
- Multi-line text display and editing
- Support Dynamic Type and text styles
- Enable text selection and standard edit actions (cut, copy, paste)
- Support data detectors (links, phone numbers, addresses)
- Provide appropriate keyboard type for editing context

### Web Views
- Display web content within your app
- Use SFSafariViewController for full browsing experience
- Use WKWebView for embedded web content
- Never build a custom web browser without SFSafariViewController

### Collections
- Grid-based content display
- Support flexible column counts based on available width
- Use compositional layout for complex arrangements
- Support drag-and-drop for reordering
- Support section headers, footers, and supplementary views

---

## 3.2 Layout

### Split Views
- Two or three column layouts for wide screens
- **Primary use:** Navigation sidebar + content + detail
- Adapt to compact width by collapsing to single column
- iPadOS 26+: Support resizable split views
- Available on iOS (iPhone landscape), iPadOS, macOS, visionOS

### Tab Views
- Switch between discrete content sections
- Use for top-level navigation categories
- Combine with sidebar on iPad (iPadOS 18+)
- Maximum 5 tabs visible (use "More" tab for additional)
- See Tab Bars section below for visual guidelines

### Disclosure Groups
- Expandable/collapsible content sections
- Use chevron indicator for expand/collapse state
- Animate expansion and collapse smoothly
- Support nested disclosure groups sparingly

---

## 3.3 Menus and Actions

### Buttons
**Reference:** https://developer.apple.com/design/human-interface-guidelines/buttons

#### Button Styles (iOS 26+, Liquid Glass era)
| Style | Use Case | Appearance |
|-------|----------|-----------|
| Bordered Prominent | Primary action | Filled with tint color |
| Bordered | Secondary action | Subtle border/fill |
| Borderless | Tertiary action | Text only |
| Glass | On Liquid Glass surfaces | Adapts to glass material |
| Destructive | Delete/remove actions | Red text or background |

#### Button Rules
1. **Use verb labels** - "Save", "Delete", "Send" not "OK"
2. **Title Case** for button labels
3. **44x44 minimum touch target** regardless of visual size
4. **One primary action per screen** - Use Bordered Prominent
5. **Place primary action on the right** (in left-to-right languages)
6. **Destructive actions require confirmation** (alert or action sheet)
7. **Disabled buttons** should be visually dimmed but still visible
8. **Don't use buttons for navigation** - Use links or navigation components

### Context Menus
- Long-press (iOS) or right-click (macOS) to reveal
- Show preview of content when possible
- Group related actions with separators
- Include destructive actions at the bottom in red
- Hide unavailable menu items rather than disabling them
- Support keyboard shortcuts in menus (macOS)

### Edit Menus
- System-standard cut, copy, paste, select all
- Appear above selected content
- Extend with custom actions when appropriate
- Don't override standard edit menu items

### Menus (Pull-Down)
- Attach to buttons or navigation items
- Use for a list of actions related to the trigger
- Support submenu nesting (one level deep max)
- Include icons from SF Symbols for menu items
- In visionOS: Menus can use breakthrough effects
- Use separators to group related items
- In-game menus should follow game context while maintaining usability

### Pull-Down Buttons
- A button that reveals a menu of related actions when activated
- Distinct from Pop-Up Buttons: pull-down buttons trigger actions, pop-up buttons select a value
- Show a downward chevron indicator
- The button label does not change based on selection (unlike pop-up buttons)

### Pop-Up Buttons
- Display a menu of mutually exclusive options
- Show the currently selected option
- Use for selection, not for actions
- Replace with a Picker for more than ~12 options

### Toolbars
**Reference:** https://developer.apple.com/design/human-interface-guidelines/toolbars

- Contain actions relevant to current content
- Place at top of screen (iOS 26+: bottom toolbar is also standard)
- Use SF Symbols for toolbar items
- Group related items logically
- **Liquid Glass (iOS 26+):** Toolbars use glass material, transition with scroll-edge effects
- Navigation bar functionality is incorporated into toolbars in iOS 26+
- Adapt toolbar items for compact/regular width
- Support overflow menu for items that don't fit

---

## 3.4 Navigation

### Navigation Bars (Pre-iOS 26) / Toolbars (iOS 26+)
- In iOS 26+, navigation bar functionality merges into the toolbar system
- Always show a back button for navigation hierarchy
- Use large titles for top-level screens
- Collapse to standard title on scroll
- Place primary actions on the trailing (right) side
- Use the title area for the current context/location name

### Sidebars
- Primary navigation for iPad and Mac apps
- List app sections with icons and labels
- Support collapse/expand on iPad
- Can extend content beneath sidebar for visual depth
- Adapt to compact width by converting to tab bar or sheet

### Tab Bars
**Reference:** https://developer.apple.com/design/human-interface-guidelines/tab-bars

- Bottom of screen on iPhone
- Top of screen combined with sidebar on iPad (iPadOS 18+)
- Maximum 5 visible tabs
- Each tab has icon + label (never icon alone for primary tabs)
- Selected tab uses filled icon variant
- **Liquid Glass (iOS 26+):** Tab bar uses glass material, content scrolls beneath it
- Maintain tab state when switching between tabs
- Badge counts for notifications/updates
- Tab bar should be visible on all primary screens

### Token Fields
- Search fields that convert filter criteria into discrete visual tokens (chips)
- Each token represents one applied filter
- Used in Mail, Spotlight, document management

### Navigation Patterns
1. **Hierarchical (Push/Pop)** - Drill-down navigation with back button
2. **Flat (Tabs)** - Switch between peer content areas
3. **Content-Driven / Experience-Driven** - Full-screen, immersive (games, media)
4. **Modal** - Temporary focused tasks (see Sheets/Modality)

---

## 3.5 Presentation

### Alerts
- System modal dialogs for critical information
- Maximum 2 buttons (preferred) or 3 buttons
- Title + optional message + buttons
- Use descriptive button labels, not "Yes"/"No"
- Place default action button on the right
- Place cancel button on the left
- Destructive actions in red
- Don't overuse alerts - they interrupt flow

### Action Sheets (iOS) / Confirmation Dialogs
- Present a set of actions related to current context
- Emerge from bottom of screen on iPhone
- Appear as popover on iPad
- Include Cancel button
- Place destructive actions at the top in red

### Page Controls
- Indicate current page in a paginated sequence
- Dots at bottom of screen
- Support tap to advance
- Use for small numbers of pages (< 10)

### Popovers
- Floating panel that appears from a trigger point
- Use on iPad and Mac (on iPhone, use sheets instead)
- Arrow points to trigger element
- Dismiss by tapping outside
- **iOS 26+:** Preferred over modals for submenus and secondary content

### Sheets
- Partial or full-screen modal presentation
- Drag to dismiss (with detents for partial heights)
- Use for focused tasks that don't require full context switch
- Detent sizes: Medium (half screen), Large (full screen), Custom
- In visionOS: Sheets appear as overlaid windows
- **iOS 26+:** Updated button placement guidelines

### Windows
- Primary container in macOS and visionOS
- Support resizing (macOS, iPadOS 26+)
- Remember window position and size
- In visionOS: Windows float in space, support ornaments
- In visionOS: Volumes are 3D bounded containers
- iPadOS 26+: Support resizable windows and multiple windows

---

## 3.6 Selection and Input Controls

### Color Pickers
- System-provided color selection
- Support grid, spectrum, slider, and custom modes
- Include opacity control when appropriate

### Color Wells
- Button displaying currently selected color as a filled swatch
- Tapping/clicking opens the system Color Picker
- Available on iOS 14+, iPadOS, macOS

### Combo Boxes
- Editable text field combined with drop-down list of suggestions
- Users can type a custom value or choose from the list
- Primarily a macOS component; use pickers for iOS equivalents
- The list filters as the user types, showing matching options
- Dismiss the suggestion list when the user selects an item or clicks away
- Support keyboard navigation through the suggestion list (arrow keys + Return)
- Available on macOS; iPadOS supports similar behavior via UISearchTextField with tokens

### Date Pickers
- System date/time selection
- Compact, inline, or wheel style
- Respect locale for date formatting

### Pickers
- Scrolling selection wheels
- Use for constrained option sets
- Label each picker column clearly

### Progress Indicators
- **Determinate:** Show percentage complete (progress bar)
- **Indeterminate:** Show activity without progress (spinner)
- Use activity indicator for brief operations (< 3 seconds)
- Use progress bar for longer operations with known duration
- Always show progress for operations > 1 second

### Segmented Controls
- Switch between 2-5 mutually exclusive options
- Equal-width segments
- Use for filtering or view switching
- Don't use for actions (use buttons instead)

### Sliders
- Continuous or discrete value selection
- Provide min/max labels or icons
- Use haptic ticks for discrete values
- Show current value when precision matters

### Steppers
- Increment/decrement a value
- Show current value between +/- buttons
- Define sensible step increments

### Text Fields
- Single-line text input
- Provide placeholder text describing expected input
- Use appropriate keyboard type (email, URL, number, etc.)
- Support clear button (trailing X)
- Validate input and show inline errors

### Toggles (Switches)
- Binary on/off control
- Switch style on iOS (green when on)
- Checkbox style on macOS
- Radio buttons for mutually exclusive groups (macOS)
- Label every toggle clearly
- Default state should be the safer/more private option

---

## 3.7 Status and Information

### Activity Rings
- Display fitness/activity progress
- Three rings: Move (red), Exercise (green), Stand (cyan)
- Specific colors MUST be used for Activity-related content:
  - Move: #FA114F
  - Exercise: #92E82A
  - Stand: #00D1FE
- Never modify Activity ring colors or behavior

### Gauges
- Display a value within a range
- Circular or linear styles
- Use color to indicate value status (green/yellow/red)

### Labels
- Display static text
- Use semantic text styles (title, body, caption)
- Support Dynamic Type
- Truncate with ellipsis when space is constrained

### Complications (watchOS)
- Small, glanceable data on watch face
- Use WidgetKit for modern complications
- Support multiple complication families (circular, rectangular, etc.)
- Update data regularly but efficiently

---

## 3.8 System Experiences

### Home Screen Quick Actions
- Long-press app icon shortcuts
- Maximum 4 actions
- Use SF Symbols for icons
- Two types: static (declared in Info.plist) and dynamic (registered at runtime)

### Live Activities
- Real-time on Lock Screen and Dynamic Island
- Compact, expanded, and minimal presentation sizes
- Powered by ActivityKit push notifications

### Widgets
- Glanceable Home Screen and Lock Screen content
- Built with WidgetKit and SwiftUI
- Size families: small, medium, large, extra large, and accessory sizes
- Timeline-based content updates

### Top Shelf (tvOS)
- Featured content displayed when app is highlighted in the top row
- Sectioned and inset styles available
- Use high-resolution images

---

## 3.9 Ornaments (visionOS)

- Floating UI elements attached to windows in visionOS
- Position at the leading, trailing, or bottom edge of a window
- Use for persistent controls like toolbars, palettes, or transport controls
- Participates in the visionOS focus system — elements inside ornaments respond to gaze
- Maximum one or two ornaments per window — avoid cluttering the window's spatial footprint
- Ornaments maintain a fixed spatial offset from the window as it moves through space
- Do not place primary navigation inside ornaments; use the main window content area
- Ornaments can contain buttons, segmented controls, sliders, and other standard controls
- Keep ornament height compact — they should feel like accessories, not secondary windows
