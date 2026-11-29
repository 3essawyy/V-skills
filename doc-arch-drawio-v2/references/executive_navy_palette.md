# Executive Architectural Diagram Palettes

Design tokens and hexadecimal codes for Draw.io architectural diagrams. Prioritizes the **Clean Enterprise Light Palette** for superior day-to-day legibility, contrast, and zero eye strain.

---

## 1. Clean Enterprise Light Palette (Primary & Eye-Friendly)

Optimized for day-to-day documentation, Word/PDF exports, and reduced eye strain:

| Element | Hex Code | Purpose & Semantic Role |
| :--- | :--- | :--- |
| **Canvas** | `#F8FAFC` | Glare-free Slate-50 background canvas |
| **Container / Lane** | `#F1F5F9` | Slate-100 swimlane/zone background |
| **Container Border** | `#CBD5E1` | Slate-300 clean structural divider border (1.5px) |
| **Lane Header Font** | `#0369A1` | Ocean Cyan-Blue bold section header |
| **Header Block** | `#FFFFFF` | Crisp White header banner |
| **Header Border** | `#0284C7` | Accent Blue header border (2px) |
| **Header Title** | `#0F172A` | Deep Slate / Navy primary title font |
| **Header Subtitle** | `#475569` | Muted Slate subtitle font |
| **Default Card Fill** | `#FFFFFF` | Pure White component card background |
| **Default Card Stroke**| `#0284C7` | Crisp Accent Blue card border (1.5px) |
| **Card Title Font** | `#0F172A` | High-contrast Deep Slate bold title font |
| **Card Subtitle Font**| `#475569` | Slate-600 legible secondary description |
| **Artifact / Tag Font**| `#0369A1` | Ocean Blue italic parameter / command tag |
| **Data Connector** | `#0284C7` | Vibrant Blue orthogonal arrow for artifacts/data |
| **Edge Label Fill** | `#FFFFFF` | Crisp white label chip background |
| **Edge Label Text** | `#1E293B` | High-contrast Slate-800 connector text |
| **Success / Promotion**| `#059669` | Emerald Green for approved / graduation states |
| **Success Card Fill** | `#F0FDF4` | Soft Mint green tinted card |
| **Remediation / Retry**| `#D97706` | Amber/Bronze for retry loops & external adapters |
| **Remediation Card** | `#FFFBEB` | Soft Warm Amber tinted card |
| **Alert / Deadlock** | `#DC2626` | Deep Coral Red for escalation & fatal error states |
| **Boundary Badge** | `#F8FAFC` | Subtle muted grey boundary with dashed border (`#94A3B8`) |

---

## 2. Executive Navy & Merc Palette (Dark Mode Alternate)

For high-contrast presentations or dark display environments:

| Element | Hex Code | Purpose & Semantic Role |
| :--- | :--- | :--- |
| **Canvas** | `#0B1329` | Deep Space Navy background canvas |
| **Container / Lane** | `#0E1A30` | Midnight Slate swimlane/zone background |
| **Container Border** | `#1E293B` | Subtle divider border |
| **Header Block** | `#0B1329` | Header banner background |
| **Header Accent** | `#38BDF8` | Cyan title text and banner stroke |
| **Default Card Fill** | `#162847` | Executive Navy component card background |
| **Default Card Stroke**| `#0284C7` | Accent Blue card border (1-2px) |
| **Data Connector** | `#38BDF8` | Cyan orthogonal arrow for artifacts/data |
| **Success Node** | `#10B981` | Emerald Green for graduation & approved states |
| **Remediation / Retry**| `#F59E0B` | Amber for self-healing loops ($i < 3$) |
| **Alert / Deadlock** | `#EF4444` | Coral Red for escalation & fatal error states |
| **Primary Font** | `#F8FAFC` | High-contrast crisp white text (Segoe UI / Inter) |
| **Muted Text** | `#94A3B8` | Subtitle and command parameter text |

---

## Typography Standards
* **Diagram Title:** 18–20px Bold, `#0F172A` (Light) / `#38BDF8` (Dark)
* **Lane / Zone Header:** 12–14px Bold Uppercase, `#0369A1` (Light) / `#38BDF8` (Dark)
* **Component Title:** 12–13px Bold, `#0F172A` (Light) / `#F8FAFC` (Dark)
* **Component Subtitle:** 10–11px Regular, `#475569` (Light) / `#94A3B8` (Dark)
* **Artifact / Tag:** 9–10px Italic / Monospace, `#0369A1` (Light) / `#38BDF8` (Dark)
