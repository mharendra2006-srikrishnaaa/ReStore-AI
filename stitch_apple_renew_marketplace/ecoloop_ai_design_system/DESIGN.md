---
name: EcoLoop AI Design System
colors:
  surface: '#f9f9fb'
  surface-dim: '#d9dadc'
  surface-bright: '#f9f9fb'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f3f3f5'
  surface-container: '#eeeef0'
  surface-container-high: '#e8e8ea'
  surface-container-highest: '#e2e2e4'
  on-surface: '#1a1c1d'
  on-surface-variant: '#414753'
  inverse-surface: '#2f3132'
  inverse-on-surface: '#f0f0f2'
  outline: '#727784'
  outline-variant: '#c1c6d5'
  surface-tint: '#005cba'
  primary: '#004e9f'
  on-primary: '#ffffff'
  primary-container: '#0066cc'
  on-primary-container: '#dfe8ff'
  inverse-primary: '#aac7ff'
  secondary: '#5f5e60'
  on-secondary: '#ffffff'
  secondary-container: '#e2dfe1'
  on-secondary-container: '#636264'
  tertiary: '#005d2e'
  on-tertiary: '#ffffff'
  tertiary-container: '#00783d'
  on-tertiary-container: '#8fffae'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#d7e3ff'
  primary-fixed-dim: '#aac7ff'
  on-primary-fixed: '#001b3e'
  on-primary-fixed-variant: '#00458e'
  secondary-fixed: '#e4e2e4'
  secondary-fixed-dim: '#c8c6c8'
  on-secondary-fixed: '#1b1b1d'
  on-secondary-fixed-variant: '#474649'
  tertiary-fixed: '#66fe9c'
  tertiary-fixed-dim: '#44e183'
  on-tertiary-fixed: '#00210d'
  on-tertiary-fixed-variant: '#005228'
  background: '#f9f9fb'
  on-background: '#1a1c1d'
  surface-variant: '#e2e2e4'
typography:
  display-lg:
    fontFamily: Inter
    fontSize: 56px
    fontWeight: '700'
    lineHeight: '1.1'
    letterSpacing: -0.02em
  display-lg-mobile:
    fontFamily: Inter
    fontSize: 40px
    fontWeight: '700'
    lineHeight: '1.2'
    letterSpacing: -0.01em
  headline-lg:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '600'
    lineHeight: '1.25'
    letterSpacing: -0.01em
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.3'
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.5'
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
  label-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '500'
    lineHeight: '1.2'
    letterSpacing: 0.01em
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: '1.2'
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  container-max: 1280px
  gutter: 24px
  margin-desktop: 64px
  margin-mobile: 20px
  stack-sm: 8px
  stack-md: 16px
  stack-lg: 32px
  section-padding: 80px
---

## Brand & Style

The design system is engineered to elevate the concept of refurbished technology from "used" to "premium." By adopting a **Minimalist / Apple-inspired** aesthetic, the system communicates precision, reliability, and environmental stewardship. 

The visual narrative centers on clarity and whitespace, allowing high-quality product imagery to serve as the primary focus. The interface should evoke a sense of calm and confidence, bridging the gap between a high-end retail boutique and a forward-thinking AI platform. The tone is professional, sophisticated, and technologically advanced, ensuring users feel they are making both a smart financial choice and a positive ecological impact.

## Colors

The palette is rooted in a refined, neutral base to emphasize clarity and premium quality.

- **Primary (Science Blue):** Used strictly for high-priority actions, interactive elements, and meaningful links. It represents the "AI" and technology aspect of the loop.
- **Secondary (Shark):** The primary typographic color. It provides deep contrast against light backgrounds, ensuring readability and a grounded feel.
- **Background (Athens Gray):** A subtle, cool gray used for page backgrounds and section offsets to prevent the clinical feel of pure white.
- **Surface (White):** Reserved for cards, containers, and navigation bars to create a sense of elevation and cleanliness.
- **Success (Emerald):** A tertiary accent color used sparingly to highlight sustainability metrics or "Certified Refurbished" statuses.

## Typography

This design system utilizes **Inter** for its neutral, highly legible, and systematic qualities, closely mimicking the San Francisco typeface used in premium tech ecosystems.

- **Scale:** High contrast between display titles and body text creates a clear hierarchy. 
- **Tracking:** Tighten letter spacing slightly for large headlines to maintain a cohesive, "locked-in" look.
- **Weight:** Use `SemiBold (600)` for headings to ensure importance without the bulk of `ExtraBold`. `Medium (500)` is preferred for UI labels and buttons.
- **Color:** Use `Shark (#1D1D1F)` for primary text and a 60% opacity variant for secondary/supporting text.

## Layout & Spacing

The layout philosophy follows a **Fixed Grid** approach for desktop to maintain the "editorial" feel of a premium catalog, transitioning to a fluid model for smaller breakpoints.

- **Grid:** A 12-column grid system is used for desktop (1280px max width).
- **Rhythm:** An 8px linear scale governs all spacing.
- **Whitespace:** Emphasize vertical "breathing room" between sections (80px+) to allow the eye to rest and focus on product features.
- **Responsiveness:** On mobile, margins reduce to 20px, and grid columns typically collapse to a single column for product listings to maximize image size.

## Elevation & Depth

Hierarchy is achieved through a combination of **Tonal Layering** and **Ambient Shadows**.

- **Surface Levels:** The base background is `Athens Gray`. Interactive cards and primary navigation sit on `White` surfaces.
- **Shadows:** Use extremely soft, large-radius shadows to suggest depth without creating "heavy" UI. 
    - *Example:* `0px 10px 30px rgba(0, 0, 0, 0.04)`.
- **Borders:** Subtle 1px solid borders (`#E5E5E7`) are used on product cards to define shape in high-brightness environments, ensuring they don't get lost against white backgrounds.
- **Transitions:** Depth changes (e.g., hovering over a product card) should be subtle, involving a slight lift (shadow expansion) and a scale increase of 1.02x.

## Shapes

The shape language is consistently **Rounded**, reflecting a modern and approachable tech aesthetic.

- **Components:** Standard buttons and input fields utilize the `0.5rem` (8px) radius.
- **Large Containers:** Product cards and hero imagery use `1rem` (16px) or `1.5rem` (24px) to create a soft, friendly silhouette.
- **Media:** All product photography must have matching corner radii to the containers they inhabit to maintain visual harmony.

## Components

### Buttons
- **Primary:** Solid `Science Blue` background with white text. Rounded (8px). No gradient.
- **Secondary:** White background with a subtle `#D2D2D7` border.
- **Ghost:** Transparent background, primary blue text. Used for less prominent actions like "Learn More."

### Product Cards
- Elevated white surfaces with a `16px` corner radius.
- Imagery should be top-aligned with no internal padding, or centered on a light gray background.
- Typography within cards uses `headline-md` for product names and `body-md` for price/specs.

### Input Fields
- Subtle gray background (`#F5F5F7`) with a 1px border that turns `Science Blue` on focus.
- Labels are positioned above the field using `label-md`.

### Chips & Badges
- Used for "Eco-Rating" or "In Stock." 
- Small, rounded-full shapes with low-saturation backgrounds (e.g., light green for sustainability metrics).

### Navigation
- A "Frosted Glass" (Backdrop Blur) sticky header. 
- Minimalist icon-only or text-only links in `Shark` with a reduced font weight.