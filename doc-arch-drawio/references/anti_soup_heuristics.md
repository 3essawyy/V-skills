# Anti-Soup Architecture Heuristics

Rules for preventing visual clutter and information overload in Draw.io diagrams:

### 1. The 1+1+1 Rule
A component card MUST NOT exceed 3 lines of text:
```html
<b>Component Name</b><br/>
<font style="color: #94A3B8; font-size: 11px;">Primary functional role (≤ 8 words)</font><br/>
<font style="color: #38BDF8; font-size: 10px;"><i>artifact.csv / --flag</i></font>
```

### 2. Forbidden Patterns (The Anti-Soup Index)
* ❌ **Bullet Walls:** Never put `• Feature 1<br/>• Feature 2<br/>• Feature 3` inside a node. If an item needs bullet points, extract it to a child card or Markdown documentation.
* ❌ **Prose Explanations:** Explanations like *"This module captures the story code and then queries the database to ensure it exists"* belong in documentation. Use: `Story Validation -> DB Query`.
* ❌ **Diagonal Connectors:** Lines cutting across boxes diagonally destroy legibility. Always use `edgeStyle=orthogonalEdgeStyle;rounded=1;`.
* ❌ **Card Penetration:** Orthogonal lines cutting straight through intermediate card bodies or labels. Connectors must always route around cards via explicit gutters.
* ❌ **Coinciding / Overlapping Lines:** Parallel lines placed at identical coordinates appearing as a single blurry line.
* ❌ **Orphaned Cards:** Every card must have an explicit incoming or outgoing flow connector.
* ❌ **Variable Sizing Soup:** Component cards in the same tier should have standardized dimensions (e.g. `width="220" height="70"`).

### 3. Gutter Channel Routing & Explicit Waypoints
* **Mandatory Gutters:** Maintain a minimum of 40px whitespace between columns, rows, and card perimeters.
* **Explicit Waypoint Array:** For any connector spanning across columns or returning backwards, declare explicit waypoints (`<Array as="points">...`) that steer the line around card boxes into dedicated channels.
* **Staggered Anchors:** Use distinct exit/entry ports (e.g., `exitX=0.25`, `exitX=0.75`, `entryY=0.3`, `entryY=0.7`) when multiple edges emanate from or arrive at the same component card.
