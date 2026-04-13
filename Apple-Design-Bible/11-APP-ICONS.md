# Chapter 11: App Icons Deep Dive

> **NO DEVIATION FROM THESE ICON GUIDELINES SHALL BE TAKEN.**
> Source: https://developer.apple.com/design/human-interface-guidelines/app-icons

Your app icon is the first thing users see. It represents your app everywhere: Home Screen, App Store, Spotlight, Settings, Notifications. It MUST be pixel-perfect.

---

## 11.1 Icon Design Principles

### Simplicity
- A single, recognizable element or concept
- Avoid complex scenes or multiple objects
- The icon must be identifiable at 29x29 points
- Remove unnecessary detail

### Distinctiveness
- Your icon should be unique and recognizable
- Avoid generic symbols (gears, stars) as the primary element
- Use a distinctive color palette
- Test recognition at small sizes alongside other app icons

### Consistency with Platform
- iOS/iPadOS: Rounded square (superellipse) mask applied automatically
- macOS: Square canvas with system-applied rounded corners; uses Liquid Glass layered system identical to iOS/iPadOS
- watchOS: Circular mask
- visionOS: Circular with depth
- tvOS: Layered with parallax effect

---

## 11.2 Layered Icons (iOS 26+ / macOS 26+ - NEW)

### The New Icon System
Starting with iOS 26, app icons use a LAYERED format that works with Liquid Glass:

#### Icon Layers
Icons are built from a background layer and one or more foreground layers. You can add multiple foreground layers to create additional depth. There is no formally named "middle" layer — use as many foreground layers as the design requires.

| Layer | Purpose | Content |
|-------|---------|---------|
| Background | Base layer | Solid color, gradient, or simple pattern |
| Foreground (one or more) | Primary and secondary elements | Main icon graphic, logo, symbol, or accent shapes stacked for depth |

### How Layered Icons Work
1. The system applies Liquid Glass effects between layers
2. Layers shift subtly with device movement (parallax-like)
3. Dynamic lighting creates depth between layers
4. The system generates light, dark, and tinted variants automatically

### Creating Layered Icons
1. **Use Icon Composer** (https://developer.apple.com/icon-composer/) — included with Xcode and also available separately from developer.apple.com
2. Design each layer separately
3. Keep the foreground element centered and within safe area
4. Background should work as a standalone surface
5. Test with Icon Composer's dynamic preview
6. Export for Xcode integration
7. Prefer vector (SVG/PDF) source art when importing into Icon Composer
8. Vary opacity across foreground layers to increase perceived depth
9. Use filled, overlapping shapes as a design approach
10. Provide unmasked, square layers — let the system apply masking

> **Note:** tvOS and visionOS icons use Xcode asset catalogs, NOT Icon Composer.

---

## 11.3 Icon Appearances (iOS 18+)

### Six Appearance Modes
The HIG defines six appearance variants across light and dark environments:

| Mode | Description |
|------|-------------|
| Default (Light) | Standard full-color icon at full brightness |
| Dark | Dark-adapted variant |
| Clear Light | Transparent/minimal variant for light backgrounds |
| Clear Dark | Transparent/minimal variant for dark backgrounds |
| Tinted Light | Monochromatic tint on light background |
| Tinted Dark | Monochromatic tint on dark background |

### Providing Icon Variants
1. **Automatic:** System generates dark and tinted from your layers (recommended for most apps)
2. **Custom Dark:** Provide a specific dark appearance design
3. **Custom Tinted:** Provide specific tinted appearance assets

### Design for Automatic Variants
- Use clear layer separation so automatic variants look good
- Test with various tint colors in the simulator
- Ensure the foreground element is recognizable in monochrome

---

## 11.4 Icon Sizes

### iOS / iPadOS Icon Sizes
| Context | Size (points) | Scale | Pixels |
|---------|--------------|-------|--------|
| App Store | 1024 x 1024 | @1x | 1024 x 1024 |
| Home Screen (iPhone) | 60 x 60 | @3x | 180 x 180 |
| Home Screen (iPhone) | 60 x 60 | @2x | 120 x 120 |
| Home Screen (iPad Pro) | 83.5 x 83.5 | @2x | 167 x 167 |
| Home Screen (iPad) | 76 x 76 | @2x | 152 x 152 |
| Spotlight | 40 x 40 | @3x | 120 x 120 |
| Spotlight | 40 x 40 | @2x | 80 x 80 |
| Settings | 29 x 29 | @3x | 87 x 87 |
| Settings | 29 x 29 | @2x | 58 x 58 |
| Notifications | 20 x 20 | @3x | 60 x 60 |
| Notifications | 20 x 20 | @2x | 40 x 40 |

### macOS Icon Sizes
| Context | Size (points) | Pixels |
|---------|--------------|--------|
| App Store | 512 x 512 | 1024 x 1024 (@2x) |
| Dock/Finder | 256 x 256 | 512 x 512 (@2x) |
| Dock/Finder | 128 x 128 | 256 x 256 (@2x) |
| Spotlight/Launchpad | 32 x 32 | 64 x 64 (@2x) |
| Dock menus | 16 x 16 | 32 x 32 (@2x) |

### watchOS Icon Sizes
| Context | Size (pixels) |
|---------|--------------|
| App Store | 1088 x 1088 |
| Home Screen (49mm) | 108 x 108 |
| Home Screen (46mm) | 102 x 102 |
| Home Screen (42mm) | 92 x 92 |
| Home Screen (40mm) | 88 x 88 |
| Short Look Notification | 58 x 58 |
| Companion Settings | 58 x 58 |

### tvOS Icon Sizes
tvOS icons are landscape rectangles (not squares). Icons use 2–5 layers for the parallax effect.

| Context | Size |
|---------|------|
| App Store | 800 x 480 (master layout size) |
| Home Screen | 400 x 240 |
| Top Shelf (wide) | 2320 x 720 |
| Top Shelf (sectioned) | 548 x 309 |

**tvOS Parallax and Safe Zone:**
- Icons use 2–5 layers for the parallax effect during focus/hover
- tvOS has a safe zone — content near the edges gets cropped during focus scaling and parallax motion
- Text in tvOS icons must be placed ABOVE other layers (topmost foreground layer) to avoid parallax cropping
- tvOS icons are configured via Xcode asset catalogs, not Icon Composer

### visionOS Icon Sizes
| Context | Size (points) |
|---------|--------------|
| App Store | 1024 x 1024 |
| Home View | 146 x 146 |

---

## 11.5 Icon Design Do's and Don'ts

### DO:
- Design at 1024x1024 and scale down
- Use a unique, recognizable silhouette
- Use a simple color palette (2-3 colors max)
- Center the main element
- Make the icon work at all sizes (test at 29pt)
- Use Icon Composer for layered icons (iOS 26+)
- Provide all required sizes via Asset Catalog
- Test icon on various wallpapers
- Prefer vector (SVG/PDF) when importing source art into Icon Composer
- Vary opacity in foreground layers to increase depth perception
- Use filled, overlapping shapes as a design approach for layered icons
- Provide unmasked, square layers — let the system apply masking

### DON'T:
- Include text in your icon (especially at small sizes it's illegible)
- Use photographs (they lose detail at small sizes)
- Include the Apple logo or any Apple product imagery
- Make the icon transparent (iOS clips to superellipse automatically)
- Use a rounded-rect mask in your icon asset (iOS applies it)
- Include a border/stroke around the icon
- Use screenshots of your app as the icon
- Overlay badges or indicators on the icon itself
- Include custom drop shadows, specular highlights, bevels, blurs, or glows — the system applies these dynamically
- Provide pre-masked layers — this breaks system effects and creates jagged edges
- Use a black background on watchOS — it blends into the display
- Place text below other layers on tvOS — it will be obscured by parallax cropping

---

## 11.6 App Store Icon

### App Store Requirements
- **1024 x 1024 pixels** for all platforms
- **PNG format** (no transparency for iOS)
- Must not contain alpha channel (iOS)
- Should match your app icon design exactly (just higher resolution)
- This is what users see before downloading - make it count

### App Store Tips
- The large icon is displayed prominently in search results
- It should be recognizable even as a small thumbnail
- Ensure it stands out against the App Store's white and dark backgrounds

---

## 11.7 Alternate App Icons

### Supporting Alternate Icons
- Alternate app icons are available in iOS, iPadOS, tvOS, and visionOS
- Provide a curated set of alternate designs
- All alternates must follow the same icon guidelines
- Each alternate icon requires its own set of all six appearance variants: default (light), dark, clear light, clear dark, tinted light, and tinted dark
- All alternate icons are subject to App Review
- List available alternates in your Info.plist
- Use UIApplication.shared.setAlternateIconName() to switch

### When to Offer Alternates
- Seasonal/holiday variations
- Team/brand partnerships
- Premium/subscriber exclusive icons
- Event-based variations
- User personalization

---

## 11.8 Icon Checklist

Before submitting your app icon:

- [ ] Designed at 1024x1024 pixels
- [ ] Simple, recognizable at all sizes (test at 29pt)
- [ ] No text in the icon
- [ ] No transparency (iOS)
- [ ] No Apple logos or product imagery
- [ ] All required sizes provided in Asset Catalog
- [ ] Looks good on both light and dark wallpapers
- [ ] Layered icon created with Icon Composer (iOS 26+)
- [ ] All six appearance variants tested: Default (Light), Dark, Clear Light, Clear Dark, Tinted Light, Tinted Dark
- [ ] Consistent across all platforms your app supports
- [ ] App Store icon matches the app icon exactly
- [ ] macOS icon uses layered format matching iOS/iPadOS system
- [ ] watchOS icon works within circular mask; no black background
- [ ] tvOS icon has 2–5 parallax layers; text on topmost layer; configured in Xcode asset catalog
- [ ] Alternate icons (if provided) include dark, clear, and tinted variants and have passed App Review

---

## 11.9 Icon Grid and Safe Area

### Grid and Placement Guidelines
- Use grids from Apple Design Resources production templates as the basis for icon composition
- Keep primary content centered to avoid truncation — especially important given circular masks on watchOS and visionOS
- Allow comfortable padding from all edges for visual weight; avoid placing critical detail at the extreme edges
- Reference Apple Design Resources (https://developer.apple.com/design/resources/) for platform-specific placement grids

### Platform-Specific Safe Area Notes
| Platform | Mask Shape | Safe Area Consideration |
|----------|-----------|------------------------|
| iOS / iPadOS | Superellipse (rounded square) | System applies mask; keep content away from corners |
| macOS | System-rounded square | Same layered system as iOS; corners auto-rounded |
| watchOS | Circle | Content at corners is clipped; avoid black backgrounds |
| tvOS | Rounded rectangle | Parallax motion clips edges; observe safe zone |
| visionOS | Circle | Circular mask clips corners; keep primary content centered |
