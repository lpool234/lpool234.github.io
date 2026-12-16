# FAB «Maline Zimmermann» – Facts & Topics per Tap

> Recherche vom 16.12.2026 · Quellen: m3.material.io (Material Design 3), m1/m2.material.io (Vorgänger-Guidelines, statisch lesbar), W3C WAI-ARIA Authoring Practices, W3C WCAG 2.2 Understanding-Dokumente, web.dev (Google), MDN, caniuse.com sowie die offizielle WebP-Studie von Google. m3.material.io selbst braucht JavaScript und war nur über Suchauswertungen lesbar; wo nötig sind die Aussagen mit den offiziellen M1/M2-Seiten (ebenfalls Material Design, statisch) und MDN-Baseline-Status belegt. Jede Aussage ist mit der Quell-URL belegt.

**Kontext:** jungegrueneluzern.ch ist eine statische GitHub-Pages-Seite ohne Build-Step. Die Idee: Ein Floating Action Button (FAB) mit dem Foto von Maline Zimmermann (`ideas/kandidatinnen-karten/images/maline-zimmermann.webp`), der beim Tippen ein kleines Popup mit Fakten und Themen zu ihr aufklappt. Diese Recherche prüft, wie das FAB-Muster, Barrierefreiheit und Popup-Technik auf einer solchen Seite sauber umgesetzt werden.

**Bestehende Konventionen der Seite** (geprüft in `ideas/kandidatinnen-karten/index.html` + `style.css`): Pink-Verlauf `#e91e8c → #f0559f → #f472b6`, Grün `#8bc34a`, Schrift Bowlby One SC / Mada / Conduit ITC / Segoe UI, Stern-Gendering (`Kandidat*innen`), Fotos als `images/<slug>.webp`, KI-Hinweis-Footer, `lang="de"`.

---

## 1. FAB-Grundlagen (Material Design 3 + Vorgänger)

Ein FAB «represents the most important action on a screen, such as Create or Reply» ([m3.material.io/components/floating-action-button/overview](https://m3.material.io/components/floating-action-button/overview)). Die Grundregeln:

- **Grösse:** In M3 hat der Standard-FAB 56dp, der Large-FAB 96dp; der Small-FAB (40dp) wird «no longer recommended» ([m3.material.io/components/floating-action-button/specs](https://m3.material.io/components/floating-action-button/specs), Bestätigung über die M2/M1-Guidelines: Default 56×56dp, Icon 24×24dp – [m1.material.io/components/buttons-floating-action-button.html](https://m1.material.io/components/buttons-floating-action-button.html)).
- **Position:** 16dp Abstand vom Rand auf Mobilgeräten, 24dp auf Tablet/Desktop ([m1.material.io/components/buttons-floating-action-button.html](https://m1.material.io/components/buttons-floating-action-button.html)); M3 übernimmt die Kante-nah-Platzierung im fixed Viewport-Bereich ([m3.material.io/components/floating-action-button/specs](https://m3.material.io/components/floating-action-button/specs)).
- **Elevation:** Der FAB «floats» – M3 definiert Rest-Elevation Level 3 mit Hover-Erhöhung auf Level 4 ([m3.material.io/styles/elevation](https://m3.material.io/styles/elevation), [m3.material.io/components/floating-action-button/guidelines](https://m3.material.io/components/floating-action-button/guidelines)); auf dem Web umsetzbar als kräftiger, weicher Box-Shadow statt echter `z`-Achse.
- **Wann ein FAB angemessen ist:** «Not every screen needs a floating action button … Only one floating action button is recommended per screen to increase its prominence. It should represent only the most common action» ([m1.material.io/components/buttons-floating-action-button.html](https://m1.material.io/components/buttons-floating-action-button.html)). Es soll eine **positiv geladene Hauptaktion** sein – «Create, Favorite, Share, Navigate» – keine Neben- oder Destruktiv-Aktionen ([m1.material.io](https://m1.material.io/components/buttons-floating-action-button.html)). Ein «Zeig mir Malines Themen»-FAB auf der Kandidat*innen-Seite passt zu dieser Logik, **wenn** er die klar hervorgehobene Aktion der Seite bleibt und nicht daneben weitere FABs oder Badges auftauchen («Don't layer badges or other elements over a floating action button», [m1.material.io](https://m1.material.io/components/buttons-floating-action-button.html)).
- **Extended FAB:** Variante mit Icon + Textlabel, «when the label text helps users understand the main action»; Label 1–2 Wörter, Breite ergibt sich aus Icon + Label + Padding ([m3.material.io/components/extended-fab/guidelines](https://m3.material.io/components/extended-fab/guidelines)). Für uns relevant, falls die Team das FAB als Extended FAB «Maline» mit Name beschriften will.
- **Speed-Dial / Expanding-FAB-Muster:** Material listet «Speed dial» als klassische FAB-Transitions: «Common transitions include Trigger, Toolbar, Speed dial, and Morphing» ([m1.material.io/components/buttons-floating-action-button.html](https://m1.material.io/components/buttons-floating-action-button.html)). Der FAB ist also konzeptuell als Auslöser für weitere UI vorgesehen – bei uns als Trigger für das Fakten-Popup statt für mehrere Unter-Buttons.

## 2. Barrierefreiheit (WAI-ARIA APG, WCAG)

Das Muster «FAB klappt Popup auf» ist exakt das **Disclosure-Pattern** der ARIA Authoring Practices ([w3.org/WAI/ARIA/apg/patterns/disclosure](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/)):

- **Rollen/Attribute:** Das zeigende Element hat `role="button"`; bei sichtbarem Inhalt `aria-expanded="true"`, sonst `aria-expanded="false"`; optional `aria-controls` mit der ID des ein-/ausgeblendeten Inhalts ([APG Disclosure](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/)).
- **Tastatur:** `Enter` und `Space` aktivieren die Disclosure-Steuerung und schalten die Sichtbarkeit um ([APG Disclosure](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/)). Ein echtes `<button>` bringt das gratis mit.
- **Fokus-Management:** Beim Schliessen sollte der Fokus zum Auslöser zurückkehren. Genau das tut die Popover-API von selbst: «when closing the popover via the keyboard (usually via the Esc key), focus returns to the invoker», und der Invoker erhält automatisch einen Expanded-Status «equivalent to `aria-expanded`» ([MDN: Using the Popover API](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using)). Das `<button>`-Element ist laut web.dev die richtige Wahl für FABs, weil es «great mouse, touch, and keyboard user experience» mitbringt; Icons darin mit `aria-hidden="true"` verstecken und dem Button ein `aria-label` geben ([web.dev/articles/building/a-fab-component](https://web.dev/articles/building/a-fab-component)).
- **Berührungsziele:** WCAG 2.2 SC 2.5.8 (Level AA) verlangt mindestens **24×24 CSS-Pixel** pro Ziel, mit engen Ausnahmen ([w3.org/WAI/WCAG22/Understanding/target-size-minimum.html](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)). SC 2.5.5 (AAA) empfiehlt **44×44 CSS-Pixel**, «particularly relevant» wenn der Control «used frequently» oder «near the edge of the screen» liegt – beides trifft auf einen FAB zu ([w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)). Material Design selbst fordert Touch-Targets von mindestens **48×48dp** ([m2.material.io/design/usability/accessibility.html](https://m2.material.io/design/usability/accessibility.html)). → FAB mit 56px (≈56dp) erfüllt alle drei Vorgaben.
- **Light dismiss:** Das Popup sollte per Klick daneben, Esc und erneutem Tippen aufs FAB schliessbar sein. Mit `popover="auto"` kommt das als Browserverhalten: «light dismissed by clicking outside … opening another popover, or pressing the Esc key» ([MDN: popover-Attribut](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/popover)).

## 3. Implementierung ohne Build-Step (reines HTML/CSS/JS)

- **Container + Buttons, `position: fixed`:** Das offizielle web.dev-FAB-Rezept nutzt einen Container mit `role="group"` + `aria-label`, positioniert mit `position: fixed` und logischen Insets (`inset-block: auto var(--margin); inset-inline: auto var(--margin)`), sodass er in der Viewport-Ecke klebt und mit RTL/LTR funktioniert ([web.dev/articles/building/a-fab-component](https://web.dev/articles/building/a-fab-component)).
- **Round Button-Basis:** `padding: calc(var(--size)/2); border-radius: 50%; aspect-ratio: 1; box-shadow: …` ergibt den runden FAB ([web.dev](https://web.dev/articles/building/a-fab-component)).
- **Progressive Enhancement dank Popover-API:** `popover` + `popovertarget` sind reine HTML-Attribute – ohne JavaScript klappt das Popup auf und zu, mit Light-Dissmiss, Top-Layer (über allem, unabhängig von Parent-`overflow`) und automatischem `aria-expanded` auf dem Invoker. MDN stuft das Attribut als **Baseline «Widely available»** ein («available across browsers since April 2024») ([MDN: popover](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Global_attributes/popover), [MDN: Using the Popover API](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using)). JS braucht es nur noch, wenn man zusätzlich Fokus reinbewegen will.
- **Animation nur auf Transform/Opacity:** web.dev animiert FAB-Feedback über `transform` (z. B. `translateY(2%)` als Pressed-Effekt) und Icon-Rotation, nicht über Layout-Eigenschaften ([web.dev](https://web.dev/articles/building/a-fab-component)). Für das Einblenden aus `display: none` (Popover-Zustand) ist `@starting-style` der Standardweg, kombiniert mit `transition-behavior: allow-discrete` ([MDN: Using the Popover API](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using)).
- **`prefers-reduced-motion`:** web.devs Strategie: zwei Custom Properties (`--_motion-reduced`, `--_motion-ok`), default reduziert (nur `box-shadow`/`background-color`), und erst in `@media (prefers-reduced-motion: no-preference)` die transform-basierten Transitions einschalten ([web.dev](https://web.dev/articles/building/a-fab-component)).

## 4. Popup-Inhalt & -Positionierung (Semantik)

- **Semantik des Popups:** Das Fakten-Popup ist kein Dialog (kein modales Verhalten nötig), sondern ein nicht-modales kleines Panel – also Popover statt `<dialog>`. Empfohlenes Markup: `<div popover id="maline-facts">` mit einer `<h2>`/`<h3>`-Überschrift (Namensüberschrift), dazu eine semantische Liste (`<ul>`) für die Fakten bzw. Themen-Tags. Die APG-Disclosure-Regeln (Button steuert Inhalt, `aria-expanded`/`aria-controls`) sind mit `popovertarget` automatisch erfüllt; zusätzlich sollte das Popover direkt nach dem FAB im DOM stehen, «so that screen reader reading order matches the focus order» ([MDN: Using the Popover API](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API/Using), [APG Disclosure](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/)).
- **CSS Anchor Positioning:** Der moderne Weg, ein Popover visuell an den FAB zu heften (`anchor-name` am FAB, `position-anchor` + `position-area` am Popup, inkl. Fallback-Positionen via `position-try`). Status: **Baseline 2026 «Newly available»** – «Since September 2026, this feature works across the latest devices and browser versions. This feature might not work in older devices or browsers» ([MDN: position-anchor](https://developer.mozilla.org/en-US/docs/Web/CSS/position-anchor), Übersicht: [MDN: CSS anchor positioning](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_anchor_positioning)). caniuse zeigt entsprechend: Chrome/Edge ab 125, Firefox ab 147 standardmässig aktiv, Safari teils erst ab 26/27 ([caniuse.com/css-anchor-positioning](https://caniuse.com/css-anchor-positioning)).
- **Fallback-Strategie:** Weil Anchor Positioning «newly available» ist, in einem `@supports (anchor-name: --x)`-Block positionieren und sonst auf klassisches `position: fixed` am Popover zurückfallen (Popup bleibt als Top-Layer-Element auch ohne Anker korrekt über dem Inhalt; Ecke unten rechts analog zur web.dev-FAB-Platzierung). Da unser FAB fest in der Ecke sitzt, ist das Popup fest daneben platzierbar – der Anchor-Fall ist also nur eine Verfeinerung, kein Muss ([MDN: CSS anchor positioning](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_anchor_positioning), [web.dev](https://web.dev/articles/building/a-fab-component)).
- **Inhalt:** Kurz halten (FAB-Popups sind keine Datenbank): Name, Funktion/Kandidatur, 3–5 Fakten als Liste, 3–4 Themen-Chips. UI-Texte Deutsch mit Stern-Gendering (z. B. «Kandidat*in für …»), gemäss [AGENTS.md](../../AGENTS.md).

## 5. Rundes Avatar-Foto im FAB

- **Kreisform:** `border-radius: 50%` auf dem `<img>` bzw. am Button (Web.devs FAB-Basis: `border-radius: var(--radius-round); aspect-ratio: 1` – [web.dev](https://web.dev/articles/building/a-fab-component)). Objektabgleich per `object-fit: cover`, damit das Foto quadratisch zugeschnitten statt verzerrt wird ([MDN: object-fit](https://developer.mozilla.org/en-US/docs/Web/CSS/object-fit)).
- **Alt-Text:** Das Foto ist der einzige sichtbare Inhalt des FABs – dem `<img>` trotzdem `alt=""` geben und das Label am `<button>` via `aria-label` setzen (web.dev: Icon/Inhalt mit `aria-hidden` bzw. `alt=""` vor Screenreadern verbergen und das Label am Button selbst anbringen, [web.dev](https://web.dev/articles/building/a-fab-component)). Empfehlung: `aria-label="Fakten zu Maline Zimmermann"` (deutsch).
- **WebP-Performance:** WebP erreicht laut Googles Kompressionsstudie 25–34 % kleinere Dateien als JPEG bei gleichem SSIM-Qualitätsindex ([developers.google.com/speed/webp/docs/webp_study](https://developers.google.com/speed/webp/docs/webp_study)). Das vorhandene `maline-zimmermann.webp` (≈53 KB, geprüft im Repo) ist im FAB-Kontext (kleiner Kreis, 56–64px) mehr als gross genug; ein eigenes kleineres Crop (z. B. 128×128) wäre optional, nicht nötig.

---

## Empfehlung für diese Seite

**Ansatz:** Ein 56px-rundes FAB unten rechts (`position: fixed`, 16px Rand, Pink-Verlauf, weicher Schatten) mit Malines WebP-Foto; Klick/Enter/Space öffnet ein `popover="auto"`-Card mit Fakten & Themen-Chips. `popovertarget` erledigt `aria-expanded`, Esc, Light-Dissmiss und Fokus-Rückgabe ohne eigenen JS-Code; JS nur fürs kleine Fallback. Animation nur `transform`/`opacity`, abgeschaltet bei `prefers-reduced-motion`. Farblich/typografisch an `ideas/kandidatinnen-karten` angelehnt.

```html
<!-- FAB + Popup, direkt vor </body> des Idea-Pages (z.B. ideas/fab-maline/index.html) -->
<button class="fab" id="fab-maline" popovertarget="maline-facts"
        aria-label="Fakten zu Maline Zimmermann">
  <img src="../kandidatinnen-karten/images/maline-zimmermann.webp" alt=""
       width="56" height="56" loading="lazy">
</button>

<div id="maline-facts" popover class="fab-popover">
  <h3>Maline Zimmermann</h3>
  <p>Kandidat*in für das Stadt-Parlament Luzern.</p>
  <ul>
    <li>Studiert Politik an der Uni Luzern</li>
    <li>Schwerpunkt: öffentlicher Verkehr</li>
  </ul>
  <ul class="topics" role="list">
    <li class="chip">Klima</li>
    <li class="chip">Mobilität</li>
    <li class="chip">Kultur</li>
  </ul>
</div>
```

```css
.fab {
  --_margin: 1rem;
  position: fixed;
  z-index: 10;
  inset-block: auto var(--_margin);
  inset-inline: auto var(--_margin);
  width: 3.5rem; height: 3.5rem;          /* 56px: WCAG 2.5.8, 2.5.5, M3 */
  border: 4px solid #ffffff;
  border-radius: 50%;
  padding: 0; overflow: hidden;
  background: linear-gradient(135deg, #e91e8c, #f472b6);
  box-shadow: 0 6px 16px rgb(0 0 0 / 0.25); /* M3 Elevation Level 3 */
  cursor: pointer;
}
.fab img { width: 100%; height: 100%; object-fit: cover; }

.fab-popover {                            /* Top-Layer, Auto-Light-Dissmiss */
  position: fixed;
  inset-block: auto calc(var(--_margin) + 4.5rem);
  inset-inline: auto var(--_margin);
  margin: 0; width: min(18rem, 80vw);
  border: 2px solid #8bc34a; border-radius: 1rem;
  padding: 1rem 1.25rem;
  background: #ffffff; color: #333333;
  font-family: "Mada", "Segoe UI", sans-serif;
  box-shadow: 0 12px 28px rgb(0 0 0 / 0.3);
}
.fab-popover h3 { font-family: "Bowlby One SC", sans-serif; color: #e91e8c; }
.topics { display: flex; gap: 0.5rem; flex-wrap: wrap; padding: 0; list-style: none; }
.chip { background: #8bc34a; color: #ffffff; border-radius: 999px;
        padding: 0.2rem 0.7rem; font-size: 0.8rem; }

@media (prefers-reduced-motion: no-preference) {
  .fab-popover {
    transform-origin: 100% 100%;
    opacity: 0; scale: 0.8;
    transition: opacity 0.2s, scale 0.2s, overlay 0.2s allow-discrete, display 0.2s allow-discrete;
  }
  .fab-popover:popover-open { opacity: 1; scale: 1; }
  @starting-style { .fab-popover:popover-open { opacity: 0; scale: 0.8; } }
  .fab:hover { transform: translateY(-2px); }
  .fab:active { transform: translateY(1px); }
}
```

```js
// Nur Fallback + Fokus-Politur; Kernfunktion läuft ohne JS (popovertarget).
if (!Object.prototype.hasOwnProperty.call(HTMLElement.prototype, "popover")) {
  // sehr alte Browser: FAB verstecken statt kaputtes UI zeigen
  document.getElementById("fab-maline").hidden = true;
}
```

**Offene Fragen ans Team:**

1. **Wo erscheint das FAB?** Nur auf der neuen Idea-Page (`ideas/fab-maline/index.html`), zusätzlich auf `kandidatinnen-karten` bei Malines Karte, oder seitenweit (dann besser ins Layout aller Pages bzw. als Partiale)? Material empfiehlt max. einen FAB pro Screen – auf der Kandidat*innen-Seite müsste man Klartext mit der dortigen Karten-Interaktion abwägen.
2. **Welche Fakten/Themen?** Vorschlag oben ist Platzhalter; wer liefert die 3–5 Fakten und Themen (Einverständnis von Maline Zimmermann einholen)?
3. **FAB oder Extended FAB?** Rundes Foto-FAB oder mit Textlabel «Maline» (Extended FAB, [M3](https://m3.material.io/components/extended-fab/guidelines))?
4. **KI-Hinweis:** Das Foto auf dem FAB ist KI-generiert? Falls ja, gehört der Verweis auf die KI-Leitlinien (wie der `.ai-note`-Footer auf der Kandidat*innen-Seite) auch auf die neue Page.
5. **Foto-Rechte/Format:** Reicht das vorhandene `maline-zimmermann.webp` (53 KB, Aufnahme eher Brustporträt) als Kreis-Crop, oder soll ein quadratischer Ausschnitt als separates 128×128-WebP erzeugt werden?
