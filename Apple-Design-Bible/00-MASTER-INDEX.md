# Apple Design Bible - Master Reference

## MANDATORY COMPLIANCE NOTICE

**NO DEVIATION FROM THESE GUIDELINES SHALL BE TAKEN.**

This document is the authoritative, comprehensive reference for designing applications across all Apple platforms. Every design decision, UI component, interaction pattern, color choice, typography selection, layout structure, and accessibility implementation MUST conform to the guidelines contained herein.

When building ANY application for Apple platforms (iOS, iPadOS, macOS, watchOS, tvOS, visionOS), this reference is the single source of truth. If a design choice is not explicitly covered here, consult the official Apple Human Interface Guidelines at https://developer.apple.com/design/human-interface-guidelines/ before proceeding.

**Source Authority:** Apple Developer Design Documentation (https://developer.apple.com/design/)
**Last Updated:** March 2026
**Covers:** iOS 26, iPadOS 26, macOS 26, watchOS 26, visionOS 26, tvOS 18, CarPlay

---

## How to Use This Reference

### For AI Assistants / LLMs
When instructed to refer to this file or folder, you MUST:
1. Read and internalize ALL chapters before making any design decisions
2. Cross-reference every UI element against Chapter 03 (Components)
3. Validate every color against Chapter 02 (Foundations - Color)
4. Ensure every interaction follows Chapter 05 (Inputs)
5. Run the compliance checklist in Chapter 12 before finalizing any design
6. NEVER suggest designs that contradict these guidelines
7. When uncertain, default to the most conservative Apple-standard approach

### For Developers
1. Read Chapter 01 first to understand Apple's design philosophy
2. Reference the platform-specific chapter (06) for your target platform
3. Use the compliance checklist (Chapter 12) before every App Store submission

---

## Table of Contents

| Chapter | File | Description |
|---------|------|-------------|
| 00 | `00-MASTER-INDEX.md` | This file - Master index, mandate, and usage instructions |
| 01 | `01-DESIGN-PRINCIPLES.md` | Core design philosophy, qualities of great design |
| 02 | `02-FOUNDATIONS.md` | Color, Typography, Layout, Icons, Images, Materials, Motion, SF Symbols |
| 03 | `03-COMPONENTS.md` | Every UI component: buttons, controls, menus, navigation, presentations, selection, status |
| 04 | `04-PATTERNS.md` | Navigation, searching, onboarding, loading, modality, settings, data entry, collaboration |
| 05 | `05-INPUTS.md` | Touch, gestures, keyboards, Apple Pencil, Digital Crown, game controllers, eyes, pointing devices |
| 06 | `06-PLATFORM-GUIDELINES.md` | iOS, iPadOS, macOS, watchOS, tvOS, visionOS, CarPlay specific requirements |
| 07 | `07-TECHNOLOGIES.md` | Apple Pay, Wallet, SharePlay, HealthKit, Game Center, Maps, Siri, App Clips, Widgets, Live Activities |
| 08 | `08-ACCESSIBILITY.md` | VoiceOver, Dynamic Type, color contrast, motion sensitivity, assistive technologies |
| 09 | `09-RESOURCES-AND-TOOLS.md` | Design kits, fonts, SF Symbols, Icon Composer, product bezels, templates |
| 10 | `10-LIQUID-GLASS.md` | The new Liquid Glass design system (2025+), adoption guide, migration |
| 11 | `11-APP-ICONS.md` | App icon design, sizes, layered icons, dark/tinted variants, Icon Composer |
| 12 | `12-COMPLIANCE-CHECKLIST.md` | Pre-submission checklist covering every guideline area |

---

## Quick Reference: Critical Specifications

### Minimum Touch Target Size
- **44 x 44 points** on all touch platforms (iOS, iPadOS, visionOS)

### Minimum Text Size
- **11 points** minimum for legibility

### Image Assets Required
- **@2x and @3x** for all raster assets (Retina displays)

### System Fonts
- **SF Pro** - iOS, iPadOS, macOS, tvOS
- **SF Compact** - watchOS
- **SF Mono** - Code/monospaced contexts
- **New York** - Serif/reading contexts

### Dark Mode
- **MANDATORY** - All apps must support both light and dark appearances

### Accessibility
- **MANDATORY** - All apps must support Dynamic Type, VoiceOver, and sufficient color contrast

### Liquid Glass (iOS 26+, macOS 26+, watchOS 26+, visionOS 26+)
- **MANDATORY for new apps** - The new material system for toolbars, tab bars, and system controls

---

## Referenced Official Sources

1. https://developer.apple.com/design/ - Main design hub
2. https://developer.apple.com/design/human-interface-guidelines/ - Human Interface Guidelines
3. https://developer.apple.com/design/whats-new/ - Latest updates and changes
4. https://developer.apple.com/design/resources/ - Design kits, fonts, tools
5. https://developer.apple.com/design/get-started/ - Design pathway for beginners
6. https://developer.apple.com/documentation - Technical documentation
7. https://developer.apple.com/design/tips/ - UI Design Dos and Don'ts
8. https://developer.apple.com/sf-symbols/ - SF Symbols library
9. https://developer.apple.com/icon-composer/ - Icon Composer tool
10. https://developer.apple.com/design/awards/ - Apple Design Awards (inspiration)
